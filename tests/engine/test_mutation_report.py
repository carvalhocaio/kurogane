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
        "Mutant results\n"
        "--------------\n"
        "    kurogane.engine.b.x_g__mutmut_1: survived\n"
        "    kurogane.domain.a.x_f__mutmut_1: killed\n"
        "    kurogane.domain.a.x_f__mutmut_2: not checked\n"
        "    kurogane.domain.a.x_f__mutmut_3: survived\n"
    )

    records = parse_mutmut_results(raw, module_prefix="kurogane.domain.")

    assert [(r.mutant_id, r.status) for r in records] == [
        ("kurogane.domain.a.x_f__mutmut_1", "killed"),
        ("kurogane.domain.a.x_f__mutmut_3", "survived"),
    ]


def test_parse_mutmut_results_without_prefix_returns_all_checked() -> None:
    raw = (
        "    kurogane.domain.a.x_f__mutmut_1: killed\n"
        "    kurogane.engine.b.x_g__mutmut_1: survived\n"
        "    kurogane.engine.b.x_g__mutmut_2: not checked\n"
    )

    records = parse_mutmut_results(raw, module_prefix=None)

    assert [(r.mutant_id, r.status) for r in records] == [
        ("kurogane.domain.a.x_f__mutmut_1", "killed"),
        ("kurogane.engine.b.x_g__mutmut_1", "survived"),
    ]


def test_build_mutation_summary_and_format_for_zero_one_and_multiple_mutants() -> None:
    empty_summary = build_mutation_summary("", diff_fetcher=lambda _id: "")

    empty_md = format_markdown_report(empty_summary)

    assert empty_summary.total == 0
    assert empty_summary.killed == 0
    assert empty_summary.survived == 0
    assert empty_summary.mutation_score == 0.0
    assert "No surviving mutants." in empty_md

    single_raw = "    kurogane.domain.a.x_f__mutmut_1: killed\n"
    single_summary = build_mutation_summary(single_raw, diff_fetcher=lambda _id: "")

    assert single_summary.total == 1
    assert single_summary.killed == 1
    assert single_summary.survived == 0
    assert single_summary.mutation_score == 100.0

    raw = (
        "    kurogane.domain.a.x_f__mutmut_1: killed\n"
        "    kurogane.domain.a.x_f__mutmut_2: survived\n"
        "    kurogane.domain.a.x_f__mutmut_3: timeout\n"
        "    kurogane.engine.b.x_g__mutmut_1: survived"
    )
    summary = build_mutation_summary(
        raw,
        module_prefix="kurogane.domain.",
        diff_fetcher=lambda mid: f"diff for {mid}",
    )

    md = format_markdown_report(summary)

    assert summary.total == 3
    assert summary.killed == 1
    assert summary.survived == 1
    assert summary.mutation_score == pytest.approx(100.0 / 3.0)
    assert md == (
        "# Mutation Testing Report\n\n"
        "- **Total Mutants**: 3\n"
        "- **Killed**: 1\n"
        "- **Survived**: 1\n"
        "- **Mutation Score**: 33.33%\n\n"
        "## Surviving Mutants\n\n"
        "### `kurogane.domain.a.x_f__mutmut_2`\n\n"
        "```diff\n"
        "diff for kurogane.domain.a.x_f__mutmut_2\n"
        "```\n"
    )


def test_generate_mutation_report_and_main_cli_with_killed_mutant(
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
            "    kurogane.engine.b.x_g__mutmut_1: survived\n"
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


def test_main_cli_fetches_diff_for_surviving_mutant(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    calls: list[list[str]] = []

    def fake_run(
        cmd: list[str],
        *,
        check: bool,
        capture_output: bool,
        text: bool,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(cmd)
        if cmd == ["mutmut", "results", "--all", "true"]:
            stdout = "    kurogane.engine.a.x_f__mutmut_1: survived\n"
        else:
            stdout = "  --- a.py\n  +++ a.py\n  -1\n  +2  \n"
        return subprocess.CompletedProcess(cmd, 0, stdout=stdout, stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)

    exit_code = main([])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert calls == [
        ["mutmut", "results", "--all", "true"],
        ["mutmut", "show", "kurogane.engine.a.x_f__mutmut_1"],
    ]
    assert "- **Total Mutants**: 1" in captured.out
    assert "- **Survived**: 1" in captured.out
    assert "- **Mutation Score**: 0.00%" in captured.out
    assert "### `kurogane.engine.a.x_f__mutmut_1`" in captured.out
    assert "--- a.py" in captured.out
