import subprocess

import pytest

from kurogane.engine.mutation_report import (
    build_mutation_summary,
    format_markdown_report,
    main,
    parse_mutmut_results,
)


def test_parse_mutmut_results_filters_prefix_and_not_checked() -> None:
    raw = (
        "    kurogane.domain.a.x_f__mutmut_1: killed\n"
        "    kurogane.domain.a.x_f__mutmut_2: survived\n"
        "    kurogane.engine.b.x_g__mutmut_1: survived\n"
        "    kurogane.engine.b.x_g__mutmut_2: not checked\n"
        "header without colon"
    )

    records = parse_mutmut_results(raw, module_prefix="kurogane.domain.")

    assert [(r.mutant_id, r.status) for r in records] == [
        ("kurogane.domain.a.x_f__mutmut_1", "killed"),
        ("kurogane.domain.a.x_f__mutmut_2", "survived"),
    ]


def test_build_mutation_summary_and_format_with_zero_and_nonzero_survivors() -> None:
    empty_summary = build_mutation_summary("", diff_fetcher=lambda _id: "")

    empty_md = format_markdown_report(empty_summary)

    assert empty_summary.total == 0
    assert empty_summary.mutation_score == 0.0
    assert "No surviving mutants." in empty_md

    raw = (
        "    kurogane.domain.a.x_f__mutmut_1: killed\n"
        "    kurogane.domain.a.x_f__mutmut_2: survived"
    )
    summary = build_mutation_summary(raw, diff_fetcher=lambda mid: f"diff for {mid}")

    md = format_markdown_report(summary)

    assert summary.total == 2
    assert summary.killed == 1
    assert summary.survived == 1
    assert summary.mutation_score == 50.0
    assert "### `kurogane.domain.a.x_f__mutmut_2`" in md
    assert "diff for kurogane.domain.a.x_f__mutmut_2" in md


def test_generate_mutation_report_and_main_cli(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def fake_run(
        cmd: list[str],
        *,
        check: bool,
        capture_output: bool,
        text: bool,
    ) -> subprocess.CompletedProcess[str]:
        stdout = (
            "    kurogane.domain.a.x_f__mutmut_1: killed\n"
            if cmd[1] == "results"
            else ""
        )
        return subprocess.CompletedProcess(cmd, 0, stdout=stdout, stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)

    exit_code = main(["--prefix", "kurogane.domain."])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out == (
        "# Mutation Testing Report\n\n"
        "- **Total Mutants**: 1\n"
        "- **Killed**: 1\n"
        "- **Survived**: 0\n"
        "- **Mutation Score**: 100.00%\n\n"
        "No surviving mutants.\n"
    )
