---
header-includes:
  - |
    ```{=latex}
    \usepackage{setspace}
    ```
---

# Front Matter {#sec:front_matter}

## About this book

*The Template Textbook* is an authored introduction to systems, models and
reproducible research. Its chapters pair worked mathematical examples and
figures with lab and practice material. Read each worked example with its
stated inputs and model assumptions. The canonical structure is declared in
`docs/manuscript/config.yaml`. Some standalone commands use a temporary
root `manuscript` alias for that directory. The build derives chapter
numbering and resolves cross-references.

## Reading and computation

The source is Markdown. The computational backbone is Python with NumPy, and
figures are regenerated through the supplied scripts. Install the project or
run from its documented environment before executing a code block. Run the
worked examples in a fresh interpreter to avoid hidden state from an earlier
calculation. Preserve the original input and record a changed-input experiment
as a new comparison.

The canonical manuscript contains authored content for all twelve configured
chapters and their associated labs and practice questions. The completeness
audit checks the configured sections for structure and draft markers. The
authoring appendix describes a separate workflow for scaffolding draft
sections in another book.

## Evidence and scope

The logistic, decay, response, normalization and fitted-line examples use
constructed inputs. The case-study observations come from the bundled
`assets/data/sample_dataset.csv` fixture. These are teaching records rather
than new empirical findings. An exact synthetic answer checks a computation;
an observation plan and independent data are needed to evaluate a real system.

Source files and generated figures support inspection and reuse. A test receipt
reports checks on the revision that produced it. The current manuscript
configuration names intended version 0.2.0 and records 0.1.2 as the last
published version. The recorded release artifacts and version DOI refer to
0.1.2. The concept DOI identifies the release series.

## Licensing

Book content uses the configured Creative Commons Attribution 4.0 license; the
computational code uses the configured Apache-2.0 license. Consult the repository
license files for the governing text. The bibliography identifies works used
by the manuscript, and the manuscript tests check that citation keys resolve
against it.
