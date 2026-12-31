"""Exercise the same Markdown render and check commands as manuscript validation."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

RENDERER = Path(__file__).resolve().parents[1] / ".github/checks/render_manuscript.py"


def _run(root: Path, *args: str, expected: int = 0) -> str:
    # Use the script's standard-library path, as on a runner without PyYAML.
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-S",
            str(RENDERER),
            "--root",
            str(root),
            "--output-dir",
            str(root / "render"),
            *args,
        ],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == expected, result.stdout + result.stderr
    return result.stdout


@pytest.fixture
def rendered(tmp_path: Path) -> Path:
    base = tmp_path / "docs/manuscript"
    base.mkdir(parents=True)
    (base / "README.md").write_text("Test manuscript\n", encoding="utf-8")
    (base / "first.md").write_text("# First\n", encoding="utf-8")
    (base / "last.md").write_text("# Last\n", encoding="utf-8")
    (base / "references.bib").write_text("@book{example, title={Example}}\n", encoding="utf-8")
    (base / "config.yaml").write_text(
        """\
paper:
  title: Example
  version: '1.0.0'
authors:
  - name: Author
files:
  - first.md
  - last.md
""",
        encoding="utf-8",
    )
    _run(tmp_path, "--formats", "md")
    return tmp_path


@pytest.mark.parametrize("filename", ["config.yaml", "references.bib", "first.md"])
def test_check_requires_a_fresh_render_after_input_changes(rendered: Path, filename: str) -> None:
    _run(rendered, "--check")
    source = rendered / "docs/manuscript" / filename
    original = source.read_text(encoding="utf-8")
    updated = original.replace("title: Example", "title: Revised") if filename == "config.yaml" else original + "\n"
    source.write_text(updated, encoding="utf-8")
    assert f"[FAIL] manuscript.render.sources: {filename}" in _run(rendered, "--check", expected=1)
    _run(rendered, "--formats", "md")
    _run(rendered, "--check")


@pytest.mark.parametrize("field", ["bibliography", "config", "sources", "outputs"])
def test_missing_manifest_fields_fail_closed(rendered: Path, field: str) -> None:
    path = rendered / "render/render_manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    del manifest[field]
    path.write_text(json.dumps(manifest), encoding="utf-8")
    result = _run(rendered, "--check", expected=1)
    expected = {"bibliography": "references.bib", "config": "config.yaml"}.get(field, f"invalid or missing {field}")
    assert any(expected in line for line in result.splitlines() if line.startswith("[FAIL] manuscript.render."))


@pytest.mark.parametrize("change", ["add", "remove"])
def test_check_requires_exact_section_membership_with_current_config_digest(rendered: Path, change: str) -> None:
    base = rendered / "docs/manuscript"
    config = base / "config.yaml"
    text = config.read_text(encoding="utf-8")
    if change == "add":
        name = "extra.md"
        (base / name).write_text("# Extra\n", encoding="utf-8")
        text += "  - extra.md\n"
    else:
        name = "last.md"
        text = text.replace("  - last.md\n", "")  # The removed file still exists on disk.
    config.write_text(text, encoding="utf-8")
    path = rendered / "render/render_manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["config"] = hashlib.sha256(config.read_bytes()).hexdigest()
    path.write_text(json.dumps(manifest), encoding="utf-8")
    assert f"[FAIL] manuscript.render.sources: {name}" in _run(rendered, "--check", expected=1)


@pytest.mark.parametrize("payload", ["{", "null", "[]", "{}", '{"sources": {}}', '{"sources": ["first.md"]}'])
def test_invalid_manifest_is_a_check_failure(rendered: Path, payload: str) -> None:
    (rendered / "render/render_manifest.json").write_text(payload, encoding="utf-8")
    assert "[FAIL] manuscript.render.manifest:" in _run(rendered, "--check", expected=1)


@pytest.mark.parametrize("change", ["modify", "remove"])
def test_check_detects_changed_or_missing_output(rendered: Path, change: str) -> None:
    output = rendered / "render/_combined_manuscript.md"
    if change == "modify":
        output.write_text("A different manuscript\n", encoding="utf-8")
    else:
        output.unlink()
    assert "[FAIL] manuscript.render.outputs: _combined_manuscript.md" in _run(rendered, "--check", expected=1)


@pytest.mark.parametrize("omitted", ["_combined_manuscript.md", "manuscript.html"])
def test_nonempty_output_map_must_cover_each_rendered_file(rendered: Path, omitted: str) -> None:
    _run(rendered, "--formats", "md,html")
    _run(rendered, "--check")
    path = rendered / "render/render_manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    del manifest["outputs"][omitted]
    path.write_text(json.dumps(manifest), encoding="utf-8")
    assert f"[FAIL] manuscript.render.outputs: {omitted}" in _run(rendered, "--check", expected=1)


def test_only_requested_pdf_can_be_skipped(rendered: Path) -> None:
    path = rendered / "render/render_manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest.update(formats=["md", "pdf"], skipped=["pdf"])
    path.write_text(json.dumps(manifest), encoding="utf-8")
    _run(rendered, "--check")
    manifest.update(formats=["md", "html"], skipped=["html"])
    path.write_text(json.dumps(manifest), encoding="utf-8")
    assert "[FAIL] manuscript.render.manifest:" in _run(rendered, "--check", expected=1)


def test_unexpected_output_is_rejected_even_if_its_digest_matches(rendered: Path) -> None:
    path = rendered / "render/render_manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    parent_file = rendered / "outside.md"
    parent_file.write_text("Outside the render directory", encoding="utf-8")
    manifest["outputs"]["../outside.md"] = hashlib.sha256(parent_file.read_bytes()).hexdigest()
    path.write_text(json.dumps(manifest), encoding="utf-8")
    assert "[FAIL] manuscript.render.outputs: ../outside.md" in _run(rendered, "--check", expected=1)
