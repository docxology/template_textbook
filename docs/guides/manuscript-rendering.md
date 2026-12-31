# Manuscript rendering

Manuscript sources live in `docs/manuscript/`:

- `config.yaml` — paper metadata (`paper.title`, `paper.version`, `authors`, `files`)
- `references.bib` — bibliography
- sections listed in `files`
- `figures/` — figure assets or registry

Validate that every listed section exists, is non-empty, and has no unresolved
placeholders (`{{token}}` or `<<TOKEN>>`). Render the manuscript offline to
Markdown/HTML (and PDF when Pandoc and XeLaTeX are available), describing the
rendered outputs with SHA-256 digests in a deterministic manifest.

The [validation command](../../.github/checks/render_manuscript.py) with
`--check` verifies the configuration, bibliography, exact set of configured
sections and their contents. It also checks the combined Markdown and every
requested HTML or PDF output unless the renderer recorded a skipped PDF.
After changing an input, render again before checking the same directory.
