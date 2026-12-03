# Adoption gates and evidential standards for research software

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24793000.svg)](https://doi.org/10.5281/zenodo.24793000) [![Reproduce](https://github.com/dapr12/adoption-gates/actions/workflows/reproduce.yml/badge.svg)](https://github.com/dapr12/adoption-gates/actions/workflows/reproduce.yml)

Code, results and LaTeX source for the preprint:

> Pérez Ruiz, D. A. (2026). *Adoption Gates and Evidential Standards for Research Software in the Age of Generative AI*. Preprint. <!-- TODO: add SocArXiv DOI once posted -->

The paper argues that when publication raises a tool's visibility, a strict pre-publication adoption requirement can lock equally good projects onto different long-run paths. It also asks when such a gate screens better or worse than expert review. This repository reproduces every figure and number in the two models. No empirical data are used.

## Contents

| Path | What it is | Paper |
| --- | --- | --- |
| `scripts/generate_figure.py` | Dynamic threshold model: exact adoption trajectories | §4.1, Figure 1 |
| `scripts/generate_screening_figure.py` | Gaussian screening model: false-exclusion rates by quadrature, crossing points, optimal-score and review-only benchmarks, review shares, seeded Monte Carlo cross-check | §4.2, §9.1, Figure 2 |
| `figures/` | `feedback.pdf` (Figure 1) and `screening.pdf` (Figure 2) | |
| `results/screening_results.csv` | False-exclusion rates and review shares over the ρ grid | §4.2, §9.1 |
| `results/validation.log` | Crossing points, headline values and the maximum Monte Carlo–quadrature discrepancy | §4.2 |
| `tests/test_models.py` | Checks that the code reproduces the values reported in the paper | |
| `paper/` | LaTeX source and bibliography of the manuscript | |

## Reproduce

Requires Python 3.13. From the repository root:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
make figures   # regenerates figures/ and results/ (about a minute; the Monte Carlo check uses 10^6 draws)
make test      # checks the reported values
make paper     # builds paper/main.pdf (needs a LaTeX installation with pdflatex and bibtex)
```

Without `make`, run `python scripts/generate_figure.py`, `python scripts/generate_screening_figure.py` and `pytest -q`.

The figure scripts are deterministic. The Monte Carlo cross-check uses the fixed seed `20261201`, and the script stops with an error if it disagrees with quadrature by 0.005 or more (the observed maximum is 0.00188).

`requirements.txt` pins the versions the author tested with. The results were also reproduced with Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1 and Matplotlib 3.11.2, and the tabulated results matched the author's run with the pinned versions exactly. Every push runs the scripts, the tests and the LaTeX build on GitHub Actions (`.github/workflows/reproduce.yml`).

## Key values

| Quantity | Value |
| --- | --- |
| Valuable projects excluded at ρ = 0.3: adoption only / either route (ρ_r = 0.7) | 57.3% / 43.0% |
| Same point: review only / optimal combined score | 36.5% / 35.4% |
| ρ at which either route and adoption only cross (ρ_r = 0.5, 0.7, 0.9) | 0.644, 0.816, 0.946 |
| Share of submissions needing a reviewer assessment under the either-route rule | 76.6%–83.7% (82.8% at ρ = 0.3, ρ_r = 0.7) |

## Archiving on Zenodo

1. Push this repository to GitHub.
2. Sign in to [Zenodo](https://zenodo.org) with GitHub, open **GitHub** in your account settings, and switch the repository on.
3. Create a GitHub release (for example `v1.0.0`). Zenodo archives it and mints a DOI, using the metadata in `.zenodo.json`.
4. Put the DOI in the paper's data and code availability statement. (Done for v1.0.0: [10.5281/zenodo.24793000](https://doi.org/10.5281/zenodo.24793000).)

## How to cite

See `CITATION.cff`, or use the "Cite this repository" button on GitHub.

## Licence

Code (`scripts/`, `tests/`, build files) is released under the MIT License (`LICENSE`). The manuscript in `paper/` and the generated figures and results are released under CC BY 4.0 (`paper/LICENSE.md`).

## Use of generative AI

The code and manuscript were developed with assistance from OpenAI ChatGPT and Anthropic Claude, as described in the paper's generative AI disclosure. The author is responsible for the content.
