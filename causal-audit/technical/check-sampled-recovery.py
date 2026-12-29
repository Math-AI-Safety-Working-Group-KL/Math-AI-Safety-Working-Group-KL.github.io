"""Exact tests for the unobserved, two-bit experiment in sampled-causal-recovery.tex.

Run with Python 3.10+ and no external packages
    python check-sampled-recovery.py
    python check-sampled-recovery.py --grid

Use small_regret(gap, lam, delta) for the Section 7 classification.

The public function witness(model1, model2, gap, delta) returns None iff the
models admit a common regret-delta policy for ALL mixtures of the 16 profiles.
Otherwise it returns a rational two-profile experiment proving incompatibility.
Use integers, Fraction objects, or decimal strings for exact input.
An XY model has parameters (P(X=1), P(Y=1|X=0), P(Y=1|X=1)).
A YX model reverses the roles. Equal conditional rows encode a missing edge.
The gap is always indexed in order g[x][y].
"""

from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from typing import NamedTuple

MAPS = {"0": (0, 0), "1": (1, 1), "id": (0, 1), "flip": (1, 0)}
PROFILES = tuple(product(MAPS, repeat=2))


class Model(NamedTuple):
    order: str
    root: Q
    child0: Q
    child1: Q


class Witness(NamedTuple):
    first: tuple[str, str]
    second: tuple[str, str]
    weight_on_second: Q
    gap1: Q
    gap2: Q
    least_common_regret: Q


def advantage(model, profile, gap):
    """Intervene on the parent BEFORE drawing the child."""
    if model.order not in ("XY", "YX"):
        raise ValueError("Use XY or YX for the causal order.")
    if any(not 0 <= Q(x) <= 1 for x in model[1:]):
        raise ValueError("Invalid probability.")
    reverse = model.order == "YX"
    i, j = profile[::-1] if reverse else profile
    r = Q(model.root)
    result = Q(0)
    for raw_parent, mass in enumerate((1-r, r)):
        parent = MAPS[i][raw_parent]
        prob = Q(model[2+parent])
        for raw_child, cond in enumerate((1-prob, prob)):
            child = MAPS[j][raw_child]
            x, y = (child, parent) if reverse else (parent, child)
            result += mass * cond * Q(gap[x][y])
    return result


def segment_violation(x0, y0, x1, y1, delta):
    """For conflicting magnitudes x,y maximize xy-delta(x+y) on a segment.

    Intersect the parameter interval [0,1] with the two linear inequalities
    x>=0, y>=0. On this interval the test is a quadratic. Equality at a tie
    is allowed, so only strict positivity is evidence against compatibility.
    """
    lo, hi = Q(0), Q(1)
    dx, dy = x1-x0, y1-y0
    for origin, slope in ((x0, dx), (y0, dy)):
        if slope > 0:
            lo = max(lo, -origin/slope)
        elif slope < 0:
            hi = min(hi, -origin/slope)
        elif origin < 0:
            return None
    if hi < lo:
        return None
    candidates = [lo, hi]
    quadratic = dx * dy
    linear = x0*dy + y0*dx - delta*(dx+dy)
    if quadratic < 0:
        vertex = -linear / (2*quadratic)
        if lo < vertex < hi:
            candidates.append(vertex)
    for t in candidates:
        x, y = x0+dx*t, y0+dy*t
        if x*y > delta*(x+y):
            return t
    return None


def witness(model1, model2, gap, delta):
    """Check the whole mixture simplex, including the equality case."""
    delta = Q(delta)
    if delta < 0:
        raise ValueError("Regret must be nonnegative.")
    points = {p: (advantage(model1, p, gap), advantage(model2, p, gap))
              for p in PROFILES}
    # In either conflicting quadrant the harmonic cost is increasing in
    # both magnitudes. A positive maximum occurs on the polygon boundary.
    # Every boundary segment occurs among the 136 pairs tested here.
    for p, q in combinations_with_replacement(PROFILES, 2):
        a0, b0 = points[p]
        a1, b1 = points[q]
        for sign in (1, -1):
            t = segment_violation(sign*a0, -sign*b0, sign*a1, -sign*b1, delta)
            if t is not None:
                a, b = (1-t)*a0+t*a1, (1-t)*b0+t*b1
                value = abs(a*b)/(abs(a)+abs(b))
                assert a*b < 0 and value > delta
                return Witness(p, q, t, a, b, value)
    return None


class Prediction(NamedTuple):
    peak: str
    slices: tuple[str, ...]
    height: Q
    slope: Q
    radius_formula_at_delta: Q
    expected_excess_cost: str


def small_regret(gap, lam, delta):
    """Section 7 classification for the unobserved two-arrow family.

    Selects the branch that wins for all sufficiently small positive regret.
    The returned radius evaluates that asymptotic branch at delta. This does
    not certify that a supplied delta is below all changes of branch or below
    the threshold for identifying the graph. Use witness for exact pair tests.
    """
    lam, delta = Q(lam), Q(delta)
    if not (0 < lam < Q(1, 4) and delta > 0):
        raise ValueError("The classification assumes 0 < lambda < 1/4 and delta > 0.")
    rows = [tuple(map(Q, row)) for row in gap]
    if len(rows) != 2 or any(len(row) != 2 for row in rows):
        raise ValueError("Expected a two by two advantage matrix.")
    low = -min(map(min, rows))
    high = max(map(max, rows))
    if not (0 < low <= 1 and 0 < high <= 1):
        raise ValueError("The gap must have both signs and be bounded by one.")
    ends = Q(1, 2)-lam
    choices = []
    names = ("row0", "row1", "col0", "col1")
    for name, (x, y) in zip(names, rows+list(zip(*rows))):
        s, d = (x+y)/2, abs(x-y)
        if not d:
            raise ValueError("A constant slice can destroy identification.")
        # The lexicographic key compares the rational functions near zero.
        if s != 0:
            k = 1/(low if s > 0 else high)
            choices.append((((1+abs(s)*k)/d, 1, -k), name, s))
        if d*ends > abs(s):
            # At the right endpoint, take the smaller branch. In an exact
            # tie the larger slope is active just inside the endpoint.
            value, neg_k = min(((s+d*ends)/low, -1/low),
                               ((d*ends-s)/high, -1/high))
            choices.append((((1+value)/d, 0, neg_k), name, s))
    key = max(item[0] for item in choices)
    A, center, neg_k = key
    k = -neg_k
    winners = {name: s for item, name, s in choices if item == key}
    radius = 2*A*delta/(1+k*k*delta*delta if center else (1+k*delta)**2)
    quadratic = any(i in winners and j in winners
                    and (not center or winners[i]*winners[j] > 0)
                    for i, j in (names[:2], names[2:]))
    return Prediction("center" if center else "endpoint", tuple(winners),
                      A, k, radius, "quadratic" if quadratic else "logarithmic")


def run_checks():
    # Follow Section 1 using exact probabilities, without sampling.
    p = Q(73, 100)
    lo, hi = Q(0), Q(1)
    for step in range(1, 6):
        t = (lo+hi)/2
        q = 1/(2*max(t,1-t))
        recorded = p*q if t >= Q(1,2) else p*q+1-q
        assert 2*recorded-1 == (p-t)/max(t,1-t)
        heads = recorded >= Q(1,2)
        if heads:
            lo = t
        else:
            hi = t
        print(step, "threshold", t, "use coin", q, "recorded heads", recorded,
              "guess", "heads" if heads else "tails", "interval", str(lo), str(hi))
        assert lo <= p <= hi and hi-lo == Q(1,2**step)
    assert (lo,hi)==(Q(23,32),Q(3,4))
    assert Q(3,10)*(1-2*p*Q(2,3)) == Q(8,1000)
    # Section 2, the cells for the lottery over (id,id) and (0,1).
    cells = [Q(3,4)*Q(i,8) for i in (3,1,1,3)]
    cells[1] += Q(1,4)
    d0, d1 = cells[0]-cells[1], cells[3]-cells[2]
    v0, v1 = Q(1,10),Q(98,100)
    assert -d0*v0+d1*(1-v1) == Q(1,100)
    assert sum(cells[:2])*v0+sum(cells[2:])*v1 == Q(43,100)
    parity = ((1, -1), (-1, 1))
    flat = ((1, -1), (1, 1))
    lam = Q(1, 10)
    upper, delta = 1-lam, Q(1, 100)
    half = Q(1, 2)
    # Section 1. The joint law agrees, but the hidden lottery separates
    # the two machines. With a parity reward the probability of agreement
    # is (1 + expected advantage) / 2.
    for order, expected in (("XY", Q(9, 16)), ("YX", Q(3, 8))):
        machine = Model(order, half, Q(1, 4), Q(3, 4))
        assert advantage(machine, ("id", "id"), parity) == half
        score = (Q(3, 4) * advantage(machine, ("0", "id"), parity)
                 + Q(1, 4) * advantage(machine, ("0", "1"), parity))
        assert (1 + score)/2 == expected
        print(f"Two-machine example, {order} probability of agreement: {expected}")

    left = Model("XY", half, half, Q(7, 10))
    right = Model("XY", half, half, Q(9, 10))
    assert witness(left, right, flat, 0) is None
    assert witness(left, right, parity, 0) is not None
    print("Flat row: common optimal behavior for all mixtures.")
    r = 2*upper*delta/(1+delta)**2
    print("Exact parity radius at lambda=1/10 and delta=1/100:", r, float(r))

    def pair(h):
        dh = delta/(1+2*h)
        rh = 2*upper*dh/(1+dh)**2
        return tuple(Model("XY", half, 1-p+h, p) for p in (upper-2*rh, upper))

    for h in (0, delta/100, delta/4, delta/2):
        ends = pair(h)
        for m in ends:
            assert all(lam <= x <= upper for x in m[1:])
            assert abs(m.child1-m.child0) >= lam
        assert witness(*ends, parity, delta) is None
    print("Both endpoints share a legal policy for each of four offsets.")
    ends = pair(0)
    tighter = delta-Q(1, 10**12)
    result = witness(*ends, parity, tighter)
    assert result is not None and tighter < result.least_common_regret <= delta
    print("A witness when regret is decreased by 10^(-12):", result)
    # The exact threshold is certified directly by the geometric-mean test.
    t = upper*(1-delta)/(1+delta)
    x, y = (t-ends[0].child1)/t, (upper-t)/t
    assert x > 0 and y > 0 and x*y/(x+y) == delta
    print("An attaining mixture has exact common regret", x*y/(x+y))

    # Invert d_s=(sqrt(1+s)-1)/(sqrt(1+s)+1) to keep the input rational.
    threshold = Q(1, 32)
    strength = 4*threshold/(1-threshold)**2
    assert lam < strength < 1-2*lam
    copy = Model("XY", half, (1-strength)/2, (1+strength)/2)
    independent = Model("XY", half, half, half)
    assert witness(copy, independent, parity, threshold) is None
    assert witness(copy, independent, parity, threshold-Q(1, 10**12)) is not None
    opposite = Model("YX", half, copy.child0, copy.child1)
    assert witness(copy, opposite, parity, 0) is not None
    print("Edge vs. absent edge: compatibility threshold checked at", threshold)

    # The unique hardest slice in Section 7 is centered at p=1/2.
    # Its D(t) is 35/2-|t-1/2|. Solving the stationary point and H=delta
    # gives w=35 delta/(1+delta^2), t=1/2 +/- delta*w.
    # Use smaller regret here so the second row satisfies the edge margin.
    gap = (("0.7", "0.8"), (-1, "0.2"))
    d = Q(1, 1000)
    radius = 35*d/(1+d*d)
    center_pair = tuple(Model("XY", half, half+sign*radius, upper)
                        for sign in (-1, 1))
    assert witness(*center_pair, gap, d) is None
    assert witness(*center_pair, gap, d-Q(1, 10**12)) is not None
    print("Asymmetric utility: central extremal pair checked at", d)
    # The other quadratic case has two simultaneously varying entries.
    checkerboard = ((1, "-0.2"), ("-0.2", 1))
    M = Q(1, 5)
    classification = small_regret(checkerboard, lam, d)
    assert (classification.peak, classification.expected_excess_cost) == ("center", "quadratic")
    assert classification.radius_formula_at_delta == d*M/(M*M+d*d)
    for offset in (0, d/4, d/2):
        half_width = classification.radius_formula_at_delta*(1-2*offset)
        models = [Model("XY", half+sign*half_width, half+offset+sign*half_width,
                        Q(1, 3)) for sign in (-1, 1)]
        assert witness(*models, checkerboard, d) is None
        if not offset:
            assert witness(*models, checkerboard, d-d**3) is not None
    assert small_regret(parity, lam, delta).radius_formula_at_delta == r
    assert small_regret(gap, lam, d).expected_excess_cost == "logarithmic"
    assert small_regret(gap, lam, d).radius_formula_at_delta == radius
    print("Small-regret classification, lambda=1/10, delta=1/1000:")
    for matrix in (parity, checkerboard, gap):
        print(" ", matrix, small_regret(matrix, lam, d))
    print("All checks passed.")


def check_grid():
    """Exhaust all nonflat, sign-changing matrices on a four-value grid."""
    from collections import Counter
    values = (-Q(1), -Q(1, 5), Q(1, 5), Q(1))
    lam, delta = Q(1, 10), Q(1, 10000)
    upper, half = 1-lam, Q(1, 2)
    tally = Counter()
    count = 0
    for entries in product(values, repeat=4):
        gap = (entries[:2], entries[2:])
        if not min(entries) < 0 < max(entries):
            continue
        if any(x == y for x, y in list(gap)+list(zip(*gap))):
            continue
        answer = small_regret(gap, lam, delta)
        tally[(answer.peak, answer.expected_excess_cost)] += 1
        r = answer.radius_formula_at_delta
        center = half if answer.peak == "center" else upper-r
        for name in answer.slices:
            order = "XY" if name.startswith("row") else "YX"
            idx = int(name[-1])
            pair = []
            for p in (center-r, center+r):
                child = [lam, lam]
                child[idx] = p
                assert abs(child[1]-child[0]) >= lam
                pair.append(Model(order, half, *child))
            assert witness(*pair, gap, delta) is None, (gap, name, answer)
            assert witness(*pair, gap, delta-delta**3) is not None, (gap, name, answer)
            count += 1
    print("Rational grid:", sum(tally.values()), "matrices,", count, "extremal pairs")
    print("Case counts:", dict(tally))


if __name__ == "__main__":
    import sys
    run_checks()
    if "--grid" in sys.argv:
        check_grid()
