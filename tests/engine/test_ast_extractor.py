from pathlib import Path

import pytest

from kurogane.engine.ast_extractor import (
    extract_behavior_skeleton,
    main,
)


def test_extract_behavior_skeleton_handles_empty_module() -> None:
    source = "X = 1\n"

    report = extract_behavior_skeleton(source, filename="empty.py")

    assert report == "# Behavior Skeleton: `empty.py`\n\nNo functions or methods found."


def test_extract_behavior_skeleton_extracts_function_boundaries_and_raises() -> None:
    source = """
def check(x: int, /, y: str = "a", *args: int, z: bool, **kwargs: object) -> bool:
    if x >= 10:
        raise ValueError("too high")
    if x in (1, 2):
        return True
    return False
"""

    report = extract_behavior_skeleton(source, filename="sample.py")

    assert "## `check(x: int, y: str, *args: int, z: bool, **kwargs: object) -> bool` (line 2)" in report
    assert "- `*args`: `int`" in report
    assert "- `**kwargs`: `object`" in report
    assert "- Line 3: `x >= 10`" in report
    assert "x in (1, 2)" not in report
    assert "- Line 4: `raise ValueError('too high')`" in report


def test_extract_behavior_skeleton_handles_classes_async_and_nested_defs() -> None:
    source = """
class Grader:
    async def grade(self, score) -> None:
        class Inner:
            pass
        def helper():
            if score < 0:
                raise RuntimeError("neg")
        async def async_helper():
            pass
        if score == 100:
            return None
"""

    report = extract_behavior_skeleton(source, filename="nested.py")

    assert "## `Grader.grade(self, score) -> None` (line 3)" in report
    assert "- `self`: _untyped_" in report
    assert "- Line 11: `score == 100`" in report
    assert "## `Grader.grade.helper()` (line 6)" in report
    assert "- _none_" in report
    assert "- Line 7: `score < 0`" in report
    assert "- Line 8: `raise RuntimeError('neg')`" in report
    assert "## `Grader.grade.async_helper()` (line 9)" in report


def test_extract_file_behavior_and_cli_main(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    target = tmp_path / "mod.py"
    target.write_text("def ping() -> int:\n    return 1\n", encoding="utf-8")

    exit_code = main([str(target)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out == (
        f"# Behavior Skeleton: `{target}`\n\n"
        "## `ping() -> int` (line 1)\n\n"
        "### Arguments\n"
        "- _none_\n\n"
        "### Boundary Comparisons\n"
        "- _none_\n\n"
        "### Raise Statements\n"
        "- _none_\n"
    )
