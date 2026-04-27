<div align="center">

# EquiVista Ultra

**Institutional equity-research workstation — peer intelligence, forensic accounting, and alternative-data signals in a single Streamlit application.**

[![CI](https://github.com/DanielChristner49/EquiVistra/actions/workflows/ci.yml/badge.svg)](https://github.com/DanielChristner49/EquiVistra/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style: ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

</div>

---

## Overview

EquiVista Ultra is a fourteen-tab institutional research dashboard. It composes
classical fundamental analytics (Altman Z, Beneish M, Piotroski F, Sloan ratio,
EPV, reverse DCF, sensitivity, stress tests) with alternative-data streams
(corporate aviation, maritime tankers, congressional disclosures) and a
cross-stream correlation engine that surfaces clustered events.

Light (Arctic Institutional) and dark (Midnight Institutional) themes apply a
liquid-glass treatment with a sapphire brand accent.

## Architecture

```
src/equivista/
├── app.py                    # Entry point — wires everything
├── __main__.py               # `python -m equivista`
├── config/
│   ├── theme.py              # Palette switching + CSS injection
│   └── sectors.py            # Sector benchmarks
├── core/
│   ├── name_map.py           # Company-name → ticker map
│   ├── resolver.py           # Free-text resolver (Apple → AAPL)
│   ├── formatting.py         # fmt_dollar, fmt_pct, fmt_x, color_score
│   ├── series.py             # Pandas helpers
│   └── seed.py               # Deterministic mock-data seeding
├── data/
│   ├── yahoo.py              # yfinance wrapper (curl_cffi session)
│   ├── peers.py              # Auto-peer discovery + RV matrix
│   ├── political.py          # FMP STOCK Act integration (+ mock fallback)
│   ├── aviation.py           # Corporate jet tracking (OpenSky-shaped mock)
│   └── tankers.py            # Tanker voyages (AISStream-shaped mock)
├── models/
│   ├── forensics.py          # Z-score, M-score, F-score, Sloan ratio
│   ├── valuation.py          # ROIC, WACC, EPV, reverse DCF, EV/EBITDA
│   ├── stress.py             # Revenue / cost shock simulation
│   ├── forensic_accrual.py   # QoE divergence detector
│   ├── correlation.py        # Cross-stream signal engine
│   └── analyst_note.py       # Heuristic narrative generator
├── exporters/
│   ├── excel.py              # Audit workbook
│   └── pdf.py                # Tear-sheet
└── ui/
    ├── components.py         # metric_card, score_card, ticker_header
    ├── sidebar.py            # Theme toggle
    ├── inputs.py             # Ticker input row
    └── tabs/                 # One file per tab
        ├── overview.py · forensics.py · valuation.py · stress.py
        ├── insider.py · capital.py · sector.py · raw_data.py
        ├── peers.py · aviation.py · tankers.py · political.py
        ├── signals.py · pitch.py
```

The package follows the **`src/` layout** (PEP 660, modern Python convention) so
test imports never accidentally resolve to the in-tree source.

## Quick Start

### macOS / Linux

```bash
git clone https://github.com/DanielChristner49/EquiVistra.git
cd EquiVistra
make dev          # installs runtime + dev deps + pre-commit hooks
make run          # streamlit run src/equivista/app.py
```

### Windows

```cmd
git clone https://github.com/DanielChristner49/EquiVistra.git
cd EquiVistra
python -m venv .venv
.venv\Scripts\pip install -e ".[dev]"
.venv\Scripts\streamlit run src\equivista\app.py
```

### Docker

```bash
docker build -t equivista .
docker run --rm -p 8501:8501 equivista
```

Open <http://localhost:8501>.

## Configuration

Live political-trade data requires a [Financial Modeling Prep](https://site.financialmodelingprep.com/developer/docs) key.

```bash
mkdir -p ~/.streamlit
cat > .streamlit/secrets.toml <<EOF
FMP_API_KEY = "your_key_here"
EOF
```

Or via environment variable:

```bash
export FMP_API_KEY="your_key_here"
```

The application falls back to deterministic mock data when no key is set, so it
runs offline.

See [docs/data_scale_guide.md](docs/data_scale_guide.md) for production replacement
recipes (Polygon, Alpha Vantage, OpenSky, ADS-B Exchange, AISStream).

## Development

| Command            | Purpose                                       |
|--------------------|-----------------------------------------------|
| `make install`     | Install runtime dependencies                  |
| `make dev`         | Install dev deps + pre-commit hooks           |
| `make run`         | Launch the Streamlit app                      |
| `make test`        | Run pytest with coverage                      |
| `make lint`        | Lint with ruff                                |
| `make fmt`         | Auto-format code with ruff                    |
| `make typecheck`   | Run mypy                                      |
| `make cov`         | Generate HTML coverage report                 |
| `make docker`      | Build the Docker image                        |
| `make clean`       | Remove caches and build artifacts             |

The CI pipeline runs lint, mypy, pytest on Python 3.11 + 3.12 across Linux,
macOS, and Windows, then builds the Docker image.

## Tabs

| Tab            | Module                              | Source                       |
|----------------|-------------------------------------|------------------------------|
| Overview       | Headline metrics, thesis/risks      | `models/analyst_note.py`     |
| Forensics      | Altman Z, Beneish M, Piotroski F    | `models/forensics.py`        |
| Valuation Lab  | EPV, reverse DCF, sensitivity       | `models/valuation.py`        |
| Stress Test    | Revenue / cost shock                | `models/stress.py`           |
| Insider Pulse  | Form 4 transactions                 | yfinance                     |
| Capital        | WACC decomposition                  | `models/valuation.py`        |
| Sector Bench   | Sector-relative scoring radar       | `config/sectors.py`          |
| Raw Data       | Statements                          | yfinance                     |
| Peer Matrix    | Auto-discovered peers + RV table    | `data/peers.py`              |
| Aviation       | Corporate jet tracking              | `data/aviation.py`           |
| Tankers        | Oil-tanker voyages                  | `data/tankers.py`            |
| Political      | Congressional STOCK Act disclosures | `data/political.py` (FMP)    |
| Signals        | Cross-stream correlation engine     | `models/correlation.py`      |
| Pitch          | One-page institutional summary      | composes all of the above    |

## Disclaimer

This software is for research and educational purposes only. Mock data is
fictional and must not inform any investment decision. See [LICENSE](LICENSE).
