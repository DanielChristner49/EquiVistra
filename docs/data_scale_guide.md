# EquiVista Ultra — Data Scaling & Production Integration Guide

This document is the runbook for promoting the prototype to production. Every
mock data function in `equivista_institutional.py` is marked with a
`# >>> PRODUCTION REPLACEMENT:` comment pointing back to the section here.

---

## 1. Architecture Overview

```
┌────────────────────────────────────────────────────────────┐
│  Streamlit UI  (equivista_institutional.py)                │
├────────────────────────────────────────────────────────────┤
│  Service Layer        — peer_service / financials_service  │
│                       — forensic_service / aviation_service│
├────────────────────────────────────────────────────────────┤
│  Data Layer           — Polygon · Alpha Vantage · FMP      │
│                       — OpenSky · ADS-B Exchange           │
│                       — Redis cache · Parquet warm tier    │
└────────────────────────────────────────────────────────────┘
```

Each `@st.cache_data` decorator in the prototype represents a hot-path that in
production should be backed by Redis (TTL-based) plus a Parquet warm tier on
S3 for historical statements.

---

## 2. Module I — Peer Discovery & Relative Value Matrix

### 2.1 Replace `discover_peers`

The hand-curated `PEER_MAP` should be retired in favor of dynamic peer
selection based on industry classification + market-cap proximity.

**Polygon.io** — `/v3/reference/tickers`
```python
import requests
def discover_peers(ticker: str, n: int = 4) -> list[str]:
    base = "https://api.polygon.io/v3/reference/tickers"
    meta = requests.get(f"{base}/{ticker}", params={"apiKey": KEY}, timeout=8).json()
    sic  = meta["results"]["sic_code"]
    mcap = meta["results"]["market_cap"]
    pool = requests.get(base, params={
        "sic_code": sic, "active": "true", "limit": 1000, "apiKey": KEY,
    }, timeout=8).json()["results"]
    # Rank by |log(mcap_peer) - log(mcap_target)|, drop self.
    pool = [p for p in pool if p["ticker"] != ticker and p.get("market_cap")]
    pool.sort(key=lambda p: abs(math.log(p["market_cap"]) - math.log(mcap)))
    return [p["ticker"] for p in pool[:n]]
```

**FactSet RBICS** is the institutional gold standard if you have entitlements
— use the `/factset-fundamentals/v2/companies/peers` endpoint.

### 2.2 Replace `build_relative_value_matrix`

Compute ratios from TTM consolidated statements.

**Polygon.io** — `/vX/reference/financials?ticker={t}&timeframe=ttm&limit=1`

**Alpha Vantage** — combine three calls per ticker:
- `function=OVERVIEW`        → `EVToEBITDA`, `ForwardPE`, `ReturnOnAssetsTTM`
- `function=INCOME_STATEMENT` → revenue, EBITDA, interest expense
- `function=BALANCE_SHEET`    → total debt, cash, total assets

**FMP (cheapest realistic option)** — `/api/v3/key-metrics-ttm/{ticker}` returns
ROIC, EV/EBITDA, P/FCF, NetDebt/EBITDA in a single call.

```python
@st.cache_data(ttl=86400)  # 24h — fundamentals change slowly
def fetch_fundamentals(ticker: str) -> dict:
    r = requests.get(
        f"https://financialmodelingprep.com/api/v3/key-metrics-ttm/{ticker}",
        params={"apikey": FMP_KEY}, timeout=10,
    )
    r.raise_for_status()
    row = r.json()[0]
    return {
        "ROIC %":         row["roicTTM"] * 100,
        "EV/EBITDA":      row["enterpriseValueOverEBITDATTM"],
        "P/FCF":          row["pfcfRatioTTM"],
        "NetDebt/EBITDA": row["netDebtToEBITDATTM"],
        "Asset Turnover": row["assetTurnoverTTM"],
    }
```

**Altman Z-Score** must be computed manually (no vendor returns it):
```
Z = 1.2*(WC/TA) + 1.4*(RE/TA) + 3.3*(EBIT/TA) + 0.6*(MktCap/TL) + 1.0*(Sales/TA)
```

---

## 3. Module II — Forensic Accounting

Replace `generate_quality_of_earnings` with annual statement pulls:

**Alpha Vantage**
- `function=INCOME_STATEMENT&symbol={t}` → `annualReports[*].totalRevenue`
- `function=BALANCE_SHEET&symbol={t}`    → `currentNetReceivables`, `inventory`

**Polygon** — `/vX/reference/financials?timeframe=annual&limit=10`

```python
@st.cache_data(ttl=86400)
def fetch_qoe(ticker: str, years: int = 8) -> pd.DataFrame:
    r = requests.get("https://www.alphavantage.co/query", params={
        "function": "INCOME_STATEMENT", "symbol": ticker, "apikey": AV_KEY,
    }, timeout=10).json()
    rev = {row["fiscalDateEnding"][:4]: float(row["totalRevenue"])
           for row in r["annualReports"][:years]}
    b = requests.get("https://www.alphavantage.co/query", params={
        "function": "BALANCE_SHEET", "symbol": ticker, "apikey": AV_KEY,
    }, timeout=10).json()
    ar  = {row["fiscalDateEnding"][:4]: float(row["currentNetReceivables"])
           for row in b["annualReports"][:years]}
    inv = {row["fiscalDateEnding"][:4]: float(row["inventory"])
           for row in b["annualReports"][:years]}
    df = pd.DataFrame({"Year": sorted(rev),
                       "Revenue": [rev[y] for y in sorted(rev)],
                       "AccountsReceivable": [ar[y]  for y in sorted(rev)],
                       "Inventory":          [inv[y] for y in sorted(rev)]})
    df["RevenueGrowth"]   = df["Revenue"].pct_change()
    df["ARGrowth"]        = df["AccountsReceivable"].pct_change()
    df["InventoryGrowth"] = df["Inventory"].pct_change()
    return df.dropna().reset_index(drop=True)
```

The **15% accrual divergence threshold** is the Beneish/Sloan-style heuristic
(see "The Detection of Earnings Manipulation," Beneish 1999). Tune per-sector
— retail naturally runs higher AR/inventory volatility than software.

---

## 4. Module III — Corporate Aviation

### 4.1 Tail-number → ICAO24 mapping

OpenSky and ADS-B Exchange index by **ICAO24** (a 6-character hex transponder
ID), not tail number. Use the FAA registry:

- Download `ReleasableAircraft.zip` from
  `https://registry.faa.gov/database/ReleasableAircraft.zip` (refresh weekly).
- The `MASTER.txt` CSV maps `N-NUMBER` → `MODE S CODE HEX` (= ICAO24).
- Cache the lookup in Redis keyed by tail.

```python
@st.cache_data(ttl=604800)  # weekly
def tail_to_icao24(tail: str) -> str | None:
    df = pd.read_csv("MASTER.txt", dtype=str)
    row = df.loc[df["N-NUMBER"].str.strip() == tail.lstrip("N")]
    return row["MODE S CODE HEX"].iloc[0].lower() if len(row) else None
```

Corporate-jet ownership lookups (which tail belongs to which issuer) come from
**planespotters.net** (`/api/aircraft/registration/{tail}`) or specialized
products like **JetNet** / **Amstat**.

### 4.2 OpenSky Network REST

Free tier: 100 req/day anonymous, 4000/day with account, ~10s resolution.

```python
import requests, time
OPENSKY = "https://opensky-network.org/api"

@st.cache_data(ttl=300)  # 5-minute hot cache; OpenSky updates ~10s
def opensky_state(icao24: str) -> dict | None:
    r = requests.get(f"{OPENSKY}/states/all",
                     params={"icao24": icao24}, timeout=10,
                     auth=(OPENSKY_USER, OPENSKY_PASS))
    r.raise_for_status()
    states = r.json().get("states") or []
    return states[0] if states else None

@st.cache_data(ttl=3600)
def opensky_track(icao24: str, ts: int | None = None) -> list[dict]:
    """Historical track. Auth required. `time=0` returns the live track."""
    r = requests.get(f"{OPENSKY}/tracks/all",
                     params={"icao24": icao24, "time": ts or 0},
                     timeout=15, auth=(OPENSKY_USER, OPENSKY_PASS))
    r.raise_for_status()
    return r.json().get("path", [])

@st.cache_data(ttl=3600)
def opensky_flights(icao24: str, days: int = 7) -> list[dict]:
    end   = int(time.time())
    begin = end - days * 86400
    r = requests.get(f"{OPENSKY}/flights/aircraft",
                     params={"icao24": icao24, "begin": begin, "end": end},
                     timeout=15, auth=(OPENSKY_USER, OPENSKY_PASS))
    r.raise_for_status()
    return r.json()
```

The `flights/aircraft` endpoint returns `estDepartureAirport` and
`estArrivalAirport` as ICAO codes — join against the OpenFlights airports
database (`https://github.com/jpatokal/openflights/blob/master/data/airports.dat`)
to recover lat/lon and city names.

### 4.3 ADS-B Exchange (richer, paid)

ADS-B Exchange does **not** filter blocked tail numbers (PIA / FAA LADD), which
matters for corporate-jet tracking — many corporate tails are LADD-blocked on
OpenSky.

```python
RAPIDAPI_HOST = "adsbexchange-com1.p.rapidapi.com"
HEADERS = {"x-rapidapi-key": ADSBX_KEY, "x-rapidapi-host": RAPIDAPI_HOST}

@st.cache_data(ttl=300)
def adsbx_by_tail(tail: str) -> dict:
    r = requests.get(f"https://{RAPIDAPI_HOST}/v2/registration/{tail}/",
                     headers=HEADERS, timeout=10)
    r.raise_for_status()
    return r.json()
```

### 4.4 Merger-hub heuristic

The mock uses a hard-coded list. In production, build a weighted scorecard:

| Signal                                        | Weight |
|-----------------------------------------------|-------:|
| Destination is a Tier-1 banking metro (NYC, SF, London, Chicago) | 1.0 |
| Tail diverged from filed Part 91 routine schedule | 0.7 |
| Multiple hub trips within 14 days             | 0.6 |
| Counterparty issuer's tail at same FBO same day | 1.5 |

Last row is the high-conviction signal: cross-reference your fleet of tracked
tails to find co-location at FBOs (Signature, Million Air, Atlantic).

---

## 5. Caching, Rate Limiting & Cost Control

### 5.1 Streamlit cache layering

```python
@st.cache_data(ttl=300,    show_spinner=False)   # live state vectors
@st.cache_data(ttl=3600,   show_spinner=False)   # intraday quotes / news
@st.cache_data(ttl=86400,  show_spinner=False)   # fundamentals
@st.cache_data(ttl=604800, show_spinner=False)   # FAA registry, peer maps
```

For multi-user deployments, swap `@st.cache_data` for a Redis-backed wrapper:

```python
import redis, json, functools, hashlib
R = redis.Redis(host=REDIS_HOST, decode_responses=True)
def rcache(ttl: int):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            key = f"{fn.__name__}:{hashlib.md5(json.dumps([args,kwargs],default=str).encode()).hexdigest()}"
            cached = R.get(key)
            if cached: return json.loads(cached)
            val = fn(*args, **kwargs)
            R.setex(key, ttl, json.dumps(val, default=str))
            return val
        return wrapper
    return deco
```

### 5.2 Vendor rate limits (cheat sheet)

| Vendor              | Free tier              | Hard limit            | Strategy                          |
|---------------------|------------------------|-----------------------|-----------------------------------|
| Alpha Vantage       | 25 req/day             | 75 req/min (premium)  | Batch nightly to Parquet warm tier |
| Polygon.io Stocks   | 5 req/min              | Unlimited (paid)      | 1s sleep on free; pay for prod    |
| FMP                 | 250 req/day            | 750/min (Ultimate)    | Cache TTL 24h on fundamentals     |
| OpenSky (auth)      | 4000 req/day           | ~1 req/s              | 5min cache on states              |
| OpenSky (anon)      | 100 req/day            | ~1 req/s              | Don't ship without auth           |
| ADS-B Exchange      | None (paid only)       | 60/min basic plan     | Cache 5min, dedupe by tail        |

### 5.3 Failure modes

- **Wrap every external call in `tenacity.retry`** with exponential backoff.
- **Surface stale-data banners** in the UI when cache age exceeds TTL × 2.
- **Dual-source fundamentals** (Polygon primary, FMP fallback) — diff and log
  when they disagree by >5%; vendor data errors are common at the edges.

---

## 6. Replacement Checklist

When you cut over from the prototype, these are the only functions that need
to change. Everything else (UI, styling, scoring) stays as-is:

- [ ] `discover_peers`              → `peer_service.dynamic_peers`
- [ ] `build_relative_value_matrix` → `financials_service.fetch_rv_matrix`
- [ ] `generate_quality_of_earnings`→ `financials_service.fetch_qoe`
- [ ] `get_tail_numbers`            → `aviation_service.tails_for_issuer`
- [ ] `fetch_flight_history`        → `aviation_service.opensky_flights`

Each should preserve the existing return signature (DataFrame columns, list
shapes) so no UI code requires editing.

---

## 7. Compliance & Disclosure

- **Aviation data**: tracking blocked tail numbers (PIA / LADD-restricted) via
  ADS-B Exchange is legal but operationally sensitive. Document the use case.
- **Material non-public information**: aviation signals are public flight data
  but acting on inferred M&A intent without other corroboration may create
  insider-trading exposure depending on jurisdiction. Loop in compliance.
- **Vendor T&Cs**: redistribution of OpenSky / ADS-B / Polygon data to clients
  typically requires an enterprise license. Read the EULA before exposing the
  raw feed.
