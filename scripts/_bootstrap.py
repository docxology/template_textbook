"""Shared ``sys.path`` bootstrap for template_textbook scripts."""

from __future__ import annotations

import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
_PROJECT = _SCRIPTS.parent
_SRC = _PROJECT / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from template_textbook.textbook_paths import (  # noqa: E402
    DIAGRAMS_DIR,
    FIGURES_DIR,
    MANUSCRIPT,
    OUTPUT_DIR,
    PROJECT,
    SCRIPTS_DIR,
    SRC,
    ensure_project_paths,
    manuscript_dir,
    template_root,
)

__all__ = [
    "DIAGRAMS_DIR",
    "FIGURES_DIR",
    "MANUSCRIPT",
    "OUTPUT_DIR",
    "PROJECT",
    "SCRIPTS_DIR",
    "SRC",
    "ensure_project_paths",
    "manuscript_dir",
    "template_root",
]
