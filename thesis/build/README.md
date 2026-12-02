# Thesis build

Builds `thesis/output/Thesis_v4.docx` in the COMSATS MS thesis template format.

## How to rebuild (from the `ayesha/` folder)

```
sandbox/venv/bin/python3 thesis/build/make_figures_v1fix.py      # v1-style result figures (label fixes) -> output/figures_v1_regenerated/
#   then copy the used figures into output/figures_v1/ (list in sessions/2026-11-30.md, section 8)
sandbox/venv/bin/python3 thesis/build/make_diagrams_v1.py        # v1 framework diagram -> output/figures_v1/
sandbox/venv/bin/python3 thesis/build/gen_appendix_results.py    # Appendix B tables from the evaluation files
sandbox/venv/bin/python3 thesis/build/build_thesis.py            # the Word file (Thesis_v4.docx, figures from figures_v1/)
```

## Files

| File | What it does |
|---|---|
| `content/*.md` | The text of each chapter, abstract and acknowledgements (markup explained at the top of `build_thesis.py`) |
| `content/references.py` | IEEE reference entries; numbered automatically in order of first citation |
| `content/meta.py` | Names, title, committee, abbreviations. `[[...]]` = still unknown, shows yellow in Word |
| `omml.py` | Turns LaTeX equations into native, editable Word equations |
| `docx_builder.py` | Template formatting: A4, margins 1.5 / 1 in, Times New Roman, heading sizes, captions, page numbers |
| `make_figures.py` | Runs the repository's own figure scripts with thesis styling (no title inside, Times New Roman, no long dashes, 300 dpi). Writes only to `thesis/output/figures/` |
| `assets/cui_logo.png` | Logo cropped from the senior thesis PDF (replace with the official high-resolution logo) |

## Opening the Word file

Word asks "This document contains fields that may refer to other files. Update the fields?" Choose **Yes**: this
fills the Table of Contents, List of Figures and List of Tables with page numbers.

## Style checks

`build_thesis.py` stops if any long dash (— or –) or double hyphen appears in the text, and if a citation or a
cross reference does not exist.
