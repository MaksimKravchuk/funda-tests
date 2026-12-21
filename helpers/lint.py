"""Custom AST linter and secret scanner enforcing framework architecture and safety.

Rules:
- NO_SLEEP: forbids time.sleep, asyncio.sleep, and Playwright's wait_for_timeout everywhere.
- NO_ASSERT_IN_POM: forbids `assert` statements in Page Objects (raise explicit errors instead).
- NO_EXPECT_IN_POM: forbids Playwright `expect` imports/calls in Page Objects.
- STEP_IN_POM: requires an `allure.step` in every Page Object method that isn't just a locator.
- EXPECT_IN_CHECK_STEP: requires every `expect` in tests to be inside `allure.step("Check: ...")`.
- NO_HARDCODED_SECRET: blocks hardcoded Funda User-Agent tokens in repository files.
- NO_ENV_FILE: blocks staging/committing `.env` files (except `.env.example`).
"""

from __future__ import annotations

import ast
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from helpers.config import FUNDA_UA_PATTERN

_SLEEP_MODULES = frozenset({"time", "asyncio"})
_POM_DIR = "pages"
_DEFAULT_AST_ROOTS = (Path("pages"), Path("models"), Path("helpers"), Path("tests"))
_IGNORED_DIRS = frozenset(
    {
        ".git",
        ".venv",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        "allure-results",
        "allure-report",
        "test-results",
        "playwright-report",
    }
)
_ENV_UUID_PATTERN = re.compile(
    r"FUNDA_USER_AGENT\s*[:=].*"
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)


@dataclass(frozen=True)
class Violation:
    path: Path
    line: int
    col: int
    code: str
    message: str

    def format(self) -> str:
        return f"{self.path}:{self.line}:{self.col}: {self.code} {self.message}"


def _is_page_object(path: Path) -> bool:
    return _POM_DIR in path.parts and "tests" not in path.parts


def _is_step(node: ast.AST) -> bool:
    return isinstance(node, ast.Call) and ast.unparse(node.func) == "allure.step"


def _is_check_step(node: ast.expr) -> bool:
    return (
        isinstance(node, ast.Call)
        and _is_step(node)
        and bool(node.args)
        and ast.unparse(node.args[0]).lstrip("f'\"").startswith("Check: ")
    )


def _needs_step(method: ast.FunctionDef) -> bool:
    """Locator getters, properties and dunder methods do nothing on the page."""
    is_property = any(ast.unparse(item) == "property" for item in method.decorator_list)
    is_locator_getter = (
        not method.name.startswith("_")
        and method.returns is not None
        and ast.unparse(method.returns) == "Locator"
    )
    return not (is_property or is_locator_getter or method.name.startswith("__"))


def _is_secret_env_file(path: Path) -> bool:
    name = path.name
    return name == ".env" or (name.startswith(".env.") and name != ".env.example")


class _RuleVisitor(ast.NodeVisitor):
    def __init__(self, path: Path, *, is_pom: bool) -> None:
        self.path = path
        self.is_pom = is_pom
        self.is_test = "tests" in path.parts
        self._in_check_step = False
        self.violations: list[Violation] = []
        self._sleep_module_aliases: set[str] = set()
        self._sleep_func_aliases: set[str] = set()
        self._expect_aliases: set[str] = set()

    def _add(self, node: ast.AST, code: str, message: str) -> None:
        self.violations.append(
            Violation(
                path=self.path,
                line=getattr(node, "lineno", 1),
                col=getattr(node, "col_offset", 0) + 1,
                code=code,
                message=message,
            )
        )

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            if alias.name in _SLEEP_MODULES:
                self._sleep_module_aliases.add(alias.asname or alias.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        module = node.module or ""
        for alias in node.names:
            bound_name = alias.asname or alias.name
            if module in _SLEEP_MODULES and alias.name == "sleep":
                self._sleep_func_aliases.add(bound_name)
                self._add(
                    node,
                    "NO_SLEEP",
                    f"Do not import '{module}.sleep'; use Playwright auto-waiting instead.",
                )
            if self.is_pom and alias.name == "expect":
                self._expect_aliases.add(bound_name)
                self._add(
                    node,
                    "NO_EXPECT_IN_POM",
                    "Do not import 'expect' in Page Objects; keep assertions in tests "
                    "and raise explicit exceptions in POMs.",
                )
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        for method in node.body:
            if (
                self.is_pom
                and isinstance(method, ast.FunctionDef)
                and _needs_step(method)
                and not any(_is_step(child) for child in ast.walk(method))
            ):
                self._add(
                    method,
                    "STEP_IN_POM",
                    f"Wrap the body of '{method.name}' in 'with allure.step(...)'.",
                )
        self.generic_visit(node)

    def visit_With(self, node: ast.With) -> None:
        outer = self._in_check_step
        self._in_check_step = outer or any(_is_check_step(i.context_expr) for i in node.items)
        self.generic_visit(node)
        self._in_check_step = outer

    def visit_Assert(self, node: ast.Assert) -> None:
        if self.is_pom:
            self._add(
                node,
                "NO_ASSERT_IN_POM",
                "Do not use 'assert' in Page Objects; raise an explicit exception "
                "(e.g. ValueError/RuntimeError) instead.",
            )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        func = node.func
        if isinstance(func, ast.Attribute):
            if func.attr == "wait_for_timeout":
                self._add(
                    node,
                    "NO_SLEEP",
                    "Do not use 'wait_for_timeout'; wait on a locator or condition instead.",
                )
            elif (
                func.attr == "sleep"
                and isinstance(func.value, ast.Name)
                and func.value.id in self._sleep_module_aliases
            ):
                self._add(
                    node,
                    "NO_SLEEP",
                    "Do not call 'sleep'; use Playwright auto-waiting instead.",
                )
            elif self.is_pom and func.attr == "expect":
                self._add(
                    node,
                    "NO_EXPECT_IN_POM",
                    "Do not call 'expect' in Page Objects; keep assertions in tests "
                    "and raise explicit exceptions in POMs.",
                )
        elif isinstance(func, ast.Name):
            if self.is_test and func.id == "expect" and not self._in_check_step:
                self._add(
                    node,
                    "EXPECT_IN_CHECK_STEP",
                    "Put 'expect' inside 'with allure.step(\"Check: <what is checked>\")'.",
                )
            if func.id in self._sleep_func_aliases:
                self._add(
                    node,
                    "NO_SLEEP",
                    "Do not call 'sleep'; use Playwright auto-waiting instead.",
                )
            elif self.is_pom and (func.id == "expect" or func.id in self._expect_aliases):
                self._add(
                    node,
                    "NO_EXPECT_IN_POM",
                    "Do not call 'expect' in Page Objects; keep assertions in tests "
                    "and raise explicit exceptions in POMs.",
                )
        self.generic_visit(node)


def check_source(source: str, path: Path) -> list[Violation]:
    """Run AST framework rules on a single Python source string."""
    tree = ast.parse(source, filename=str(path))
    visitor = _RuleVisitor(path, is_pom=_is_page_object(path))
    visitor.visit(tree)
    return visitor.violations


def check_secrets(text: str, path: Path) -> list[Violation]:
    """Scan text content for hardcoded Funda User-Agent tokens."""
    violations: list[Violation] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        match = FUNDA_UA_PATTERN.search(line) or _ENV_UUID_PATTERN.search(line)
        if match:
            violations.append(
                Violation(
                    path=path,
                    line=lineno,
                    col=match.start() + 1,
                    code="NO_HARDCODED_SECRET",
                    message=(
                        "Detected hardcoded FUNDA_USER_AGENT secret. "
                        "Keep it only in gitignored .env or GitHub Actions Secrets."
                    ),
                )
            )
    return violations


def _iter_repo_files(root: Path) -> list[Path]:
    if root.is_file():
        return [root]
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if any(part in _IGNORED_DIRS for part in path.parts):
            continue
        if path.is_file() and not _is_secret_env_file(path):
            files.append(path)
    return files


def _read_text_if_not_binary(path: Path) -> str | None:
    raw = path.read_bytes()
    if b"\x00" in raw[:8192]:
        return None
    return raw.decode("utf-8", errors="ignore")


def check_paths(roots: tuple[Path, ...] = _DEFAULT_AST_ROOTS) -> list[Violation]:
    """Run AST rules on Python files and secret scanning across repo files."""
    violations: list[Violation] = []
    for root in roots:
        if not root.exists():
            continue
        for file_path in _iter_repo_files(root):
            text = _read_text_if_not_binary(file_path)
            if text is None:
                continue
            violations.extend(check_secrets(text, file_path))
            if file_path.suffix == ".py":
                violations.extend(check_source(text, file_path))
    return violations


def check_staged() -> list[Violation]:
    """Validate staged git index contents before commit (blocks .env and secrets)."""
    git_bin = shutil.which("git")
    if git_bin is None:
        raise RuntimeError("git executable not found on PATH.")

    listed = subprocess.run(  # noqa: S603
        [git_bin, "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"],
        check=True,
        capture_output=True,
    )
    raw_names = [name for name in listed.stdout.decode("utf-8").split("\0") if name]
    violations: list[Violation] = []

    for rel_name in raw_names:
        path = Path(rel_name)
        if _is_secret_env_file(path):
            violations.append(
                Violation(
                    path=path,
                    line=1,
                    col=1,
                    code="NO_ENV_FILE",
                    message="Refusing to commit .env file; store secrets locally outside git.",
                )
            )
            continue

        blob = subprocess.run(  # noqa: S603
            [git_bin, "show", f":{rel_name}"],
            check=True,
            capture_output=True,
        ).stdout
        if b"\x00" in blob[:8192]:
            continue
        text = blob.decode("utf-8", errors="ignore")
        violations.extend(check_secrets(text, path))
        if path.suffix == ".py":
            violations.extend(check_source(text, path))

    return violations


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--staged"]:
        violations = check_staged()
    elif args:
        violations = check_paths(tuple(Path(arg) for arg in args))
    else:
        violations = check_paths((Path("."),))

    for violation in violations:
        print(violation.format(), file=sys.stderr)
    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
