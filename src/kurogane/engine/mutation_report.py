import argparse
import re
import subprocess
from collections.abc import Callable
from dataclasses import dataclass

RESULT_LINE_RE = re.compile(r"^\s*(?P<mutant_id>[^\s:]+):\s+(?P<status>.+?)\s*$")


@dataclass(frozen=True)
class MutantRecord:
    mutant_id: str
    status: str


@dataclass(frozen=True)
class MutationSummary:
    total: int
    killed: int
    survived: int
    mutation_score: float
    surviving_diffs: list[tuple[str, str]]


def parse_mutmut_results(
    output: str, module_prefix: str | None = None
) -> list[MutantRecord]:
    records: list[MutantRecord] = []
    for line in output.splitlines():
        match = RESULT_LINE_RE.match(line)
        if not match:
            continue
        mutant_id = match.group("mutant_id")
        status = match.group("status")
        if module_prefix and not mutant_id.startswith(module_prefix):
            continue
        if status == "not checked":
            continue
        records.append(MutantRecord(mutant_id=mutant_id, status=status))
    return records


def _run_mutmut_command(args: list[str]) -> str:
    completed = subprocess.run(
        ["mutmut", *args],
        check=False,
        capture_output=True,
        text=True,
    )
    return completed.stdout


def fetch_mutant_diff(mutant_id: str) -> str:
    return _run_mutmut_command(["show", mutant_id]).strip()


def build_mutation_summary(
    results_output: str,
    module_prefix: str | None = None,
    diff_fetcher: Callable[[str], str] = fetch_mutant_diff,
) -> MutationSummary:
    records = parse_mutmut_results(results_output, module_prefix=module_prefix)
    total = len(records)
    killed = sum(1 for r in records if r.status == "killed")
    survivors = [r for r in records if r.status == "survived"]
    survived = len(survivors)
    mutation_score = (killed / total * 100.0) if total > 0 else 0.0
    surviving_diffs = [(r.mutant_id, diff_fetcher(r.mutant_id)) for r in survivors]
    return MutationSummary(
        total=total,
        killed=killed,
        survived=survived,
        mutation_score=mutation_score,
        surviving_diffs=surviving_diffs,
    )


def format_markdown_report(summary: MutationSummary) -> str:
    lines = [
        "# Mutation Testing Report",
        "",
        f"- **Total Mutants**: {summary.total}",
        f"- **Killed**: {summary.killed}",
        f"- **Survived**: {summary.survived}",
        f"- **Mutation Score**: {summary.mutation_score:.2f}%",
        "",
    ]

    if not summary.surviving_diffs:
        lines.append("No surviving mutants.")
        return "\n".join(lines) + "\n"

    lines.append("## Surviving Mutants")
    lines.append("")
    for mutant_id, diff in summary.surviving_diffs:
        lines.append(f"### `{mutant_id}`")
        lines.append("")
        lines.append("```diff")
        lines.append(diff)
        lines.append("```")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def generate_mutation_report(module_prefix: str | None = None) -> str:
    results_output = _run_mutmut_command(["results", "--all", "true"])
    summary = build_mutation_summary(results_output, module_prefix=module_prefix)
    return format_markdown_report(summary)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Summarize mutmut results and surviving mutant diffs in Markdown."
    )
    parser.add_argument(
        "--prefix",
        default=None,
        help="Optional mutant ID prefix filter (e.g., kurogane.domain.).",
    )
    args = parser.parse_args(argv)
    print(generate_mutation_report(module_prefix=args.prefix), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
