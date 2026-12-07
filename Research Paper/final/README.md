# StableEGNN Final Manuscript Package

This directory contains the finalized, verified LaTeX source files for the StableEGNN research paper.

## Contents
* `StableEGNN_Final.tex`: The main LaTeX source file (IEEE 2-column format).
* `references.bib`: Bibliography file containing 5 references.
* `figures/`: Contains all required figures.
  * `fig1_collapse.tex` (TikZ conceptual representation collapse diagram)
  * `fig2_architecture.tex` (TikZ architecture diagram)
  * `fig3_parity_scatter.pdf` (Prediction vs Ground Truth)
  * `fig4_noise_robustness.pdf` (Perturbation analysis)
* `tables/`: Contains all separated tables (I through V).

## Compilation Instructions
To compile the document into a PDF (`StableEGNN_Final.pdf`), run `pdflatex StableEGNN_Final.tex` (and `bibtex StableEGNN_Final` followed by two more `pdflatex` runs), or upload the entire `final/` folder into an Overleaf project.

Note: All numbers and figures in this folder strictly originate from the verified `final_research` evidence package. No old baseline or non-reconciled numbers are used.
