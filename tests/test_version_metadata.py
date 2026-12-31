"""Verify release metadata and generated API reference stay consistent."""

from __future__ import annotations

import json
import subprocess
import sys
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_release_versions_agree() -> None:
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    config = yaml.safe_load((ROOT / "docs/manuscript/config.yaml").read_text(encoding="utf-8"))
    publication = config["publication"]
    assert publication["intended_version"] == version
    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    assert citation["version"] == version
    if publication["release_status"] == "unreleased":
        assert "date-released" not in citation
    for filename in ("codemeta.json", ".zenodo.json"):
        metadata = json.loads((ROOT / filename).read_text(encoding="utf-8"))
        assert metadata["version"] == publication["last_published_version"], filename
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## [{version}]" in changelog
    if publication["release_status"] == "unreleased":
        notes = ROOT / "docs/releases" / f"v{version}.md"
        assert notes.read_text(encoding="utf-8").splitlines()[0] == f"# v{version} — Unreleased"
        assert f"## [{version}] - Unreleased" in changelog.splitlines()


def test_changelog_introduction_precedes_the_release_notes() -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    introduction, releases = changelog.split("\n## [Unreleased]\n", 1)
    assert introduction.startswith("# Changelog\n\nAll notable changes")
    assert "[Keep a Changelog]" in introduction
    assert "[Semantic Versioning]" in introduction
    assert "All notable changes" not in releases


def test_generated_api_reference_is_current() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_api_docs.py"), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
