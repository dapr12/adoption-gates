PYTHON ?= python

.PHONY: all figures test paper clean

all: figures test paper

figures:
	$(PYTHON) scripts/generate_figure.py
	$(PYTHON) scripts/generate_screening_figure.py

test:
	$(PYTHON) -m pytest -q tests

paper: figures
	cd paper && pdflatex -interaction=nonstopmode main.tex && bibtex main && \
	pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex

clean:
	cd paper && rm -f *.aux *.bbl *.blg *.log *.out *.toc main.pdf
