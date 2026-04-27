# Architecture

## Layered design

```
┌──────────────────────────────────────────────────────────────────┐
│  src/equivista/app.py            (Streamlit entry / orchestration)│
├──────────────────────────────────────────────────────────────────┤
│  ui/        — Streamlit render code (no analytics)                │
├──────────────────────────────────────────────────────────────────┤
│  models/    — Pure analytics: forensics, valuation, correlation   │
│  exporters/ — Excel + PDF generation                              │
├──────────────────────────────────────────────────────────────────┤
│  data/      — Source-of-truth adapters (yfinance, FMP, AISStream) │
├──────────────────────────────────────────────────────────────────┤
│  core/      — Cross-cutting helpers (formatting, resolver, seed)  │
├──────────────────────────────────────────────────────────────────┤
│  config/    — Theme tokens, sector benchmarks                     │
└──────────────────────────────────────────────────────────────────┘
```

**Dependency rule**: layers depend only downward. `ui/` may import from `models/`,
`data/`, `core/`, `config/`; `models/` may import from `data/`, `core/`,
`config/`; `data/` may import from `core/`, `config/`. Never the reverse.

## Module boundaries

| Layer       | Responsibility                                           | Side effects |
|-------------|----------------------------------------------------------|--------------|
| `config/`   | Static configuration: theme tokens, sector benchmarks    | None         |
| `core/`     | Cross-cutting helpers: formatting, name resolver, seed   | None         |
| `data/`     | I/O — Yahoo / FMP / OpenSky / AISStream + mock fallback  | Network      |
| `models/`   | Pure analytics: Z-score, EPV, DCF, correlation engine    | None (pure)  |
| `exporters/`| Render to Excel / PDF                                    | Bytes only   |
| `ui/`       | Streamlit render code only                               | UI           |

`models/` MUST be pure — no Streamlit imports, no network calls. This is what
makes the analytics testable without a browser or API key.

## Caching

All `data/` modules use `@st.cache_data` with TTLs that match the freshness
expectation of each source:

| Source              | TTL      | Rationale                            |
|---------------------|----------|--------------------------------------|
| Yahoo fundamentals  | 30 min   | yfinance is rate-limited; auto-heal  |
| Auto-peer discovery | 60 min   | Sector classifications change rarely |
| Political (FMP)     | 60 min   | Disclosures land in batches          |
| Aviation flights    | 10 min   | Mock data; production = OpenSky 10s  |
| Tanker voyages      | 10 min   | AISStream is realtime; persist later |

For multi-user deployments, swap `@st.cache_data` for a Redis wrapper. See
`docs/data_scale_guide.md` § 5.

## Determinism

`core/seed.py` provides `_seed(ticker, salt)` which returns a stable 32-bit hash
of `(ticker, salt)`. All mock-data generators consume this so the same ticker
produces the same output across reloads — essential for screenshot tests and
predictable demos.

## Theme

`config/theme.py` exposes `build_tokens(is_dark: bool) -> dict` and
`inject_css(tokens: dict) -> None`. The token dict drives both Python-side
constants (used in Plotly chart layouts and inline-styled `st.markdown` HTML)
and the CSS f-string injected at startup. One toggle, two palettes, zero
duplication.

## Testing

`models/` and pure parts of `data/` (mock paths) carry > 70 % branch coverage.
`ui/` is excluded from coverage by `pyproject.toml` because Streamlit render
code requires a running browser context to exercise meaningfully — that lives
in screenshot regression CI, not unit tests.
