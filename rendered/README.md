# Retained publication artifacts

This directory holds the tracked HTML, PDF, DOCX, EPUB, and legacy
`zenodo_record.json`. The [build snapshot](build-snapshot/) preserves the
previously tracked `output/` tree. Use the [development guide](../docs/development.md)
for fresh working outputs.

## Read the archived release ledger

The [publication ledger](build-snapshot/data/publication_ledger.json) records the
release fields supplied to the historical Template workflow. The producer sets
`pairing_valid` by checking for a DOI, a GitHub release URL, a PDF digest field,
and a derivable Zenodo record URL. When the ledger supplies a Zenodo record URL,
it must match the URL derived from the DOI. Provider readback and PDF byte
verification require separate evidence.
[Historical Template pairing check](https://github.com/docxology/template/blob/7cad4f94c1fb3f59b720bc07008a4d15cca8245f/infrastructure/publishing/release_pairing.py#L33-L73)

The v0.1.1 ledger entry sets the sandbox and dry-run flags alongside the
production concept DOI. Evidence for the original invocation requires its run
receipt or command. The v0.1.1 and v0.1.2 Git tags both retain the same legacy PDF and
Zenodo record file. For the published PDF, use the version-specific release
attachment or Zenodo deposit linked below.

| Version | GitHub release | Zenodo deposit |
| --- | --- | --- |
| v0.1.1 | [Release v0.1.1](https://github.com/docxology/template_textbook/releases/tag/v0.1.1) | [Record 20693022](https://zenodo.org/records/20693022) |
| v0.1.2 | [Release v0.1.2](https://github.com/docxology/template_textbook/releases/tag/v0.1.2) | [Record 20932112](https://zenodo.org/records/20932112) |

See the project [agent guide](../AGENTS.md) and [documentation index](../docs/)
for the full map.
