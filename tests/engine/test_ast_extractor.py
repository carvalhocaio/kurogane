from pathlib import Path

import pytest

from kurogane.engine.ast_extractor import (
    extract_behavior_skeleton,
    extract_file_behavior,
    main,
)


def test_extract_behavior_skeleton_handles_empty_module() -> None:
    source = "X = 1\n"

    report = extract_behavior_skeleton(source)

    assert report == "# Behavior Skeleton: `<string>`\n\nNo functions or methods found."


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

    assert (
        "## `check(x: int, y: str, *args: int, z: bool, **kwargs: object) -> bool` (line 2)"
        in report
    )
    assert "- `x`: `int`" in report
    assert "- `y`: `str`" in report
    assert "- `*args`: `int`" in report
    assert "- `z`: `bool`" in report
    assert "- `**kwargs`: `object`" in report
    assert "- Line 3: `x >= 10`" in report
    assert "x in (1, 2)" not in report
    assert "- Line 4: `raise ValueError('too high')`" in report


def test_extract_behavior_skeleton_handles_classes_async_and_nested_defs() -> None:
    source = """
class Grader:
    class NestedRule:
        def apply(self) -> int:
            return 1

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

    assert "## `Grader.NestedRule.apply(self) -> int` (line 4)" in report
    assert "## `Grader.grade(self, score) -> None` (line 7)" in report
    assert "- `self`: _untyped_" in report
    assert "- `score`: _untyped_" in report
    assert "- Line 15: `score == 100`" in report
    assert "## `Grader.grade.helper()` (line 10)" in report
    assert "- _none_" in report
    assert "- Line 11: `score < 0`" in report
    assert "- Line 12: `raise RuntimeError('neg')`" in report
    assert "## `Grader.grade.async_helper()` (line 13)" in report


def test_extract_behavior_skeleton_raises_on_invalid_syntax() -> None:
    source = "def broken(:"

    with pytest.raises(SyntaxError, match=r"^invalid syntax.*$") as exc_info:
        extract_behavior_skeleton(source, filename="broken.py")

    assert exc_info.value.filename == "broken.py"


def test_extract_file_behavior_and_cli_main_with_tmp_path(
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


def test_extract_file_behavior_raises_for_missing_file(tmp_path: Path) -> None:
    missing = tmp_path / "missing.py"

    with pytest.raises(FileNotFoundError, match=r"^\[Errno 2\] No such file or directory:.*$"):
        extract_file_behavior(missing)
