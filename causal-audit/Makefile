# Python 3.11+, full TeX Live for PDF builds, Poppler for PDF text extraction.
PYTHON ?= python3
PDFLATEX ?= pdflatex
export PYTHONDONTWRITEBYTECODE := 1
export SOURCE_DATE_EPOCH := 1798545600
TEXFLAGS = -no-shell-escape -interaction=nonstopmode -halt-on-error
MAIN = causal-audit
OTHER = sampled-causal-recovery
CHECKS = audit eight chords two brackets records planner pooling shares
POLICIES = 21-7 21-8 10-16 10-17 7-36 7-37 5-202 5-203

.PHONY: check train policies pdf index dataset clean
check:
	@$(PYTHON) -c "import sys; assert sys.version_info >= (3,11) and __debug__, 'Python 3.11+ with assertions enabled is required'"
	@set -e; for name in $(CHECKS); do $(PYTHON) checks/$$name.py; done
	@set -e; for name in $(POLICIES); do $(PYTHON) checks/replay.py < examples/policies/$$name.json; done
	$(PYTHON) technical/check-sampled-recovery.py --grid
	$(PYTHON) index.py --check

train:
	$(PYTHON) checks/train.py --records examples/training.jsonl > examples/training.txt
	$(PYTHON) checks/records.py

policies:
	mkdir -p examples/policies
	@set -e; for name in $(POLICIES); do \
	  $(PYTHON) checks/brackets.py --policy $${name%-*} $${name#*-} > examples/policies/$$name.json; \
	  $(PYTHON) checks/replay.py < examples/policies/$$name.json; done

pdf:
	mkdir -p build/main build/companion build/guide
	@set -e; for i in 1 2 3; do \
	  $(PDFLATEX) $(TEXFLAGS) -output-directory=build/main $(MAIN).tex > build/main/run$$i.log || { tail -25 build/main/run$$i.log; exit 1; }; \
	  $(PDFLATEX) $(TEXFLAGS) -output-directory=build/guide review-guide.tex > build/guide/run$$i.log || { tail -25 build/guide/run$$i.log; exit 1; }; \
	  $(PDFLATEX) $(TEXFLAGS) -output-directory=build/companion technical/$(OTHER).tex > build/companion/run$$i.log || { tail -25 build/companion/run$$i.log; exit 1; }; done
	cp build/main/$(MAIN).pdf $(MAIN).pdf
	cp build/guide/review-guide.pdf review-guide.pdf
	cp build/companion/$(OTHER).pdf technical/$(OTHER).pdf

index:
	$(PYTHON) index.py --aux build/main build/companion

dataset:
	$(PYTHON) index.py --check
	$(PYTHON) tools/build_dataset.py build/dataset
	$(PYTHON) tools/check_dataset.py build/dataset

clean:
	rm -rf build/main build/companion build/guide build/dataset
