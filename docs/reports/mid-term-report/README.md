# Midterm report

LaTeX source of the team's midterm report, and the built `mid-term-report.pdf`. The text in `sections/` follows the shared Word draft.

## Figures

The figures are not copied here: the report reads the charts that `notebooks/03_relatedness.ipynb` saves to `FIGURES_DIR` (`storage/output/figures/` unless `.env` says otherwise). `latexmkrc` asks `chile_pepper.config` for that folder, so the report always uses the same folder as the notebooks.

Before building, run `analyze` and then the notebook, so the charts exist and match the latest results.

## File tree

The file tree of `src/chile_pepper/` in Appendix A (`sections/file-tree.tex`) is written by hand with the `dirtree` package, one line per file or folder: update them when files are added, moved or renamed.

## Build

```bash
latexmk
```

`latexmkrc` builds `main.tex` with pdfLaTeX into `mid-term-report.pdf` in this folder, and keeps the auxiliary files in `build/` (git ignores `build/`). It needs the project's Python environment (`uv sync`), because it reads `FIGURES_DIR` through `uv run`. Commit the PDF again whenever the source or the charts change. `latexmk -xelatex` and `latexmk -lualatex` work too.

The `dirtree` package is not part of BasicTeX. If `dirtree.sty` is missing, install it into your own TeX folder (TeX Live 2025 is frozen, so it comes from the final 2025 archive; Overleaf already has it):

```bash
tlmgr --usermode --repository https://ftp.math.utah.edu/pub/tex/historic/systems/texlive/2025/tlnet-final install dirtree
```

`tlmgr --usermode` needs a user tree set up once with `tlmgr init-usertree`.

To remove the auxiliary files and the PDF:

```bash
latexmk -C
```
