# Contributing to EquiVista

Thanks for your interest. This document captures the rules of the road.

## Quick setup

```bash
make dev          # creates .venv, installs deps, installs pre-commit hooks
```

`pre-commit` runs ruff, ruff-format, and mypy on every commit. To bypass once
(not recommended): `git commit --no-verify`.

## Code style

- **Formatter:** [ruff format](https://docs.astral.sh/ruff/) (line length 100)
- **Linter:** ruff with the rule set declared in `pyproject.toml`
- **Types:** mypy `strict_optional`. Add type hints to all public functions.
- **Imports:** sorted by ruff's `I` rule. Absolute imports only inside the
  `equivista` package.

Run all checks locally:

```bash
make lint typecheck test
```

## Adding a new tab

1. Create `src/equivista/ui/tabs/<your_tab>.py` exposing `render(...)`.
2. Wire it into `src/equivista/app.py` (`tabs = st.tabs([...])`).
3. If the tab depends on a new data source, add a module under `src/equivista/data/`
   and a model under `src/equivista/models/` for the analytics.
4. Cover pure functions with tests in `tests/`.

## Adding a new model / metric

1. Implement in `src/equivista/models/<area>.py`.
2. Test it in `tests/test_<area>.py` with deterministic seeded inputs.
3. If the metric is referenced from the executive analyst-note generator,
   update `models/analyst_note.py`.

## Tests

```bash
make test          # pytest with coverage
make cov           # HTML report → htmlcov/index.html
```

Aim for ≥ 70 % branch coverage on new pure modules. UI rendering code is
excluded from coverage by `pyproject.toml`.

## Dependency policy

- Runtime dependencies are pinned-loosely in `pyproject.toml`.
- Avoid heavy or duplicate dependencies. Justify anything new in the PR.
- Security-only updates land directly on `main`. Feature deps go through PR.

## Commit messages

Conventional Commits style:

```
feat(political): add committee-membership weighting to signal score
fix(yahoo): retry once when rate-limit poisons the cache
docs(readme): add Docker quick-start
```

## Pull requests

- One logical change per PR.
- Include a short description of what changed and why.
- Verify CI passes before requesting review.
- New endpoints / data sources require a section in `docs/data_scale_guide.md`
  describing rate limits, auth, and replacement instructions.
