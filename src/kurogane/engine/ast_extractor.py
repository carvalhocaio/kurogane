import argparse
import ast
from dataclasses import dataclass
from pathlib import Path

BOUNDARY_OPS = (ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Eq, ast.NotEq)


@dataclass(frozen=True)
class ArgSpec:
    name: str
    annotation: str | None


@dataclass(frozen=True)
class BoundaryCompare:
    lineno: int
    expression: str


@dataclass(frozen=True)
class RaiseSpec:
    lineno: int
    statement: str


@dataclass(frozen=True)
class FunctionBehavior:
    qualname: str
    lineno: int
    args: list[ArgSpec]
    returns: str | None
    compares: list[BoundaryCompare]
    raises: list[RaiseSpec]


class _FunctionBodyVisitor(ast.NodeVisitor):
    def __init__(self) -> None:
        self.compares: list[BoundaryCompare] = []
        self.raises: list[RaiseSpec] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        return None

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        return None

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        return None

    def visit_Compare(self, node: ast.Compare) -> None:
        if any(isinstance(op, BOUNDARY_OPS) for op in node.ops):
            self.compares.append(
                BoundaryCompare(lineno=node.lineno, expression=ast.unparse(node))
            )
        self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> None:
        self.raises.append(RaiseSpec(lineno=node.lineno, statement=ast.unparse(node)))
        self.generic_visit(node)


def _format_arg(arg: ast.arg, prefix: str = "") -> ArgSpec:
    annotation = ast.unparse(arg.annotation) if arg.annotation is not None else None
    return ArgSpec(name=f"{prefix}{arg.arg}", annotation=annotation)


def _extract_args(args: ast.arguments) -> list[ArgSpec]:
    specs: list[ArgSpec] = []
    for arg in args.posonlyargs:
        specs.append(_format_arg(arg))
    for arg in args.args:
        specs.append(_format_arg(arg))
    if args.vararg is not None:
        specs.append(_format_arg(args.vararg, prefix="*"))
    for arg in args.kwonlyargs:
        specs.append(_format_arg(arg))
    if args.kwarg is not None:
        specs.append(_format_arg(args.kwarg, prefix="**"))
    return specs


def _collect_functions(
    node: ast.AST, prefix: str = ""
) -> list[FunctionBehavior]:
    functions: list[FunctionBehavior] = []

    for child in ast.iter_child_nodes(node):
        if isinstance(child, ast.ClassDef):
            class_prefix = f"{prefix}.{child.name}" if prefix else child.name
            functions.extend(_collect_functions(child, prefix=class_prefix))
        elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
            qualname = f"{prefix}.{child.name}" if prefix else child.name
            visitor = _FunctionBodyVisitor()
            for stmt in child.body:
                visitor.visit(stmt)
            returns = (
                ast.unparse(child.returns) if child.returns is not None else None
            )
            functions.append(
                FunctionBehavior(
                    qualname=qualname,
                    lineno=child.lineno,
                    args=_extract_args(child.args),
                    returns=returns,
                    compares=visitor.compares,
                    raises=visitor.raises,
                )
            )
            functions.extend(_collect_functions(child, prefix=qualname))

    return functions


def extract_behavior_skeleton(source: str, filename: str = "<string>") -> str:
    tree = ast.parse(source, filename=filename)
    functions = _collect_functions(tree)

    lines: list[str] = [f"# Behavior Skeleton: `{filename}`", ""]

    if not functions:
        lines.append("No functions or methods found.")
        return "\n".join(lines)

    for func in functions:
        args_rendered = ", ".join(
            f"{arg.name}: {arg.annotation}" if arg.annotation else arg.name
            for arg in func.args
        )
        return_rendered = f" -> {func.returns}" if func.returns else ""
        lines.append(f"## `{func.qualname}({args_rendered}){return_rendered}` (line {func.lineno})")
        lines.append("")

        lines.append("### Arguments")
        if func.args:
            for arg in func.args:
                ann = f"`{arg.annotation}`" if arg.annotation else "_untyped_"
                lines.append(f"- `{arg.name}`: {ann}")
        else:
            lines.append("- _none_")
        lines.append("")

        lines.append("### Boundary Comparisons")
        if func.compares:
            for comp in func.compares:
                lines.append(f"- Line {comp.lineno}: `{comp.expression}`")
        else:
            lines.append("- _none_")
        lines.append("")

        lines.append("### Raise Statements")
        if func.raises:
            for exc in func.raises:
                lines.append(f"- Line {exc.lineno}: `{exc.statement}`")
        else:
            lines.append("- _none_")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def extract_file_behavior(path: Path) -> str:
    source = path.read_text(encoding="utf-8")
    return extract_behavior_skeleton(source, filename=str(path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Extract deterministic AST behavior skeleton from a Python file."
    )
    parser.add_argument("path", type=Path, help="Path to the Python file to inspect.")
    args = parser.parse_args(argv)
    print(extract_file_behavior(args.path), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
