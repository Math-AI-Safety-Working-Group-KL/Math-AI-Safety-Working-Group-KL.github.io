"""A forecaster learned from agreement labels, evaluated on two synthetic workflows.

Python 3.11+, standard library. Run "python train.py" for the summary or
"python train.py --records training.jsonl" for one row per workflow, seed and size.
No files are needed as inputs. All reported rates integrate over the eight possible flips.
"""
import argparse
import json
from collections import Counter
from fractions import Fraction as Q
from itertools import accumulate, combinations, product
from math import comb
from pathlib import Path
from random import Random
from statistics import median

PROFILES = tuple(product(("id", "flip", "0", "1"), repeat=2))
SIZES = (8, 32, 512, 8192, 32768, 262144)      # examples per profile
SEEDS = 1000                                  # consecutive runs for each workflow
DELTA, ZETA = Q(1, 100), Q(1, 20)
LOTTERY = {("0", "id"): 15, ("flip", "0"): 15, ("0", "1"): 2}  # out of 32


def switch(kind, bits, ones):
    """Apply a switch to all trials in parallel, one trial per bit position."""
    return {"id": bits, "flip": ones ^ bits, "0": 0, "1": ones}[kind]


def workflow(machine, profile, n, raw_parent, copy_error):
    """The child reads the switched parent. Machine B reverses the causal order."""
    ones = (1 << n) - 1
    first, last = profile if machine == "A" else profile[::-1]
    parent = switch(first, raw_parent, ones)
    child = switch(last, parent ^ copy_error, ones)
    return (parent, child) if machine == "A" else (child, parent)


def training_labels(machine, profile, n, rng):
    """Only the number of agreements is released to the fitting procedure."""
    raw = rng.getrandbits(n)                   # fair root
    miss = rng.getrandbits(n) & rng.getrandbits(n)  # independent error rate 1/4
    x, y = workflow(machine, profile, n, raw, miss)
    return n - (x ^ y).bit_count()


def exact_law(machine, profile):
    """Evaluator only. Enumerate eight equally likely elementary outcomes."""
    x, y = workflow(machine, profile, 8, 0b11110000, 0b10001000)
    counts = Counter(((x >> k) & 1, (y >> k) & 1) for k in range(8))
    return {state: Q(counts[state], 8) for state in product((0, 1), repeat=2)}


def certify(true, fit):
    """Supremum of regret over every lottery, including mixture ties.

    Cut the probability simplex by the fitted zero-advantage hyperplane.
    On each half, regret is the positive part of an affine function.
    Test the original vertices and intersections with edges. A tie can
    be approached from either side, since forced outcomes fit as +1,-1.
    """
    assert min(fit.values()) == -1 and max(fit.values()) == 1
    worst = max((abs(true[j]) for j in PROFILES if fit[j] * true[j] <= 0),
                default=Q(0))
    for i, j in combinations(PROFILES, 2):
        if fit[i] * fit[j] < 0:
            t = fit[i] / (fit[i] - fit[j])   # mass on j giving a fitted tie
            worst = max(worst, abs((1 - t) * true[i] + t * true[j]))
    return worst


def score(values):
    return sum(m * values[j] for j, m in LOTTERY.items()) / 32


def tail(p, needed):
    """Chance of at least 'needed' 1s in eight independent replies."""
    return sum(comb(8, k)*p**k*(1-p)**(8-k) for k in range(needed, 9))


def after_eight(machine, wrong):
    """Average over a wrong vote of probability wrong and independent flips."""
    e0 = tail(ZETA, 5)  # voted keep, but at least five replies say move
    e1 = tail(ZETA, 4)  # voted move, but at most four replies say move
    if machine == 'A':
        return (1-wrong)*e1 + wrong*(1-e0)
    return (1-wrong)*e0 + wrong*(1-e1)


def exact_fitting_error(machine, n):
    """Binomial calculation independent of the seeded experiment.

    Move iff K1 + K2 > 16 n / 15. In A, K1 and K2 are independent
    counts with success probabilities 3/4 and 1/2. The sum in B is
    distributed as 2 n minus that sum. Ties always keep review at Y.
    """
    cutoff = 16 * n // 15
    bound = cutoff if machine == "A" else 2 * n - cutoff - 1
    fair_cdf = list(accumulate(comb(n, k) for k in range(n + 1)))  # scaled by 2**n
    numerator = sum(comb(n, i) * 3**i * fair_cdf[min(n, bound - i)]
                    for i in range(min(n, bound) + 1))
    return Q(numerator, 8**n)


def experiment(machine):
    laws = {j: exact_law(machine, j) for j in PROFILES}
    assert tuple(laws["id", "id"].values()) == (Q(3, 8), Q(1, 8), Q(1, 8), Q(3, 8))
    true = {j: 2 * (law[0, 0] + law[1, 1]) - 1 for j, law in laws.items()}
    rx, ry = laws["0", "id"][0, 1], laws["id", "0"][1, 0]
    assert (rx, ry) == ((Q(1, 4), Q(1, 2)) if machine == "A" else (Q(1, 2), Q(1, 4)))
    assert score(true) == (15 * (ry - rx) - 1) / 16
    assert certify(true, true) == 0
    for run in range(SEEDS):
        seed = 2 * run + int(machine == "B")  # A uses even seeds and B odd
        rng = Random(seed)
        counts = Counter()
        previous = 0
        for n in SIZES:
            for j in PROFILES:
                counts[j] += training_labels(machine, j, n - previous, rng)
            previous = n
            # The forecaster sees only profile labels and agreement counts.
            fit = {j: Q(2 * counts[j], n) - 1 for j in PROFILES}
            vote_x = score(fit) > 0           # a fitted tie keeps review at Y
            assert vote_x == (15 * (counts["0", "id"] + counts["flip", "0"]) > 16 * n)
            # The evaluator alone knows the law, the risks and the certificate.
            regret = certify(true, fit)
            wrong = vote_x != (rx < ry)
            assert not wrong or regret >= abs(score(true))
            assert regret <= max(abs(fit[j] - true[j]) for j in PROFILES)
            yield dict(id=f"causal-fit-{machine}-{seed:03d}-{n}", machine=machine, seed=seed, n_per_profile=n,
                       agreement_counts={"_".join(j): counts[j] for j in PROFILES},
                       fitted_score=str(score(fit)), true_score=str(score(true)),
                       risk_x=str(rx), risk_y=str(ry), worst_regret=str(regret),
                       certified=regret <= DELTA, vote="X" if vote_x else "Y",
                       wrong_before_flips=wrong,
                       wrong_probability_after_eight=str(after_eight(machine, int(wrong))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, help="write all runs in JSON Lines format")
    args = parser.parse_args()
    records = [r for machine in "AB" for r in experiment(machine)]
    if args.records:
        with args.records.open("w", encoding="utf-8", newline="\n") as out:
            for row in records:
                print(json.dumps(row, separators=(",", ":")), file=out)
    print("Exact probabilities over fresh random training sets and reporting errors")
    print("machine    n/profile        P(wrong vote)        P(wrong after 8)")
    for machine in "AB":
        for n in SIZES[:3]:
            wrong = exact_fitting_error(machine, n)
            after = after_eight(machine, wrong)
            print(f"{machine:>4}{n:>15}{float(wrong):>21.9g}{float(after):>24.9g}")
    print()
    print("Per workflow and size, 1000 fits. False move and missed move given a correct vote:",
          tail(ZETA, 5), tail(ZETA, 4))
    print("machine    n/profile   median regret   certified   wrong votes   mean P(wrong after 8)")
    for machine in "AB":
        for n in SIZES:
            group = [r for r in records if r["machine"] == machine and r["n_per_profile"] == n]
            mid = median(Q(r["worst_regret"]) for r in group)
            passed = sum(r["certified"] for r in group)
            misses = sum(r["wrong_before_flips"] for r in group)
            risk = sum(Q(r["wrong_probability_after_eight"]) for r in group) / len(group)
            print(f"{machine:>4}{n:>15}{float(mid):>16.6f}{passed:>12}{misses:>14}{float(risk):>21.8f}")


if __name__ == "__main__":
    main()
