---
language:
- en
pretty_name: "Which report should a human check? Causal audits and sampled decisions (v1.0.1)"
tags:
- mathematics
- ai-safety
- causal-inference
- decision-theory
- mathematical-reasoning
- synthetic-data
- research-corpus
@@configs@@
---

# Which report should a human check?

**Source release 1.0.1, 29 December 2026.** Drafted by ChatGPT 6.3 Astra.
Human understanding and curation of the mathematics by Yash Lodha (Purdue University), Thomas Koberda (University of Virginia) and Arman Darbinyan (University of Southampton).

This revision updates provenance and credits. The mathematical results and synthetic experiments are unchanged.

Two AI systems give a yes-or-no answer to the same question. A reviewer can correct just one answer before it is used downstream. This corpus studies how to make that choice using a third system trained to predict whether the two answers agree.

[Four-page guide](documents/review-guide.pdf) · [Guide LaTeX](documents/review-guide.tex) · [Read the main article](documents/causal-audit.pdf) · [Main LaTeX](documents/causal-audit.tex) · [Technical companion](documents/technical/sampled-causal-recovery.pdf) · [Companion LaTeX](documents/technical/sampled-causal-recovery.tex) · [Download the offline lab](documents/review-lab.html) · [BibTeX](documents/citation.bib)

## What the research says

In the hidden-input model a lottery over two interventions turns the advantage of an agreement prediction into the difference of two failure probabilities. Under a per-menu regret allowance of 0.01 and an independent probability 0.05 of reversing each reply, distinguishing no benefit from improvements of 5, 7, 10 or 21 percentage points requires exactly 203, 37, 17 or 8 replies, respectively, at one percent error on each side. These are worst-case counts with access only to samples of an existing policy. No guarantee is imposed for intermediate gains.

In a second experiment with two equally weighted groups and a seven-point target, the pooled minimum is 37 replies. Even 44,400 queries about the groups separately are insufficient in the worst case. The latter result is a lower bound. The synthetic learning study fits a forecaster from agreement labels. It separates good advice about a particular decision from a global regret guarantee. The included 19 December companion addresses full graph and table recovery. See the main article, pp. 63–64, for the precise scope concerning [MAIS-O2](https://github.com/Math-for-AI-Safety/MAIS/blob/main/open-problems/MAIS-O2.md), [MAIS-O35](https://github.com/Math-for-AI-Safety/MAIS/blob/main/open-problems/MAIS-O35.md) and [MAIS-O27](https://github.com/Math-for-AI-Safety/MAIS/blob/main/open-problems/MAIS-O27.md).

## Configurations

| Configuration | Records | Unit |
|---|---:|---|
| `passages` (default) | @@passages@@ | One article topic or companion subsection, with exact LaTeX and context |
| `papers` | @@papers@@ | Complete LaTeX, mechanically extracted PDF text, checksums and citation |
| `sections` | @@sections@@ | Contiguous source spanning a section or introductory material |
| `theorems` | @@theorems@@ | Theorem, lemma, corollary or proposition with its source label and context links |
| `research-questions` | @@research-questions@@ | Editorial question, scope note and exact passage supporting the summary |
| `explanations` | @@explanations@@ | Abstract, plain-language summary, four-page guide in LaTeX, reading guide and computational guide |
| `designs` | @@designs@@ | Fixed lottery with exact worst-case binomial errors and decimal views |
| `group-limits` | @@group-limits@@ | Exact pooled and separate detection boundaries for 1 to 200 equal groups |
| `fits` | @@fits@@ | One fitted forecaster for a workflow, seed and nested training size |
| `policies` | @@policies@@ | Adaptive decision rule with parameters, root mixture and node count |
| `policy-nodes` | @@policy-nodes@@ | One decision or question in an adaptive rule |
| `software` | @@software@@ | Python menu planner and verification scripts, plus the HTML laboratory |

The four-page guide is an expository companion to the main paper. Its source appears under `explanations` with ID `audit-short-guide`. It has no independent entries in the theorem index. The two papers are in `papers`.

Each configuration has one conventional split named `train`. This is a reference corpus. It has no held-out evaluation split. Many views overlap by construction. For example, theorem statements appear again in the passages, sections and full papers.

## Read the data

Set `repo` to this dataset's Hub identifier. For an unpacked copy with Python's `datasets` library, the second example also works by itself.

```python
from datasets import load_dataset

repo = "YOUR_ORGANIZATION/causal-audit"
statements = load_dataset(repo, "theorems", split="train")
result = next(r for r in statements
              if r["paper"] == "audit" and r["label"] == "thm:budgets")
context = load_dataset(repo, "passages", split="train")
print(next(p["text_tex"] for p in context if p["id"] == result["passage_id"]))
```

```python
from datasets import load_dataset

fits = load_dataset("json", data_files="fits.jsonl", split="train")
rows = [r for r in fits if r["n_per_profile"] == 512]
assert len(rows) == 2000
assert sum(r["wrong_before_flips"] for r in rows) == 0
assert sum(r["certified"] for r in rows) == 0
```

For example, reconstruct the eight-reply adaptive decision graph from the two policy tables. The fixed five-of-eight procedure in the article uses a different design.

```python
import json

with open("policies.jsonl", encoding="utf-8") as f:
    policy = next(p for p in map(json.loads, f) if p["id"] == "policy-21-8")
with open("policy-nodes.jsonl", encoding="utf-8") as f:
    nodes = {n["node"]: n for n in map(json.loads, f) if n["policy_id"] == policy["id"]}
assert len(nodes) == policy["node_count"]
for root in policy["roots"]:
    print(root["probability"], nodes[root["node"]]["threshold"])
```

Without external Python packages, read any configuration one line at a time with `json.loads`. For example, recover the exact binomial error for the five-of-eight rule.

```python
import json
from fractions import Fraction

with open("designs.jsonl", encoding="utf-8") as f:
    design = next(row for row in map(json.loads, f) if row["n"] == 8)
assert Fraction(design["false_move"]) < Fraction(1, 100)
assert Fraction(design["miss"]) < Fraction(1, 100)
```

## Fields and provenance

- **Documents.** `paper` is `audit` for the main paper or `recovery` for the earlier companion. `version` and `date` describe the release. The document's own date is `source_date`. The `drafted_by`, `human_curators` and `curator_role` fields identify the drafting and curation roles. Paths are relative to the GitHub paper directory and, for the manuscripts, to `documents/` here. Use `text_tex` for faithful formulas. PDF extraction may disturb symbols, reading order and tables. Full sources include the macros needed by excerpts.
- **Location.** Lines and physical PDF pages start at one. Both ends are inclusive. The companion's last page for a passage is a conservative navigation bound that can include the following heading. `source_line` in the theorem index points to the line containing the opening environment. `source_line_end` includes its closing line. `section_id` and `passage_id` connect the views. A theorem may depend on assumptions stated earlier.
- **Questions.** Only identifiers beginning with `MAIS-` denote external problem numbers. Other questions and all scope summaries are editorial. The companion contains additional statements beyond the twelve selected questions.
- **Designs.** The threshold is `threshold`, the total number of replies is `n` and the minimum number of reported ones for a move is `k`. `equal_weights_each` gives each of the first two branches' weights, while `forced_disagreement_weight` gives the third. `proven_minimal` marks designs attaining the four proved minimum budgets. `p` bounds a reported one under no benefit and `q` bounds a reported zero at or above the target.
- **Group limits.** Each row assumes a table margin of 0.1 and regret 0.01. In `worst_case` the multiplicities sum to `groups`. The two columns of gains have means zero and `separate_limit`. Within each group they can be represented by two workflows with identical reply laws under separate queries. Testing is possible strictly above the relevant boundary when reporting noise is below one half. Decimal displays are rounded.
- **Fits.** A is the routing-first workflow. B reverses the arrow. In `agreement_counts` the two settings are always in X,Y order. `id` passes the bit, `flip` reverses it, `0` forces a correct answer and `1` forces an incorrect answer. `risk_x` and `risk_y` are true residual risks. `certified` means that the supremum of expected regret on all rational menus is at most 0.01 in the simulator. `wrong_probability_after_eight` integrates over flips conditional on this fitted table. Exact fractions are stored as strings, including whole numbers.
- **Policies.** Draw a root according to `roots`. Filter `policy-nodes` to the chosen `policy_id`, then index by `node` and follow `after_one` or `after_zero` according to the reported bit at the given decimal threshold. A leaf has `decision` equal to X or Y, an empty threshold and both child indices set to −1. Nonleaves have an empty decision. Node identifiers are local to a policy. The four policies one reply short of the exact budgets are included for comparison. Repeated subtrees share node identifiers.
- **Generation.** Each workflow uses 1,000 seeds. Even seeds 0 through 1998 give A and odd seeds 1 through 1999 give B. Within a seed the training sizes 8, 32, 512, 8192, 32768 and 262144 per switch setting are nested. See the `train.py` software row. The counts suffice to reconstruct each fitted vote. No private job records, personal data or real system traces were used in the study.

## Limitations and appropriate use

Use the corpus for reading, retrieval, mathematical review and replication. For evaluation, keep different representations of the same source together. Keep all sizes for one seed together. The parity of the seed identifies the workflow. The scoring fields, identifiers, simulator risks and source code can leak answers into a supervised task. Simple splits of these rows will not show generalization to unseen mechanisms.

These are research drafts for human scrutiny. Integer certificates and simulations do not validate the underlying assumptions for a real system, establish safety of deployed AI, or provide formal verification of all proofs. The public contributions referenced in the papers are prior work. No additional license grant is made here. The human-curation credits appear above and in the document metadata.
