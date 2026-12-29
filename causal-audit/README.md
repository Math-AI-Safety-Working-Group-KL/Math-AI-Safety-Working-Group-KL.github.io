# Which report should a human check?

**Learning the effect of an intervention from an AI forecaster**  
**Version 1.0.1 · 29 December 2026**  
Drafted by **ChatGPT 6.3 Astra**  
Human understanding and curation of the mathematics by **Yash Lodha** (Purdue University), **Thomas Koberda** (University of Virginia) and **Arman Darbinyan** (University of Southampton)

[Four-page guide](review-guide.pdf) · [Main article](causal-audit.pdf) · [LaTeX](causal-audit.tex) · [Abstract](abstract.txt) · [Plain-text guide](summary.txt) · [Interactive lab](review-lab.html) · [Theorem index](theorems.json) · [BibTeX](citation.bib)

Two AI systems answer the same question. One routes a work order and one writes the permanent record. A human can correct just one answer before the other program reads it. Which one should the human check?

Two workflows can leave exactly the same ordinary records and call for opposite decisions. This draft studies what an auditor can learn from a forecaster trained to predict agreement. It starts with a single coin and then asks what happens when the output of one coin affects another.

The [four-page guide](review-guide.pdf) gives an elementary proof of the factor of 1,200 in the two-group example. It starts with one coin and ends with two coins that are hard to distinguish. The [source](review-guide.tex) is self-contained. The full article proves that the pooled budget is optimal and treats the general problem.

## Read by question

| Start here | Where |
|---|---|
| What are the machine, the switch, the lottery and the reply? | [Article, pp. 3–8](causal-audit.pdf#page=3) |
| When can an entire experiment be replaced by a scalar one? | [Theorem 3.1, p. 9](causal-audit.pdf#page=9) |
| How would one recover a graph with the same questions? | [Theorem 6.1, pp. 17–18](causal-audit.pdf#page=17) |
| How can an agreement forecaster compare two review policies? | [Start Part II, pp. 19–23](causal-audit.pdf#page=19) |
| What do I send, how do I vote, and why are eight replies necessary? | [Theorem 8.1, pp. 25–28](causal-audit.pdf#page=25) |
| What if only some jobs change, or the forecaster sees the job type? | [Section 9, pp. 29–32](causal-audit.pdf#page=29) |
| Does one pooled forecast beat separate forecasts? | [Theorem 9.4, pp. 33, 42–44](causal-audit.pdf#page=33) |
| What if there are 200 equally common job types? | [Proposition 9.5, p. 34](causal-audit.pdf#page=34) |
| How can the budget be independent of the group count? | [Theorem 12.4, pp. 45–48](causal-audit.pdf#page=45) |
| Does learning the right answer certify the forecaster? | [Section 10, pp. 35–37](causal-audit.pdf#page=35) |
| What if the intervention is implemented imperfectly? | [Section 11, pp. 38–39](causal-audit.pdf#page=38) |
| How are the exact budgets proved? | [Theorem 13.2, pp. 52–53](causal-audit.pdf#page=52) |
| Why do small gains cost so much to detect? | [Theorem 13.4, pp. 56–57](causal-audit.pdf#page=56) |
| What is resolved for the original MAIS questions? | [Section 16, pp. 63–64](causal-audit.pdf#page=63) |

Download `review-lab.html` and open it locally in a browser. All experiments run on the device, with no external scripts. Try both ordinary archives first, then compare the forecaster's vote with the auditor's noisy report. Panel 4 searches fixed voting rules up to 64 replies. Panel 5 compares pooled and separate forecasts. The lower bounds for all adaptive rules are proved in the paper.

## A finite answer

Test a nonpositive improvement against a gain of at least $h$. Require the false-move and missed-move probabilities each to be at most 1%. The forecaster loses at most one percentage point in expected accuracy on each menu. Reporting independently reverses each bit with probability 5%. Under the paper's model, with the indicated gains in range, the exact minimax budgets are as follows.

| Gain $h$ | Fewest replies | A fixed rule attaining the target |
|---:|---:|---|
| 4 percentage points | Impossible | Two distinct gains can produce identical replies |
| 5 percentage points | 203 | Threshold 1/40, move on at least 102 ones |
| 7 percentage points | 37 | Threshold 7/200, move on at least 19 ones |
| 10 percentage points | 17 | Threshold 1/20, move on at least 9 ones |
| 21 percentage points | 8 | Threshold 1/15, move on at least 5 ones |

An announcement gives the probabilities of hypothetical interventions. The forecaster never learns the particular intervention before guessing. Each answer is a fresh draw from its fixed policy, followed by possible reporting error. Neither an ordinary archive nor outcome data are supplied to the auditor. The question costs count calls to an already trained forecaster. They exclude training and validation.

The case study is synthetic. The results do not establish the safety or reliability of any deployed system. The two papers are research drafts for human scrutiny. Computational checks verify the indicated examples and finite certificates. They do not constitute a formal verification of the general theorems.

## Why pool two groups?

At a seven-point target, suppose there are two equally weighted groups, each with table entries between 0.1 and 0.9. A forecaster that accepts a lottery over groups and switches before seeing either draw can be queried 37 times and a majority vote suffices. If the auditor can ask about only one group at a time, even 44,400 replies cannot guarantee the two error targets. The 37-reply minimum for pooling is exact. The separate-query lower bound exceeds 1,200 times that minimum. The proof reduces every separate question to a toss of a coin whose chance of heads is either 0.4945 or 0.5055. [Read the example](causal-audit.pdf#page=33) or [check its arithmetic](checks/pooling.py).

Separate forecasts on 200 equally common templates can entirely miss a seven-point improvement if the workflows can vary across templates. The pooled design still works. Run `python3 groups.py --counts 1 2 3 21 22 200 --pairs` to see the exact pair of populations giving each detection boundary. [Group data](examples/group-limits.jsonl) cover all counts from one to two hundred.

## Generate a menu or score reported bits

Use the offline [menu planner](review.py) from this directory. The first example reproduces the article's illustrated decision. The next two show the effect of allowing a half-point error in each modeled risk. The last example prints the five rows of the concealed two-group lottery.

```sh
python3 review.py --answers 10110101
python3 review.py --gain 0.05
python3 review.py --gain 0.05 --drift 0.005
python3 review.py --gain 0.07 --two-groups
```

The program prints the actual question and decision rule or explains an impossibility under the uniform assumptions. It supports exact fractions and decimals. It knows the four exact budgets and the analytic impossibility boundary. For other feasible parameters it uses a conservative concentration bound. The planner works locally and never sends the question to a service.

## Full causal reconstruction

The [technical companion](technical/sampled-causal-recovery.pdf) of 19 December 2026 is included with its [LaTeX source](technical/sampled-causal-recovery.tex) and [checker](technical/check-sampled-recovery.py). It studies recovery of a graph and every conditional probability under different assumptions. The main article studies a causal effect and permits arbitrarily weak edges. Review [MAIS-O2](https://github.com/Math-for-AI-Safety/MAIS/blob/main/open-problems/MAIS-O2.md), [MAIS-O35](https://github.com/Math-for-AI-Safety/MAIS/blob/main/open-problems/MAIS-O35.md), [MAIS-O27](https://github.com/Math-for-AI-Safety/MAIS/blob/main/open-problems/MAIS-O27.md) and the [research agenda](https://github.com/Math-for-AI-Safety/MAIS/blob/main/agendas/A2/MAIS-A2.tex) for the original questions. Some general cases remain open.

## Reproduce the release

From this directory run the following commands as needed. The prebuilt PDFs, data, HTML and indices can be read without rebuilding anything. `make dataset` also reconstructs and checks the eight decision rules from the dataset. With the optional PyArrow and PyYAML libraries, `python3 tools/check_dataset.py build/dataset --arrow` also checks JSON ingestion and the card metadata.

```sh
make check
make train
make pdf
make index
make dataset
```

- `make check` uses Python 3.11+ and its standard library. It checks all eight decision policies, recomputes the error bounds and checks the saved training summary and theorem index.
- `make policies` regenerates all eight decision trees and checks their errors. The trees let you change the questions after each answer. The fixed votes in the table above are simpler and attain the same minimum budgets.
- `make train` reproduces the 12,000 fitted tables and the exact training-set calculations. The [check guide](checks/README.md) describes the seeds, dependence across sizes and limitations.
- `make pdf` uses pdfLaTeX with a full TeX Live installation. The guide and both papers each have a self-contained source file. `make index` refreshes page numbers and theorem locations after a build.
- `make dataset` uses Python and Poppler's `pdftotext` to rebuild the companion Hugging Face files in `build/dataset/`. The default configuration contains contextual passages. The twelve configurations are described in the generated dataset card.

Version 1.0.1 updates the provenance and credits throughout the release. The mathematical statements, proofs and computational examples are unchanged. No repository URL, release DOI or new license has been assigned.
