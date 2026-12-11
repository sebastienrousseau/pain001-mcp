# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

.PHONY: help dev test lint format type-check complexity security clean examples doc-coverage docs docs-linkcheck linkcheck api deps fuzz-replay man completions reproducible check demo

# Mutation score floor for the tool handlers: 75.8% (1200 of 1584) on
# 2026-09-28 with dual-control simulation tools.
MUTATION_FLOOR ?= 75

PYTHON ?= $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo python3; fi)
POETRY ?= poetry
export PATH := $(CURDIR)/.venv/bin:$(PATH)

help: ## Show this help message
	@grep -hE '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort -u | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

ifndef UNIX_INSTALL_CONTRACT
.PHONY: install
install: ## Install production dependencies via Poetry
	$(POETRY) install --only main
endif

dev: ## Install all dependencies (including dev)
	$(POETRY) install

test: ## Run tests with the 100% line+branch coverage gate
	$(PYTHON) -m pytest tests/ \
		--cov=pain001_mcp --cov-branch \
		--cov-report=term-missing --cov-fail-under=100 -v

lint: ## Run linters (ruff + black check)
	$(PYTHON) -m ruff check pain001_mcp/ tests/ benches/ scripts/ fuzz/
	$(PYTHON) -m black --check pain001_mcp/ tests/ benches/ scripts/ fuzz/

format: ## Auto-format code (ruff fix + black)
	$(PYTHON) -m ruff check --fix pain001_mcp/ tests/ benches/ scripts/ fuzz/
	$(PYTHON) -m black pain001_mcp/ tests/ benches/ scripts/ fuzz/

type-check: ## Run mypy type checking
	$(PYTHON) -m mypy pain001_mcp/

complexity: ## Complexity gate against the committed baselines
	$(PYTHON) scripts/check_complexity.py
	$(dir $(PYTHON))complexipy pain001_mcp scripts benches examples fuzz --max-complexity-allowed 15 --quiet 2>/dev/null || \
		complexipy pain001_mcp scripts benches examples fuzz --max-complexity-allowed 15 --quiet

security: ## Run security scan (bandit)
	$(PYTHON) -m bandit -r pain001_mcp/ -c pyproject.toml 2>/dev/null || \
		$(PYTHON) -m bandit -r pain001_mcp/ -ll

clean: ## Remove build artifacts and caches
	rm -rf build/ dist/ *.egg-info .eggs/
	rm -rf .pytest_cache/ .mypy_cache/ .ruff_cache/ htmlcov/
	rm -rf coverage.xml .coverage
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete 2>/dev/null || true

examples: ## Verify every numbered example script runs
	@set -e; for example in examples/[0-9]*.py; do \
		echo "$(PYTHON) $$example"; \
		$(PYTHON) "$$example"; \
	done

doc-coverage: ## Enforce the 100% docstring coverage gate
	$(PYTHON) -m interrogate -c pyproject.toml -v pain001_mcp

# The Sphinx toolchain lives outside the Poetry environment (hash-pinned
# in requirements/docs.txt); point SPHINXBUILD at it, as DEVELOPMENT.md
# shows. Warnings are errors, as in docs.yml.
SPHINXBUILD ?= sphinx-build

docs: ## Build the manual with warnings as errors and verify author footers
	$(SPHINXBUILD) -W --keep-going -b html docs docs/_build/html
	$(PYTHON) scripts/check_links.py --html-dir docs/_build/html

docs-linkcheck: ## Check every external link in the manual via Sphinx
	$(SPHINXBUILD) -W --keep-going -b linkcheck docs docs/_build/linkcheck

linkcheck: ## Check every intra-repository Markdown link and anchor offline
	$(PYTHON) scripts/check_links.py

api: ## Check public Python API for breakage against committed AST baseline
	$(PYTHON) scripts/check_api.py

deps: ## Enforce non-increasing locked dependency baseline
	$(PYTHON) scripts/check_dependencies.py

fuzz-replay: ## Replay committed seed and regression fuzz corpus
	$(PYTHON) scripts/replay_fuzz_corpus.py

man: ## Generate build/man/pain001-mcp.1 from the CLI argument parser
	$(PYTHON) scripts/gen_cli_docs.py --man

completions: ## Generate bash, zsh and fish shell completions from the parser
	$(PYTHON) scripts/gen_cli_docs.py --completions

reproducible: ## Build wheel/sdist twice under SOURCE_DATE_EPOCH and diff SHA-256
	$(PYTHON) scripts/check_reproducible.py

# urllib's macOS proxy lookup (_scproxy) can crash inside mutmut's forked
# workers and silently drop those mutants from the score; a loopback proxy
# makes urllib skip the lookup (the tests mock the transport anyway).
mutate: export http_proxy ?= http://127.0.0.1:9
mutate: export https_proxy ?= http://127.0.0.1:9
mutate: ## Mutation testing over the tool handlers (mutmut 3, config in pyproject)
	rm -rf mutants
	$(POETRY) run mutmut run
	$(POETRY) run mutmut export-cicd-stats
	$(PYTHON) scripts/mutation_gate.py --floor $(MUTATION_FLOOR)

check: lint type-check complexity deps api linkcheck fuzz-replay test doc-coverage examples ## Run all gates

demo: ## Render terminal demo GIF using VHS
	@command -v vhs >/dev/null 2>&1 || { echo "vhs not found. Install from https://github.com/charmbracelet/vhs" >&2; exit 1; }
	PATH="$(CURDIR)/.venv/bin:$$PATH" vhs .github/demo.tape
