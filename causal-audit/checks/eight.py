"""An exact certificate that eight replies are necessary and sufficient.

Auditor's target: decide d <= 0 versus d >= 21/100. Each of the two
errors must be at most 1/100. Regret is at most 1/100. The independent
flip probability is 1/20. Python 3.10+, standard library only.
"""
from bisect import bisect_left
from fractions import Fraction as Q
from math import comb

H = Q(21, 100)
DELTA = Q(1, 100)
ZETA = Q(1, 20)
K = (1 - 2 * ZETA) * DELTA


def p(t):
    """Chance of one at the lower boundary under the least favorable law."""
    return ZETA + K * (1 + t) / t


def q(t):
    """Chance of zero at the upper boundary under the least favorable law."""
    return ZETA + K * (1 + t) / (H - t)


def tail(a, m):
    """Chance of at least m ones in eight independent trials of bias a."""
    return sum(comb(8, j) * a**j * (1-a)**(8-j) for j in range(m, 9))


def eight_suffice():
    t = Q(1, 15)
    assert (p(t), q(t)) == (Q(97,500), Q(503,4300))
    assert 1 / (2 * (1 + t)) == Q(15, 32)
    assert t / (1 + t) == Q(2, 32)
    false_move, missed_move = tail(p(t), 5), tail(q(t), 4)
    # Counts 5..8 move the reviewer. Counts 0..4 keep the baseline.
    assert false_move < Q(910, 100000)
    assert missed_move < Q(888, 100000)
    print("False move at most", false_move)
    print("Missed benefit at most", missed_move)


def seven_fail():
    # Informative t must satisfy p(t) + q(t) < 1. Every such t lies in
    # (1/100, 1/5) since p decreases and q increases.
    assert p(Q(1,100)) + q(0) >= 1
    assert p(H) + q(Q(1,5)) >= 1

    # In each bin give the analyst the best of both endpoints at once,
    # a more informative binary experiment. Remove vacuous bins.
    controls = []
    for i in range(4, 80):
        a, b = p(Q(i+1,400)), q(Q(i,400))
        if a + b < 1:
            controls.append((a, b))
    assert len(controls) == 75

    # A lower bound between nodes is obtained by a chord of Bayes risk.
    odds = [Q(3,2)**j for j in range(-20, 21)]
    grid = [Q(0)] + [r/(1+r) for r in odds] + [Q(1)]
    values = [min(x, 1-x) for x in grid]
    scale = 10**8

    def weighted(left, right):
        """Lower bound for the remaining risk at unnormalized prior masses."""
        mass = left + right
        x = left / mass
        i = bisect_left(grid, x)
        if x == grid[i]:
            return mass * values[i]
        a, b = grid[i-1], grid[i]
        return mass * ((b-x)*values[i-1] + (x-a)*values[i]) / (b-a)

    # Rounding downward keeps integer sizes small and preserves lower bounds.
    table = (14340000, 12432657, 5566870, 4510346, 2337900, 1818546, 1019198)
    for n in range(1, 8):
        updated = []
        for x in grid:
            y = 1-x
            best = min(weighted(x*a, y*(1-b)) + weighted(x*(1-a), y*b)
                       for a,b in controls)
            updated.append(Q((best * scale) // 1, scale))
        values = updated
        middle = values[grid.index(Q(1,2))]
        assert middle == Q(table[n-1], scale)
        print(n, "queries, equal-prior risk at least", middle, "scaled", middle*scale)
    assert middle > Q(1019,100000)


if __name__ == "__main__":
    eight_suffice()
    seven_fail()
