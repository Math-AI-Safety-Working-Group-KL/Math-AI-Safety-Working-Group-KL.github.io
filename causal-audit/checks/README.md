# What the computations establish

Run `make check` in the parent directory using Python 3.11 or later, without the optimization flag `-O`. Only the Python standard library is used. Assertions implement many of the checks. Run the scripts with assertions enabled.

## Start with the fixed audit

`audit.py` enumerates both causal orders independently of the training implementation. At 250 points of a small parameter grid it checks the two comparison lotteries. It evaluates the binomial sums for the decisions, the graph-recovery example and the drift calculation. `python checks/audit.py --designs examples/designs.jsonl` regenerates the five design rows from the parent directory.

For a target improvement $h$ use threshold $t$. The weights on correcting X, reversing X while correcting Y, and forcing disagreement are $1/(2+2t)$, $1/(2+2t)$ and $t/(1+t)$. An answer is one for a reported agreement forecast. Move on at least $k$ ones out of $n$. The lower hypothesis is $d\le0$ and the upper is $d\ge h$. The formulas in the article bound the probability of a one on the lower side by $p$ and a zero on the upper side by $q$.

`eight.py` proves the eight-reply upper bound with rational sums. For the seven-reply lower bound, it improves every admissible experiment by using the two better ends of a small threshold interval simultaneously. The resulting menu has 75 tests. Interpolating by chords of the concave Bayes risk on a 43-point prior grid gives a lower bound of 0.01019198 at equal priors. `chords.py` independently handles the continuum of questions with the arithmetic–geometric mean inequality. It gives 0.01038075. Both bounds are valid, and neither claims to be the exact error.

## All four minimal budgets

`brackets.py` computes certified enclosing intervals for the eight risks in Theorem 13.2. Its lower and upper calculations are separate. It uses integer operations throughout the proof. The normalized prior is represented by two nonnegative masses. An unnormalized Bayes risk is concave, homogeneous of degree one and nondecreasing in both masses, as it is the infimum of linear forms with nonnegative coefficients.

1. **Lower bounds.** Keep a fixed ordinate $Y=G^2$ and abscissas $x=s_j^2$. For each adjacent pair of kept samples, interpolate by a chord in the first coordinate. Each endpoint bounds the true risk from below. A chord gives a lower bound between its endpoints even when intervening samples were skipped. After the largest kept value, use a constant lower bound. Round slope and intercept downward. The program checks their monotone order.
2. **Posterior intervals.** The entry `lines[0]` starts at zero, and `lines[i+1]` starts at `xs[i]`. After a one, the normalized abscissa becomes $xp/(1-q)$ and lies strictly between $\ell x$ and $x$. After a zero it becomes $x(1-p)/q$ and lies strictly between $x$ and $x/\ell$. The two binary searches retain every intersecting interval. The constants $\ell$ are checked by squaring the positive part of the required inequality. The analytic lower bound then minimizes over pairs of possible intervals, allowing even some pairs that cannot occur together. This relaxation can only lower the answer.
3. **Upper bounds.** Each stored pair is an upper bound on the two errors of an actual tree. The candidate search is heuristic. Once a candidate has been chosen, the code evaluates its rational threshold and rounds the error bounds upward. A random choice between two trees may improve the larger bound. No optimality assumption is made about the search.
4. **Independent replay.** `replay.py` reads just the exported policy. It checks the depth, mixture weights and every reachable threshold. Using exact fractions, it maximizes over each response interval and rounds upward at a different scale. This check requires no search grid.

The supplied policies are directed acyclic graphs with shared subtrees. A node with `decision` is terminal. An internal node specifies a decimal threshold and the next node for either bit. Sample the initial node according to `roots`. The first integer in a filename is $100h$ and the second is the maximum number of replies. The policies just below the required budgets are included to bound the minimax risk there. They do not meet the one-percent goal.

```sh
python3 checks/brackets.py --policy 21 8 | python3 checks/replay.py
python3 checks/replay.py < examples/policies/5-203.json
make policies
```

The adaptive eight-reply policy has both errors at most 0.008443. For an audit needed only at the one-percent level, the fixed five-of-eight vote is simpler. `two.py` checks the separate two-question result on the advantage of changing the second threshold.

## Compare pooled and separate forecasts

`pooling.py` checks the exact rational ingredients of Theorem 9.4. The two possible pairs of group gains are $(b,-b)$ and $(0.8,-0.66)$ with $b=0.72858$. For each group, the probability ratios in the proof imply that every possible question can be simulated from a guess of the world that is correct with probability 0.5055. The program verifies both ratio inequalities with rational arithmetic. It computes a lower bound on the best average error with 44,401 independent guesses by rounding the first 251 terms of the majority tail downward. The sum is already larger than 0.01. It also evaluates the exact 37-reply majority error for the pooled design. See the two rows for $H=7$ in the output of `brackets.py` for the proof that no pooled audit using only 36 replies works.

`shares.py` checks equal-group thresholds against direct vertex enumeration for 360 small cases. It also checks the 200 rows of `examples/group-limits.jsonl`. To regenerate them run `python3 checks/shares.py --write`. The separate-query data allow a different pair of causal mechanisms in each group. Merely renaming copies of the same mechanism would not justify the impossibility result.

## Test the menu planner

`planner.py` checks the four exact budgets and the analytic boundary, including a gain $10^{-16}$ above it. It also checks 3,150 combinations of target, regret and transfer margin. For general feasible inputs the planner tries the midpoint first, then approximates the optimal geometric-mean threshold by a rational number until the reply intervals separate. For gap $g$, choose $j$ with $2^{-j}$ at most the requested error and use at least $2j/g^2$ replies. Hoeffding bounds each error by $e^{-j}$, which is below $2^{-j}$. A large sufficient number near the boundary can be impractical.

## Reproduce the training experiment

Run `make train` to regenerate the records and summary. The release was tested using CPython 3.12. Each run uses a fresh instance of `random.Random`. Seeds 0, 2, …, 1998 correspond to workflow A, and 1, 3, …, 1999 to B. The six sample sizes per profile are nested within each seed. Keep all rows with the same seed together if constructing a split.

A large integer holds one bit per job. A fair bit is drawn independently at the root. Two independent fair bits give a copying error when both equal one. Each of the sixteen profiles is sampled separately. A forecaster sees only counts of agreements. Its fitted score is the weighted mean of the empirical advantages. Ties favor disagreement. The evaluator computes the true maximum regret over all rational menus by the vertex and edge argument in Lemma 10.1, using the known simulator. The error after eight replies integrates over reporting noise analytically.

`records.py` checks counts, nested sizes, identifiers, votes, correct assignments, risk arithmetic, medians, certificate totals and the small-sample binomial formulas against the supplied tables. The full regeneration in `train.py` also recomputes each certificate. `technical/check-sampled-recovery.py --grid` checks examples in the separate graph-recovery manuscript.

The simulation assesses a particular training rule on two known synthetic laws. These calculations cannot establish a regret guarantee for a service whose interventional behavior has not been validated.
