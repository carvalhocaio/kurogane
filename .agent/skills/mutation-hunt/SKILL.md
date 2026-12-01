---
name: mutation-hunt
description: Runs mutation testing with mutmut, analyzes surviving mutants via Scientific Debugging, and adds surgical tests until non-equivalent survivors reach zero.
---

# Mutation Hunt

Run mutation testing with `mutmut`, inspect every surviving mutant using Scientific Debugging, and harden `BEHAVIOR.md` and `tests/` until all non-equivalent survivors are killed.

## Workflow

1. **Run Mutation Testing and Generate Report**
   Execute `mutmut` and summarize surviving mutants:
   ```bash
   uv run mutmut run
   uv run python -m kurogane.engine.mutation_report
   ```
   (When targeting a specific package, pass `"kurogane.domain.*"` to `mutmut run` and `--prefix kurogane.domain.` to `mutation_report`.)

2. **Analyze Every Surviving Mutant (Scientific Debugging)**
   For each surviving mutant in the report, document:
   - **Mutated Line Diff**: The exact unified diff from `mutmut show <mutant_id>`.
   - **Hypothesis**: Why the current test suite failed to kill this mutant.
   - **Classification**: Whether the mutant is a **genuine blind spot** or an **equivalent mutant** (produces identical observable behavior for all valid inputs).

3. **Harden `BEHAVIOR.md` and `tests/`**
   For every **genuine blind spot**:
   - Update `BEHAVIOR.md` with the missing boundary condition, rounding edge case, or assertion.
   - Add the corresponding surgical test in `tests/` following `AGENTS.md` conventions (AAA, exact `Decimal` literals, anchored exception regexes).

4. **Verify Kill and Re-Measure**
   Re-run the test suite and mutation runner to confirm the mutant is killed and record the final Mutation Score:
   ```bash
   uv run pytest
   uv run mutmut run
   uv run python -m kurogane.engine.mutation_report
   ```
