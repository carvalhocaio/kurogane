.PHONY: sync test cov mutate lint

sync:
	uv sync

test:
	uv run pytest

cov:
	uv run pytest --cov --cov-branch --cov-report=term-missing

mutate:
	uv run mutmut run

lint:
	uv run ruff check .
	uv run ruff format --check .
