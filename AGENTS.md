# Testing Conventions

## Structure & Naming

- Use `pytest` for all tests.
- Mirror the `src/kurogane/` package layout inside `tests/` (e.g., `src/kurogane/domain/ledger.py` -> `tests/domain/test_ledger.py`).

## Test Anatomy

- Follow strict **Arrange, Act, Assert (AAA)** separated by blank lines.
- Test **one behavior per test**.
- Use `@pytest.mark.parametrize` for boundary tables and input/output matrices.

## Assertions & Expected Values

- Assert **exact values** (use `Decimal` for financial/agronomic math), never just types or truthiness.
- **Never** call production logic inside tests to compute expected values; expected values must come strictly from `BEHAVIOR.md`.
- Anchor all exception regex checks with `^` and `$` (e.g., `pytest.raises(ValueError, match=r"^...$")`).

## Test Isolation

- Never mock internal domain modules or file reads when `tmp_path` or pure objects work.

## Quality Gates

Before marking any test task complete, both gates must pass:

1. **100% test pass rate**: `uv run pytest`
2. **>= 95% branch coverage**: `uv run pytest --cov --cov-branch --cov-report=term-missing`
