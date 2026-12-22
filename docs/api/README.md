# Textbook authoring API

The project exposes a Python authoring library and checkout commands for
building and inspecting a textbook draft. Use the prepared project
environment described in the [standalone project commands](../../README.md#standalone-project-commands).
The public checkout stores its source manuscript in
[`docs/manuscript/`](../manuscript/). The checkout commands and project audit
expect a project-local `manuscript` path. In a disposable exported checkout,
create it with `ln -s docs/manuscript manuscript` if absent. For direct imports
from the checkout source, add `src` to the prepared interpreter's module path.

## Configuration and outline

| Function | Contract |
| --- | --- |
| `textbook.config.load_config(path=None)` | Reads a YAML mapping from a file or an existing manuscript directory containing `config.yaml`. Raises `FileNotFoundError` for a missing file and `ValueError` for a nonmapping root or the retired `parts` key. To inspect a public checkout without the command alias, pass `Path("docs/manuscript/config.yaml")` explicitly. |
| `textbook.config.validate_config(config)` | Returns a list of structural diagnostics. Check this before using the configured paths. The `units` list is the source of book order. |
| `textbook.config.iter_chapters(config, *, include_disabled=False)` | Returns ordered `ChapterRef` records. Disabled chapters are skipped unless requested. |
| `textbook.config.iter_unit_intros(config)` | Returns records for declared unit introductions. |
| `textbook.toc.build_toc(config)` | Builds an ordered list of `TocEntry` records from the enabled chapters. |
| `textbook.toc.chapter_number(config, part_id, file)` | Returns the numbered position of the named chapter. Raises `KeyError` when the chapter is absent from the table of contents. |

The full schema and chapter conventions are covered in the
[manuscript guide](../manuscript_guide.md). The implementation is in
[configuration](../../src/textbook/config.py) and [TOC](../../src/textbook/toc.py).

## Draft generation and auditing

`textbook.content.scaffold_chapter(chapter)`, `scaffold_lab(chapter)`,
`scaffold_question_bank(chapter)`, and `scaffold_unit_intro(intro, chapters)`
return Markdown strings. Writing those strings belongs to the caller. The
content validators return lists of diagnostics for a chapter or introduction.
Draft markers are part of scaffold output. [Source](../../src/textbook/content.py)

`textbook.audit.run_manuscript_audit(project_dir, config, *, require_present=True,
require_complete=False)` reads the project's `manuscript/` tree and returns an
`AuditReport` with table rows, word and stub totals, and detected problems.
Completion mode requires declared sections and companions and rejects draft
markers. [Audit source](../../src/textbook/audit.py)

Run the scaffold command in a prepared, disposable draft checkout.

```sh
.venv/bin/python scripts/scaffold_chapter.py --part part_I
```

Run the completion audit for the canonical book or after replacing draft markers.

```sh
.venv/bin/python scripts/audit_textbook_quality.py --require-complete
```

- The scaffold command writes introductions, chapters, labs, and question banks.
  It skips existing targets by default. Use `--force` only when deliberately
  replacing content in a disposable draft. [Scaffold command](../../scripts/scaffold_chapter.py)
- The audit reports problems and exits with status 1 if any are found.
  `--lenient` permits missing declared files while preserving structural checks.
  `--require-complete` and `--lenient` are mutually exclusive.
  `--check-generated` also checks Mermaid artifact inventory.
  [Audit command](../../scripts/audit_textbook_quality.py)

## Worked-example summary command

Run [`scripts/analysis.py`](../../scripts/analysis.py) from the textbook
checkout after setting up the temporary root manuscript alias in the
[development recipe](../development.md). The command reads the tracked
sample CSV from `docs/manuscript/assets/data/` through that alias.

```sh
uv run --no-sync python scripts/analysis.py --output-dir output/data/examples
```

The command writes `worked_model_summary.json` under the requested
directory. The default is `output/data/` under the checkout, and relative
values of `--output-dir` resolve from the current directory. The command
creates missing parents and atomically replaces an existing report at the
same path. The flag changes only where the report is written. The
[retained build snapshot](../../rendered/README.md) documents earlier
publication artifacts separately.

## Internal modules

[Constants](../../src/textbook/constants.py) define the chapter and stub
contract. [Contracts](../../src/textbook/contracts.py) hold source-bound
checks for configuration parity, numeric facts, and diagrams.
[Analysis](../../src/textbook/analysis.py) and
[models](../../src/textbook/models.py) back the worked examples.
[Visualization](../../src/visualization/) and [Mermaid](../../src/mermaid/)
supply figure and diagram generation. The [architecture guide](../architecture.md)
describes the connection to the shared Template renderer.
