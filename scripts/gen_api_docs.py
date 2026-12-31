#!/usr/bin/env python3
"""Generate Starlight Markdown API reference for ``task_queue.py`` using stdlib AST.

Reads ``plugins/task-runner/scripts/task_queue.py`` directly via ``ast`` and writes
``site/src/content/docs/reference/task-queue-api.md`` with no third-party
dependencies.
"""
from __future__ import annotations

import ast
import re
import textwrap
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE_REL = Path("plugins/task-runner/scripts/task_queue.py")
SOURCE_PATH = REPO_ROOT / SOURCE_REL
OUTPUT_PATH = REPO_ROOT / "site/src/content/docs/reference/task-queue-api.md"
GITHUB_BLOB_BASE = "https://github.com/averyfreeman/task-runner/blob/main"


def _normalize_inline_code(text: str) -> str:
    """Convert reST-style double backticks to standard Markdown single backticks."""
    return text.replace("``", "`")


def _format_google_docstring(raw: str | None) -> str:
    """Render a Google-style PEP 257 docstring into clean Markdown."""
    if not raw:
        return "_No docstring provided._"

    lines = textwrap.dedent(raw).strip().splitlines()
    out: list[str] = []
    section: str | None = None
    item_buf: list[str] = []

    def flush_item() -> None:
        if not item_buf:
            return
        text = " ".join(part.strip() for part in item_buf).strip()
        if section in {"Args", "Raises"} and ":" in text:
            head, desc = text.split(":", 1)
            out.append(f"- `{head.strip()}`: {_normalize_inline_code(desc.strip())}")
        else:
            out.append(_normalize_inline_code(text))
        item_buf.clear()

    for line in lines:
        stripped = line.strip()
        if stripped in {"Args:", "Returns:", "Raises:"}:
            flush_item()
            section = stripped[:-1]
            if out and out[-1] != "":
                out.append("")
            out.append(f"**{section}**")
            out.append("")
            continue

        if section is None:
            out.append(_normalize_inline_code(line))
            continue

        if not stripped:
            flush_item()
            if out and out[-1] != "":
                out.append("")
            continue

        indent = len(line) - len(line.lstrip(" "))
        if section in {"Args", "Raises"} and indent <= 4 and re.match(r"^[A-Za-z0-9_.*-]+\s*:", stripped):
            flush_item()
            item_buf.append(stripped)
        elif item_buf:
            item_buf.append(stripped)
        else:
            item_buf.append(stripped)

    flush_item()
    return "\n".join(out).strip()


def _format_signature(node: ast.FunctionDef) -> str:
    """Build a readable Python function signature from an AST node."""
    args_src = ast.unparse(node.args)
    ret_src = f" -> {ast.unparse(node.returns)}" if node.returns is not None else ""
    return f"def {node.name}({args_src}){ret_src}"


def _source_link(lineno: int) -> str:
    """Return a Markdown link pointing to ``SOURCE_REL`` at ``lineno``."""
    return f"[`{SOURCE_REL.name}#L{lineno}`]({GITHUB_BLOB_BASE}/{SOURCE_REL.as_posix()}#L{lineno})"


def generate_markdown(source_text: str) -> str:
    """Parse ``task_queue.py`` source text and return Starlight Markdown."""
    tree = ast.parse(source_text)
    module_doc = _format_google_docstring(ast.get_docstring(tree))

    constants: list[tuple[str, str, int]] = []
    classes: list[ast.ClassDef] = []
    functions: list[ast.FunctionDef] = []

    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id.isupper():
                    constants.append((target.id, ast.unparse(node.value), node.lineno))
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            classes.append(node)
        elif isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            functions.append(node)

    parts: list[str] = [
        "---",
        "title: Task Queue CLI API Reference",
        "description: Generated API reference for plugins/task-runner/scripts/task_queue.py.",
        "---",
        "",
        f"> Generated automatically from [`{SOURCE_REL.as_posix()}`]({GITHUB_BLOB_BASE}/{SOURCE_REL.as_posix()}) via `python3 scripts/gen_api_docs.py`. Do not edit by hand.",
        "",
        module_doc,
        "",
    ]

    if constants:
        parts.extend(
            [
                "## Constants",
                "",
                "| Name | Value | Source |",
                "| :--- | :--- | :--- |",
            ]
        )
        for name, value, lineno in constants:
            escaped = value.replace("|", "\\|")
            parts.append(f"| `{name}` | `{escaped}` | {_source_link(lineno)} |")
        parts.append("")

    if classes:
        parts.extend(["## Exceptions & Classes", ""])
        for cls in classes:
            bases = ", ".join(ast.unparse(b) for b in cls.bases)
            sig = f"class {cls.name}({bases})" if bases else f"class {cls.name}"
            parts.extend(
                [
                    f"### `{cls.name}`",
                    "",
                    f"Source: {_source_link(cls.lineno)}",
                    "",
                    "```python",
                    sig,
                    "```",
                    "",
                    _format_google_docstring(ast.get_docstring(cls)),
                    "",
                ]
            )

    if functions:
        parts.extend(["## Functions", ""])
        for fn in functions:
            parts.extend(
                [
                    f"### `{fn.name}`",
                    "",
                    f"Source: {_source_link(fn.lineno)}",
                    "",
                    "```python",
                    _format_signature(fn),
                    "```",
                    "",
                    _format_google_docstring(ast.get_docstring(fn)),
                    "",
                ]
            )

    return "\n".join(parts).rstrip() + "\n"


def main() -> int:
    """Read ``task_queue.py``, generate API Markdown, and write ``OUTPUT_PATH``."""
    markdown = generate_markdown(SOURCE_PATH.read_text(encoding="utf-8"))
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(markdown, encoding="utf-8")
    print(f"Generated {OUTPUT_PATH.relative_to(REPO_ROOT)} from {SOURCE_REL.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
