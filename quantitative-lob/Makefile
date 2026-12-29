.PHONY: pdf check index
pdf:
	latexmk -pdf -halt-on-error -interaction=nonstopmode quantitative-lob.tex
check:
	@set -e; for test in corecheck appcheck audit check atoms sanity; do python3 -B checks/$$test.py; done
index: pdf
	python3 index.py
