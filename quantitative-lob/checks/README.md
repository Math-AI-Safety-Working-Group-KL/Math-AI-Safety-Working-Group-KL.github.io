# What the checks cover

From the directory containing the paper, run `make check` with Python 3.11 or later. The tests use the standard library. Keep Python assertions enabled. The files can also be run individually, for example `python3 checks/corecheck.py`.

| File | Scope |
| --- | --- |
| corecheck.py | Reads the 88-character example directly from the LaTeX source. Checks expansion, word codes, quotation and small examples. |
| audit.py | Tests proposed cut correspondences in term substitutions, including cases where local evidence is ambiguous. |
| check.py | Checks parsing, path and scope calculations on finite trees. |
| atoms.py | Checks how repeated atomic formulas are identified when a grammar cuts through a formula. Imports check.py. |
| appcheck.py | Checks control indices, binary encodings and small configurations. |
| sanity.py | Checks examples involving transfers, role bounds and the digits of service names. |

Most checks model individual constructions independently of the typeset text. They cannot establish asymptotic costs, consistency, or correctness of the proposed arithmetic proofs. For a failure, please include the command, Python version and smallest failing input available.
