# ─── EquiVista — developer ergonomics ───────────────────────────────────────
SHELL := /bin/bash
PYTHON ?= python3
VENV   ?= .venv
PIP    := $(VENV)/bin/pip
PY     := $(VENV)/bin/python

.PHONY: help install dev run test lint fmt typecheck cov clean docker docker-run

help:                      ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

$(VENV)/bin/python:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip

install: $(VENV)/bin/python  ## Install runtime deps
	$(PIP) install -e .

dev: $(VENV)/bin/python     ## Install runtime + dev deps + pre-commit
	$(PIP) install -e ".[dev]"
	$(VENV)/bin/pre-commit install

run:                        ## Run the Streamlit app
	$(VENV)/bin/streamlit run src/equivista/app.py

test:                       ## Run pytest with coverage
	$(VENV)/bin/pytest

lint:                       ## Lint with ruff
	$(VENV)/bin/ruff check src tests

fmt:                        ## Auto-format
	$(VENV)/bin/ruff format src tests
	$(VENV)/bin/ruff check --fix src tests

typecheck:                  ## Mypy strict-optional check
	$(VENV)/bin/mypy src

cov:                        ## Generate HTML coverage report
	$(VENV)/bin/pytest --cov-report=html
	@echo "Open htmlcov/index.html"

clean:                      ## Remove caches and build artifacts
	rm -rf build dist *.egg-info .pytest_cache .mypy_cache .ruff_cache .coverage coverage.xml htmlcov
	find . -type d -name __pycache__ -exec rm -rf {} +

docker:                     ## Build the Docker image
	docker build -t equivista:latest .

docker-run:                 ## Run the Docker image
	docker run --rm -p 8501:8501 equivista:latest
