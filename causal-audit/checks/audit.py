"""Reproduce the arithmetic in 'Which report should a human check?'

All assertions about comparison thresholds and binomial tails use fractions.
The workflow implementation below enumerates the two draws independently
of the bit-vector training simulation. Run with Python 3.11+ (no packages).
"""
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import argparse
import json

DELTA, ZETA = F(1, 100), F(1, 20)
RHO = 1 - 2*ZETA
SETTINGS = {"id": (0, 1), "flip": (1, 0), "0": (0, 0), "1": (1, 1)}
PROFILES = tuple(product(SETTINGS, repeat=2))
OUTCOMES = tuple(product((0, 1), repeat=2))
A = (False, F(1, 2), F(1, 4), F(3, 4))
B = (True, F(1, 2), F(1, 4), F(3, 4))


def law(machine, profile):
    """Profile order always X, Y. Reverse the generation order in workflow B."""
    reverse, root, p0, p1 = machine
    first, second = profile[::-1] if reverse else profile
    probs = dict.fromkeys(OUTCOMES, F(0))
    for r, c in OUTCOMES:
        parent = SETTINGS[first][r]
        cp = (p0, p1)[parent]
        child = SETTINGS[second][c]
        key = (child, parent) if reverse else (parent, child)
        probs[key] += (root if r else 1-root)*(cp if c else 1-cp)
    assert sum(probs.values()) == 1
    return probs


def profile_check():
    from train import exact_law, certify
    for name, machine in zip("AB", (A, B)):
        for profile in PROFILES:
            assert law(machine, profile) == exact_law(name, profile)
        assert tuple(law(machine, ("id", "id")).values()) == tuple(F(i, 8) for i in (3,1,1,3))
    # Include edgeless choices by allowing p0 = p1.
    values = [F(i, 4) for i in range(5)]
    for reverse in (False, True):
        for root, p0, p1 in product(values, repeat=3):
            machine = reverse, root, p0, p1
            laws = {j: law(machine, j) for j in PROFILES}
            g = {j: 2*(u[0, 0] + u[1, 1])-1 for j, u in laws.items()}
            rx = laws["0","id"][0,1]
            ry = laws["id","0"][1,0]
            assert (rx, ry) == ((root, p0) if reverse else (p0, root))
            d = ry-rx
            assert (g["0","id"] + g["flip","0"])/2 == d
            assert (g["0","flip"] + g["id","0"])/2 == -d
            assert g["0","0"] == 1 and g["0","1"] == -1
            assert g["0","id"] == 1-2*rx
            assert certify(g, g) == 0
            if not reverse and p1 == root == 1-p0:
                assert d == 2*root-1
                assert set(g.values()) <= {-1, 1, d, -d}
    print("Profile laws agree. Both causal orders and comparison identities checked.")


def tail(n, p, k):
    """Exact binomial probability of at least k successes."""
    a, d = p.numerator, p.denominator
    return F(sum(comb(n, j)*a**j*(d-a)**(n-j) for j in range(k, n+1)), d**n)


def boundary(h, delta=DELTA):
    return delta < 1 and h*(1-delta)**2 > 4*delta


def envelope(x, delta=DELTA):
    a = (1+delta)/(1-delta)
    if x <= 1-a:
        return 1-(1-x)/a**2
    if x <= 1/a-1:
        return delta*x/(x+delta)
    return (1+x)*a**2-1


def portfolio_check():
    # Here the variable B in the paper means 1-2*lambda.
    bound = F(4, 5)
    a = (1+DELTA)/(1-DELTA)
    u = (1+bound)/a**2-1
    assert u >= a-1
    assert envelope(u) == bound
    assert envelope(-u) == 1-(1+bound)/a**4
    H = (bound + envelope(-u))/2
    assert a*a-1 < F(5,100) < H
    print("One pooled question boundary %.10f. Separate types boundary %.10f." % (a*a-1, H))
    # Check J(x,F(x)) = delta at its analytic maximizing threshold.
    for i in range(-800,730):
        x = F(i,1000)
        y = envelope(x)
        t = 1-(1-x)/a if x <= 1-a else max(0, a*(1+x)-1)
        assert x < t < y
        assert (t-x)*(y-t) == DELTA*(y-x)*(1+abs(t))
    # A five-point target ceases to be detectable at half a point of drift per risk.
    assert F(104, 101) < a*a


def audit_designs():
    assert not boundary(F(4,100)) and boundary(F(5,100))
    for H, t, n, k, max_a, max_b in [
        (5, F(1,40), 203, 102, 10000,10000),
        (7, F(7,200), 37, 19, 9790,9790),
        (10,F(1,20), 17, 9, 9117,9117),
        (21,F(1,15), 8, 5, 9096,8872),
        (21,F(1,10), 9, 5, 5464,4139)]:
        h = F(H,100)
        p = ZETA + RHO*DELTA*(1+t)/t
        q = ZETA + RHO*DELTA*(1+t)/(h-t)
        assert p+q < 1
        alpha, beta = tail(n,p,k), tail(n,q,n-k+1)
        assert alpha < F(max_a,10**6) and beta < F(max_b,10**6)
        print(f"h={h}  t={t}  {k} of {n}: false move {float(alpha):.10f}, miss {float(beta):.10f}")
        yield dict(id=f"review-{H}-{n}", delta=str(DELTA), zeta=str(ZETA), gain=str(h),
                   threshold=str(t), n=n, k=k, proven_minimal=(n in (8,17,37,203)),
                   equal_weights_each=str(1/(2+2*t)), forced_disagreement_weight=str(t/(1+t)),
                   p=str(p), q=str(q), false_move=str(alpha), miss=str(beta),
                   false_move_decimal=float(alpha), miss_decimal=float(beta))


def further_checks():
    assert tail(5,F(68,1000),3) < F(2833,10**6)
    assert tail(19,F(35,100),10) < F(1,10)
    assert tail(13,F(131,1000),7) < F(6,10000)
    assert tail(8,F(14,100),4) > F(16788,10**6)
    xi = F(45,1000)
    assert xi+(F(8,10)-xi)/256 < F(48,1000)
    e = ZETA + RHO*DELTA*F(18,10)/xi
    assert e == F(41,100)
    assert 32*tail(355,e,178) < F(9952,10**6)
    # A direct trial with m=836 jobs suffices by Hoeffding. Bound exp(x)
    # from below by a finite sum of positive terms in its Taylor series.
    x = F(836,8)*F(21,100)**2
    term = total = F(1)
    for i in range(1,26):
        term *= x/i
        total += term
    assert total > 100
    print("Additional tails, direct-observation comparison and graph budget checked.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--designs", type=Path, help="write JSON Lines for the five fixed menus")
    args = parser.parse_args()
    profile_check()
    portfolio_check()
    rows = list(audit_designs())
    further_checks()
    if args.designs:
        args.designs.write_text("".join(json.dumps(r, separators=(',', ':')) + "\n" for r in rows), encoding="utf-8")

