# Versioning and releases

`template_textbook` uses Semantic Versioning (or CalVer `YYYY.MM.DD[.N]`). The version
must agree in `pyproject.toml`, the package `__version__` when present,
`CITATION.cff`, and the newest versioned `CHANGELOG.md` heading.

The [manuscript configuration](../manuscript/config.yaml) distinguishes
`publication.intended_version` (0.2.0) from `publication.last_published_version`
(0.1.2). The package and citation describe the working version. Leave the
citation undated while that version is unreleased.

[CodeMeta](../../codemeta.json) and [Zenodo metadata](../../.zenodo.json)
describe the last published edition. Update both versions and the publication
record together when the next edition is published. Keep existing identifiers
with their respective deposits.

Before release: regenerate derived docs, run tests, add release notes under
`docs/releases/`, and tag only with maintainer authorization. Never move or
delete tags or minted DOIs.
