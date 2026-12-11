# Final report

`main.tex` is the final report, following the course template. `main.pdf` is the compiled version and `figures/` holds every image it uses.

## Build

```bash
brew install tectonic   # one-time; fetches LaTeX packages on first run
cd report/final && tectonic main.tex
```

Or upload `main.tex` and `figures/` to Overleaf and compile with pdfLaTeX.

## Before submitting

- The references were checked against Crossref, arXiv and PyPI (all 27 match).

## Sources

The numbers come from `experiment_results/final/` (commit `bbb73d2`), `experiment_results/ablation*/`, `experiment_results/validation_demo/` and `experiment_results/carla_replay/` (Section 6.7 and Figure 6, `figures/carla_compare.png`). The section drafts in `report/*.md` hold longer versions of each part.
