"""Lightweight relative-link gate for the standalone documentation.

Generated figure and media placeholders under ``output/`` are intentionally
absent from the checkout, so those targets are ignored. Links inside code
fences or inline code are examples, not navigable links.
"""

from __future__ import annotations

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LINK_PATTERN = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
CODE_FENCE_PATTERN = re.compile(r"^```.*?^```", re.MULTILINE | re.DOTALL)
INLINE_CODE_PATTERN = re.compile(r"`[^`\n]*`")


def _markdown_files() -> list[Path]:
    return sorted(
        [
            *PROJECT_ROOT.glob("*.md"),
            *(PROJECT_ROOT / "docs").rglob("*.md"),
            *(PROJECT_ROOT / ".agents/skills").glob("*/SKILL.md"),
        ]
    )


def _strip_code(text: str) -> str:
    return INLINE_CODE_PATTERN.sub("", CODE_FENCE_PATTERN.sub("", text))


def _broken_links() -> list[str]:
    broken: list[str] = []
    for markdown in _markdown_files():
        text = _strip_code(markdown.read_text(encoding="utf-8"))
        for match in LINK_PATTERN.finditer(text):
            target = match.group(1).split()[0].split("#")[0]
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if target.startswith(("output/", "../output/")) or "output/figures/" in target:
                continue
            if "<" in target or ">" in target:
                continue
            destination = (markdown.parent / target).resolve()
            if not destination.is_relative_to(PROJECT_ROOT) or not destination.exists():
                broken.append(f"{markdown.relative_to(PROJECT_ROOT)} -> {target}")
    return broken


def test_relative_documentation_links_resolve():
    assert _broken_links() == []


def test_readme_directory_map_matches_canonical_layout():
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    assert "docs/manuscript/" in readme
    assert "rendered/" in readme
    assert "\n├── manuscript/" not in readme
    assert "[`output/`](output/)" not in readme
