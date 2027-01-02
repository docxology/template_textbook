"""Negative controls for config path validation and filesystem confinement.

A malformed or untrusted config must never make the audit read, or the
scaffolder write, outside the manuscript tree. These tests use real temporary
files and real subprocess entry points — no mocks.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from template_textbook.textbook_paths import manuscript_dir
from textbook.audit import run_manuscript_audit
from textbook.config import ChapterRef, validate_config

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _escape_config(directory: str, file: str = "escaped.md") -> dict:
    return {
        "book": {"title": "t"},
        "units": [
            {
                "id": "part_I",
                "title": "P",
                "directory": directory,
                "chapters": [{"file": file, "title": "A"}],
            }
        ],
    }


def test_manuscript_dir_prefers_the_documented_layout(tmp_path):
    canonical = tmp_path / "docs" / "manuscript"
    canonical.mkdir(parents=True)
    legacy = tmp_path / "manuscript"
    legacy.mkdir()
    assert manuscript_dir(tmp_path) == canonical


def test_manuscript_dir_accepts_a_legacy_checkout(tmp_path):
    legacy = tmp_path / "manuscript"
    legacy.mkdir()
    assert manuscript_dir(tmp_path) == legacy


def test_audit_rejects_absolute_chapter_path_without_reading_it(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    escaped = outside / "escaped.md"
    escaped.write_text("outside content that must not be counted " * 5, encoding="utf-8")

    report = run_manuscript_audit(tmp_path, _escape_config(str(outside)))

    assert any("must be relative" in problem for problem in report.problems)
    assert report.rows == ()
    assert report.total_words == 0
    assert report.total_stubs == 0
    assert escaped.read_text(encoding="utf-8").startswith("outside content")


def test_audit_rejects_traversal_path_without_filesystem_access(tmp_path):
    (tmp_path / "outside").mkdir()
    (tmp_path / "outside" / "escaped.md").write_text("outside content", encoding="utf-8")
    (tmp_path / "docs" / "manuscript").mkdir(parents=True)

    report = run_manuscript_audit(tmp_path, _escape_config("../outside"))

    assert any("must not contain path traversal" in problem for problem in report.problems)
    assert report.rows == ()
    assert report.total_words == 0


def test_audit_rejects_nested_chapter_filename(tmp_path):
    manuscript = tmp_path / "docs" / "manuscript"
    part = manuscript / "part_I"
    (part / "nested").mkdir(parents=True)
    (part / "nested" / "chapter.md").write_text("# Chapter\n", encoding="utf-8")

    report = run_manuscript_audit(tmp_path, _escape_config("part_I", "nested/chapter.md"))

    assert any("must be a single filename" in problem for problem in report.problems)
    assert report.rows == ()


def test_validate_config_rejects_escaping_appendices_and_front_matter():
    config = _escape_config("part_I")
    config["front_matter"] = {"files": [{"file": "../escape.md", "title": "Escape"}]}
    config["appendices"] = {"reference": [{"file": "/etc/passwd", "title": "Outside"}]}

    issues = validate_config(config)

    assert any("front_matter.files[0].file must not contain path traversal" in issue for issue in issues)
    assert any("appendices.reference[0].file must be relative" in issue for issue in issues)


def test_chapter_path_accessor_refuses_escape(tmp_path):
    chapter = ChapterRef(
        part_id="part_I",
        part_label="I",
        part_title="P",
        directory="../outside",
        file="escaped.md",
        title="A",
        enabled=True,
    )
    with pytest.raises(ValueError, match="escapes the manuscript directory"):
        chapter.path(tmp_path / "docs" / "manuscript")


def test_chapter_path_accessor_refuses_absolute_directory(tmp_path):
    chapter = ChapterRef(
        part_id="part_I",
        part_label="I",
        part_title="P",
        directory=str(tmp_path / "outside"),
        file="escaped.md",
        title="A",
        enabled=True,
    )
    with pytest.raises(ValueError, match="escapes the manuscript directory"):
        chapter.path(tmp_path / "docs" / "manuscript")


@pytest.mark.parametrize("method", ["lab_path", "question_path"])
def test_chapter_lab_and_question_accessors_refuse_escaping_unit_id(tmp_path, method):
    chapter = ChapterRef(
        part_id="../../outside",
        part_label="I",
        part_title="P",
        directory="part_I",
        file="chapter.md",
        title="A",
        enabled=True,
    )
    with pytest.raises(ValueError, match="escapes the manuscript directory"):
        getattr(chapter, method)(tmp_path / "docs" / "manuscript")


def _copy_project_shell(target: Path) -> None:
    shutil.copytree(PROJECT_ROOT / "scripts", target / "scripts")
    shutil.copytree(PROJECT_ROOT / "src", target / "src")


def _write_config(project: Path, config_text: str) -> None:
    manuscript = project / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    (manuscript / "config.yaml").write_text(config_text, encoding="utf-8")


@pytest.mark.parametrize("directory_value", ["OUTSIDE", "../outside"])
def test_scaffold_cli_refuses_to_write_outside_the_project(tmp_path, directory_value):
    project = tmp_path / "project"
    _copy_project_shell(project)
    outside = tmp_path / "outside"
    outside.mkdir()
    outside_value = str(outside) if directory_value == "OUTSIDE" else directory_value
    _write_config(
        project,
        f"""book:
  title: Test
units:
  - id: part_I
    title: P
    directory: {outside_value}
    chapters:
      - file: escaped.md
        title: Escape
""",
    )

    result = subprocess.run(
        [sys.executable, str(project / "scripts" / "scaffold_chapter.py")],
        cwd=project,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 1
    assert "refusing to write" in result.stdout
    assert list(tmp_path.rglob("escaped.md")) == []


@pytest.mark.parametrize(
    "unit_id",
    ["../escaped_unit", "../../../outside_unit", "/absolute/unit", "nested/unit"],
)
def test_scaffold_cli_refuses_traversing_unit_id(tmp_path, unit_id):
    """A traversing unit id must fail validation before any lab/question write."""
    project = tmp_path / "project"
    _copy_project_shell(project)
    _write_config(
        project,
        f"""book:
  title: Test
units:
  - id: {unit_id}
    title: P
    directory: part_I
    chapters:
      - file: chapter.md
        title: C
""",
    )

    result = subprocess.run(
        [sys.executable, str(project / "scripts" / "scaffold_chapter.py")],
        cwd=project,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 1
    assert "refusing to write" in result.stdout
    assert "units[0].id" in result.stdout
    assert list(tmp_path.rglob("lab_chapter.md")) == []
    assert list(tmp_path.rglob("q_chapter.md")) == []


@pytest.mark.parametrize(
    ("part", "expected_code", "expected_writes"),
    [("part_II", 1, 0), ("", 1, 0), ("disabled", 0, 0), ("part_I", 0, 4)],
)
def test_scaffold_cli_selects_declared_units(tmp_path, part, expected_code, expected_writes):
    """An explicit selector must name a unit, even when no chapter is enabled."""
    project = tmp_path / "project"
    _copy_project_shell(project)
    _write_config(
        project,
        """book:
  title: Test
units:
  - id: part_I
    title: First
    intro_file: intro.md
    chapters:
      - file: chapter.md
        title: Chapter
  - id: disabled
    title: Later
    chapters:
      - file: draft.md
        title: Draft
        enabled: false
""",
    )
    manuscript = project / "docs" / "manuscript"
    config_bytes = (manuscript / "config.yaml").read_bytes()
    result = subprocess.run(
        [sys.executable, "scripts/scaffold_chapter.py", "--part", part, "--force"],
        cwd=project,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == expected_code, result.stderr
    if expected_code:
        assert f"unknown part ID: {part!r}" in result.stdout
    else:
        assert f"{expected_writes} written" in result.stdout
    assert (manuscript / "config.yaml").read_bytes() == config_bytes
    if not expected_writes:
        assert list(manuscript.iterdir()) == [manuscript / "config.yaml"]
    else:
        assert {p.relative_to(manuscript).as_posix() for p in manuscript.rglob("*.md")} == {
            "part_I/intro.md",
            "part_I/chapter.md",
            "labs/part_I/lab_chapter.md",
            "questions/part_I/q_chapter.md",
        }
