# Changelog

All notable changes to EquiVista are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] — 2026-04-27

### Added
- Production restructure: `src/equivista/` layered package
  (`config / core / data / models / exporters / ui`).
- Modern packaging via `pyproject.toml` (PEP 621), src-layout, editable install.
- `Makefile` with developer ergonomics: `install`, `dev`, `run`, `test`,
  `lint`, `fmt`, `typecheck`, `cov`, `docker`, `clean`.
- Multi-stage `Dockerfile` (builder + runtime), non-root user, healthcheck.
- GitHub Actions CI: ruff + mypy + pytest matrix (Py 3.11 / 3.12 ×
  Linux / macOS / Windows) + Docker build.
- `pre-commit` config (ruff, mypy, hygiene hooks).
- `docs/architecture.md`, `docs/data_scale_guide.md`.
- Test scaffolding (pytest, deterministic fixtures): resolver,
  formatting, peers, alt-data.
- Arctic Institutional (light) ⇄ Midnight Institutional (dark) theme toggle.
- Liquid-glass styling: mesh gradient, frosted-glass panels, tinted CTAs.
- Cross-stream correlation engine (`models/correlation.py`).
- Congressional STOCK Act tracker (`data/political.py`) with FMP integration.
- Maritime tanker tracker (`data/tankers.py`) — AISStream-shaped.
- Corporate aviation tracker (`data/aviation.py`) — OpenSky-shaped.

### Changed
- `app.py` is now a thin entry point; analytics live in `models/`,
  I/O in `data/`, render in `ui/`.

### Security
- `secrets.toml` and `.env` are git-ignored.
- API keys consumed exclusively via `st.secrets` / `os.environ`.
- Container runs as non-root user (uid 1001).
