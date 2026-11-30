---
name: extract-behavior
description: Extracts intended behavior, exact boundary values, and exception contracts of a Python module into BEHAVIOR.md as reviewable tables before test generation.
---

# Extract Behavior

Extract a Python module's intended behavior, exact boundary conditions, and exception contracts into `BEHAVIOR.md` at the project root so a human developer can review and approve expected values before any tests are written.

## Workflow

1. **Run the AST Behavior Extractor**
   Run the deterministic AST extractor on the target module first to map every function signature, comparison operator (`<`, `<=`, `>`, `>=`, `==`, `!=`), and `raise` statement:
   ```bash
   uv run python -m kurogane.engine.ast_extractor <target_module>
   ```

2. **Read the Target Module Completely**
   Read `<target_module>` in full to understand domain context, Pydantic field constraints, rounding rules, and interactions between functions.

3. **Write or Update `BEHAVIOR.md`**
   Append or update a section for the target module in `BEHAVIOR.md` at the project root. Use Markdown tables with the exact columns:

   `| Case ID | Scenario / Boundary | Inputs | Expected Output / Exception | Status |`

   Follow these rules for every table:
   - **Boundary Triplets**: For every threshold `N` discovered by the AST extractor (`<`, `<=`, `>`, `>=`), explicitly include rows for `N - step`, `N`, and `N + step` using the domain's natural precision step (e.g., `0.1` for 1-decimal thresholds, `1` for integers, `0.01` for percentages/weights).
   - **Pydantic / Validation Constraints**: Include boundary and invalid cases for model field validators (e.g., `gt=0`, `ge=1, le=7`).
   - **Exception Contracts**: Include exact exception types and regex-matchable message strings for every `raise` path.
   - **Status Column**: Mark any ambiguous rule, gap, or implicit assumption with `NEEDS REVIEW`; otherwise mark `READY`.

4. **Stop for Human Review**
   Do **not** write any test files yet. Present `BEHAVIOR.md` to the human developer, highlight any `NEEDS REVIEW` rows, and wait for approval before proceeding to test generation.
