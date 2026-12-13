# The repository standard's words (The-Beamish-Society/.github, docs/ADOPTING.md).
# CI runs `make setup` and then `make <word>` for each word in .github/workflows/ci.yml.
.DEFAULT_GOAL := help
.PHONY: help setup lint test catalog check

PYTHON ?= python3
VENV := .venv
PY := $(VENV)/bin/python

help: ## What you can run here
	@awk -F ':.*## ' '/^[a-z-]+:.*## / { printf "make %-8s %s\n", $$1, $$2 }' Makefile

setup: ## Get ready from a clean checkout
	$(PYTHON) -m venv $(VENV)
	$(PY) -m pip install --quiet --disable-pip-version-check -r requirements-dev.txt

lint: ## Validate the catalog: schema, single-homing, budgets (0 errors)
	$(PY) tools/validate.py

test: ## The tests
	$(PY) -m unittest discover -s tests

catalog: ## Published files unchanged since main; generated files match the newest bundle
	@git fetch --quiet --no-tags --depth=2 origin main
	@base=FETCH_HEAD; \
	if [ "$$(git rev-parse HEAD)" = "$$(git rev-parse FETCH_HEAD)" ]; then base=FETCH_HEAD^; fi; \
	$(PY) tools/check_catalog.py --base "$$(git rev-parse $$base)"

check: lint test catalog ## Everything CI runs through make
