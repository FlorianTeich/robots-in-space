UV ?= uv

.PHONY: help setup run lint format format-check typecheck test coverage fuzz-test mutation-test check

help: ## Show available development commands
	@awk 'BEGIN {FS = ":.*##"} /^[a-zA-Z_-]+:.*##/ {printf "\033[36m%-14s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Create or sync the project environment and dependencies
	$(UV) sync

run: ## Run the application (pass arguments with ARGS="...")
	$(UV) run robots-in-space $(ARGS)

lint: ## Check Python code with Ruff
	$(UV) run ruff check .

format: ## Format Python code with Ruff
	$(UV) run ruff format .

format-check: ## Check formatting without changing files
	$(UV) run ruff format --check .

typecheck: ## Check types with ty
	$(UV) run ty check

test: ## Run the test suite
	$(UV) run pytest

coverage: ## Run tests with a terminal coverage report
	$(UV) run pytest --cov=robots_in_space --cov-report=term-missing --cov-fail-under=100

fuzz-test: ## Run property-based tests with Hypothesis
	$(UV) run pytest --hypothesis-show-statistics $(ARGS)

mutation-test: ## Run mutation testing with mutmut (pass filters with ARGS="...")
	$(UV) run mutmut run $(ARGS)

check: lint format-check typecheck test ## Run all non-mutating quality checks
