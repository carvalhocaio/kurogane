# kurogane (黒鋼)

> Forging trustworthy Python test suites with deterministic AST extraction, reviewable behavior specs, and closed-loop mutation testing.

`kurogane` is a specification-first reliability pipeline for Python 3.12+ domain logic. Instead of generating tests directly from implementation guesses, it extracts structural boundaries from the AST, captures human-approved contracts in `BEHAVIOR.md`, and hardens test suites until non-equivalent surviving mutants reach zero.

---

## The 4-Stage Pipeline

```
  [1. AST Skeleton] ──▶ [2. BEHAVIOR.md] ──▶ [3. AAA + Hypothesis] ──▶ [4. Mutation Hunt]
   ast_extractor.py       Human Review         pytest + Pydantic v2       mutmut + report
```

1. **Deterministic AST Extraction** ([ast_extractor.py](src/kurogane/engine/ast_extractor.py))
   Parses Python modules with `ast` to emit every function/method signature, type annotation, `Compare` boundary (`<`, `<=`, `>`, `>=`, `==`, `!=`), and `raise` contract:
   ```bash
   uv run python -m kurogane.engine.ast_extractor src/kurogane/domain/cotton_hvi.py
   ```
2. **Reviewable Behavior Specification** ([BEHAVIOR.md](BEHAVIOR.md))
   Translates extracted boundaries into `N - step`, `N`, and `N + step` truth tables, flagging ambiguous intervals or edge cases as `NEEDS REVIEW` before any test is written.
3. **Behavior-Driven & Property-Based Tests** (`tests/`)
   Enforces strict **Arrange / Act / Assert** structure, exact `Decimal` expected literals, anchored exception regexes (`^...$`), and `Hypothesis` invariants (bounds, totality, monotonicity).
4. **Closed-Loop Mutation Hardening** ([mutation_report.py](src/kurogane/engine/mutation_report.py))
   Runs `mutmut`, parses surviving mutant diffs, applies Scientific Debugging to separate equivalent mutants from genuine blind spots, and iterates until non-equivalent survivors reach zero:
   ```bash
   uv run mutmut run
   uv run python -m kurogane.engine.mutation_report
   ```

---

## Workspace Skills

| Skill | Location | Purpose |
| :--- | :--- | :--- |
| `extract-behavior` | [SKILL.md](.agent/skills/extract-behavior/SKILL.md) | Runs `ast_extractor`, builds `N ± step` tables in `BEHAVIOR.md`, and pauses for review. |
| `mutation-hunt` | [SKILL.md](.agent/skills/mutation-hunt/SKILL.md) | Runs `mutmut` + `mutation_report`, triages survivors, updates `BEHAVIOR.md`, and kills blind spots. |

---

## Empirical Domain Benchmark

Applied to `src/kurogane/domain/` ([cotton_hvi.py](src/kurogane/domain/cotton_hvi.py) and [soybean_grading.py](src/kurogane/domain/soybean_grading.py)):

| Metric | Initial Suite | After `mutation-hunt` |
| :--- | :--- | :--- |
| **Branch Coverage** | `100%` | `100%` |
| **Total Domain Mutants** | `130` | `130` |
| **Killed Mutants** | `125` | `127` |
| **Surviving Mutants** | `5` (`3` equivalent, `2` blind spots) | `3` (`3` equivalent, **`0` non-equivalent**) |
| **Mutation Score** | `96.15%` | `97.69%` (**100% effective**) |

> Even at **100% branch coverage**, mutation testing exposed two genuine blind spots in `ROUND_HALF_UP` tie-breaking (`99.985 -> 99.99`), proving why branch coverage alone is insufficient for financial and agronomic math.

---

## Local Quality Gates

```bash
uv run ruff check src/ tests/
uv run pytest --cov --cov-branch --cov-fail-under=95 --cov-report=term-missing
uv run mutmut run
uv run python -m kurogane.engine.mutation_report
```
