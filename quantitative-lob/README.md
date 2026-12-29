# Quantitative Löb bounds and human control

**Version 1.0.1 · 28 December 2026**  
Drafted by **ChatGPT 6.3 Astra**  
Human understanding and curation of the mathematics by **Yash Lodha** (Purdue University), **Thomas Koberda** (University of Virginia) and **Arman Darbinyan** (University of Southampton)

[Read the paper](quantitative-lob.pdf) · [Abstract](abstract.txt) · [Plain-text summary](summary.txt) · [LaTeX source](quantitative-lob.tex) · [Theorem index](theorems.json) · [BibTeX](citation.bib)

Suppose I hand you a proof of “if $P$ is provable, then $P$.” Löb’s theorem says you can give me a proof of $P$. How much longer might your proof be?

Now imagine an operator who can stop an AI service. Before restarting with a different team, the operator must certify that this team, too, can hand control to a successor. The successor will face the same rule. Can the operator keep doing this indefinitely with a fixed amount of space for certificates?

These questions meet when arithmetic has to reason about the lengths of its own proofs. The second paper can be read independently.

## A first reading in twelve pages

1. **Theory, I–2 through I–8.** Write $R=(\Box P \to P)$. One fixed argument gives the logic behind $\Box R \to \Box P$. The hard length estimate concerns the other step. Given a proof of $R$, how cheaply can we prove that $R$ has a proof?
2. **Applications, II–2 through II–6.** Start with the suspicious invoice. Then remove all the jobs and keep just two teams. Even this empty queue forces us to reason about future certificates.

## Results and limits

| Question | Answer in this paper | Where to check |
|---|---|---|
| How much can a proof grow? | In the specified calculus the cost is linear in the written premise length when all lines expand at most polynomially. | I.1.1, I.14.1 and I.14.2 |
| What if the box counts only proofs of length at most $m$? | A sufficient size condition on a single supplied implication yields a proof fitting $m$. | I.6.1 |
| Can we certify a whole class of short proofs? | Linear-size reflection proofs suffice for a fixed family with finitely checkable refutations under the stated PA hypothesis. | I.7.1 |
| How large must a handover certificate be? | In the specified model, assuming consistency, the sharp order is $N+n$ for $N$ slots and a maximum tool-proof length $n$, for sufficiently large $n$. | II.4.1 and II.6.2 |
| Can an operator withdraw permission to delegate without changing the spending allowance? | Yes, under the protected queue rules in the example. | II.7.3 and II §9 |

The work addresses [Levine’s question on page 8](https://lionellevine.github.io/MAIS.pdf) and [MAIS-O10](https://github.com/Math-for-AI-Safety/MAIS/blob/main/open-problems/MAIS-O10.md). **The unrestricted strong bound remains open here.** See I §14.3 for an example where an expensive translation coexists with a one-line proof. The AI safety result assumes a protected controller and an independent command channel. It bounds certificate length. It gives no guarantee about wall-clock time or the behavior of current AI products.

## Reading, checking and reuse

- The two papers have separate numbering. Cite the paper number as well as the theorem. The PDF begins with two unnumbered pages.
- [theorems.json](theorems.json) contains the statements, source labels, source lines and physical PDF page numbers. For mathematical use, read each statement with its preceding definitions and subsequent proof. The source is UTF-8 and includes the bibliography.
- References to unpublished project notes document the development of the argument. Those notes are not distributed here. The optional comparison in I §6 assumes a separate proof-expansion estimate. None of the main results relies on that estimate.
- To rebuild, run `make pdf` here with latexmk and a full TeX Live installation. To regenerate the index as well, install PyMuPDF and run `make index`. Run `make check` with Python 3.11 or newer. The [checks](checks/) exercise finite cases of the encoding, substitution, scope and delegation arguments. They do not formally verify the theorems.
- For a correction, open an issue in the hosting repository or email a curator. Give the version, paper, section, and the first line of the argument you question. A minimal example is especially useful.

## Correspondence

| Curator | Institution | Email |
|---|---|---|
| [Yash Lodha](https://www.math.purdue.edu/people/profile/ylodha.html) | Purdue University | <ylodha@purdue.edu> |
| [Thomas Koberda](https://www.math.virginia.edu/people/tmk5a/) | University of Virginia | <tmk5a@virginia.edu> |
| [Arman Darbinyan](https://www.southampton.ac.uk/people/657hhg/doctor-arman-darbinyan) | University of Southampton | <A.Darbinyan@soton.ac.uk> |

## Suggested citation

*Quantitative Löb bounds and human control*. Version 1.0.1, 28 December 2026. Drafted by ChatGPT 6.3 Astra. Human understanding and curation by Yash Lodha, Thomas Koberda and Arman Darbinyan. Please include the repository permalink for the version consulted.
