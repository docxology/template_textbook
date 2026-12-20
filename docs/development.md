# Development and rendering

Use uv, Python 3.14, Pandoc with a matching `pandoc-crossref`, and XeLaTeX
with `soul` and the packages named in the [preamble](manuscript/preamble.md). Install
Linux Libertine, Linux Biolinum, and DejaVu Sans Mono for the configured
typography. Node 24, Mermaid CLI 12.2.0 (`mmdc`), and a Chromium-compatible browser
render the standalone and inline diagrams. Configure Puppeteer's browser
path if your installation does not discover it. Run the pinned renderer
without `NODE_PATH` or `NODE_OPTIONS` overrides.

Run this from a clean checkout named `template_textbook`. Use an unused path
for the external renderer clone. The recipe requires unused `manuscript` and
`docs/output` paths so it can create and remove its own temporary aliases.

```bash
(
set -eu
TEXTBOOK_ROOT="$(pwd -P)"
TEMPLATE_ROOT="$TEXTBOOK_ROOT/../textbook-render-template"
MANUSCRIPT_ALIAS="$TEXTBOOK_ROOT/manuscript"
OUTPUT_ALIAS="$TEXTBOOK_ROOT/docs/output"

for alias_path in "$MANUSCRIPT_ALIAS" "$OUTPUT_ALIAS"; do
  if [ -e "$alias_path" ] || [ -L "$alias_path" ]; then
    printf 'Use a clean checkout without %s\n' "$alias_path" >&2
    exit 1
  fi
done

remove_alias() {
  [ -L "$1" ] && [ "$(readlink "$1")" = "$2" ] && unlink "$1"
}

manuscript_owned=false
output_owned=false
cleanup() {
  if "$manuscript_owned"; then remove_alias "$MANUSCRIPT_ALIAS" docs/manuscript || true; fi
  if "$output_owned"; then remove_alias "$OUTPUT_ALIAS" ../output || true; fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

git clone https://github.com/docxology/template.git "$TEMPLATE_ROOT"
git -C "$TEMPLATE_ROOT" switch --detach 87704feae0a4490ef7dad9c931d268e8c30273c2

export UV_PYTHON=3.14
uv sync --locked --extra dev
export TEMPLATE_TEXTBOOK_TEMPLATE_ROOT="$TEMPLATE_ROOT"
export PYTHONPATH="$TEMPLATE_ROOT${PYTHONPATH:+:$PYTHONPATH}"
ln -s docs/manuscript "$MANUSCRIPT_ALIAS"
manuscript_owned=true
ln -s ../output "$OUTPUT_ALIAS"
output_owned=true
uv run --no-sync python scripts/scaffold_chapter.py
uv run --no-sync python scripts/generate_figures.py
uv run --no-sync python scripts/generate_diagrams.py
uv run --no-sync python scripts/analysis.py
uv run --no-sync python scripts/audit_textbook_quality.py --check-generated
uv run --no-sync python -m pytest tests/ --cov=src --cov-fail-under=90

# Let Stage 03 select docs/manuscript as the canonical source.
remove_alias "$MANUSCRIPT_ALIAS" docs/manuscript
manuscript_owned=false

cd "$TEMPLATE_ROOT"
uv sync --locked --no-dev --python 3.14
mkdir -p projects/working
ln -s "$TEXTBOOK_ROOT" projects/working/template_textbook
uv run --no-sync python scripts/pipeline/stage_03_render.py --project working/template_textbook --skip-manuscript-hydration
# The pinned validator still reads the root manuscript alias.
ln -s docs/manuscript "$MANUSCRIPT_ALIAS"
manuscript_owned=true
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project working/template_textbook
)
```

The scaffold command leaves existing chapters, labs, and question banks in
place. The audit checks the [standalone diagram inventory](testing_guide.md#check-generated-diagrams)
and accepts the exemplar's marked stubs. A filled fork
can use `scripts/audit_textbook_quality.py --require-complete` to require zero
reported stubs. Figures and diagrams go to `output/figures/`.

`scripts/analysis.py` writes `output/data/worked_model_summary.json`. It reads
`manuscript/assets/data/sample_dataset.csv` through the temporary root
`manuscript` alias created above. The tracked CSV lives under
`docs/manuscript/assets/data/`. The script delegates the summary to
[`textbook.analysis`](../src/textbook/analysis.py), which constructs example
grids, calculates group means and applies the fitted line at an extrapolation
point. It calls [`textbook.models`](../src/textbook/models.py) for reusable
model and statistics functions.

Native commands and Stage 04 use the temporary root `manuscript` alias.
Stage 03 selects `docs/manuscript/` while that alias is absent. The temporary
`docs/output` link routes inline Mermaid assets to the project output. The
recipe removes the links it created when the subshell exits.

The project's `output/` receives the combined PDF, HTML, EPUB, and DOCX in
the `pdf/`, `web/`, `epub/`, and `docx/` subdirectories. The
`reports/` directory contains the validation and provenance receipts.
The [publication proofs and retained build](../rendered/README.md) are historical
artifacts.
