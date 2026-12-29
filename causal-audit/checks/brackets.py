"""Exact bounds for the minimax probability of a bad audit.

Python 3.10+ standard library. All arithmetic for the certificates is integer.
Run "python brackets.py" to check the table. "python brackets.py --policy 21 8"
prints an adaptive audit as JSON. Choose a root with the indicated probability.
At each test use the lottery for the given threshold, follow the reported bit,
and stop at X (move) or Y (keep). A fixed budget permits stopping early.

The hypotheses are d <= 0 and d >= H/100. Regret is at most 0.01 per
question. Independent reporting errors have probability 0.05. See the paper
for the least favorable endpoint construction and the proof by interpolation.
"""
import argparse
import json
from bisect import bisect_left, bisect_right
from fractions import Fraction
from itertools import pairwise
from math import isqrt

D = 10**14                 # multiply each probability bound by D
G = 10**7
Y = G**2                   # prior masses (s**2, Y) need not sum to 1
BUDGET = {21: 8, 10: 17, 7: 37, 5: 203}


def constants(H):
    """At v = t/(h-t), p=(P+R/v)/T and q=(Q+S*v)/T."""
    return 1000*H, 59*H+900, 50*H+900, 900, 9*(100+H)


def grid(H):
    T, P, Q, R, S = constants(H)
    ell = {21: 14, 10: 28, 7: 43, 5: 70}[H]
    # Both p/(1-q) and q/(1-p) exceed ell/100 by AM-GM.
    assert max(0, ell*(T-Q)-100*P, ell*(T-P)-100*Q)**2 < 400*ell*R*S
    roots = ([G*24**j//25**j for j in range(120, 0, -1)] +
             [G] + [G*25**j//24**j for j in range(1, 121)])
    xs = [s*s for s in roots]
    assert xs[0] > 0 and all(x < z for x, z in pairwise(xs))
    windows = []
    for i, s in enumerate(roots):
        x = s*s
        # After one, the new abscissa lies in (x*ell/100, x).
        # After zero, it lies in (x, x*100/ell).
        left = bisect_right(xs, ell*x//100)
        right = bisect_left(xs, (100*x+ell-1)//ell)
        windows.append((s, x, left, i, right))
    return xs, windows


def chords(xs, values):
    """Lower bounds on D times the Bayes risk at prior masses (x, Y).

    Keep a concave chain of sampled points and join by chords. Every
    segment is valid by concavity, even when it skips sample points.
    A horizontal last ray is valid by monotonicity of the risk in x.
    Round both coefficients of each line A*x+B*Y downward.
    """
    chain = [(0, 0)]
    for x, r in zip(xs, values):
        while len(chain) >= 2:
            v, w = chain[-1]
            a, b = chain[-2]
            if (w-b)*(x-v) > (r-w)*(v-a):
                break
            chain.pop()
        chain.append((x, r))
    while chain[-1][1] <= chain[-2][1]:
        chain.pop()
    vertices = [x for x, _ in chain]
    pieces = [((w-r)//(z-x), (z*r-x*w)//((z-x)*Y))
              for (x, r), (z, w) in pairwise(chain)]
    pieces.append((0, chain[-1][1]//Y))
    lines = [pieces[bisect_right(vertices, x)-1] for x in [0]+xs]
    assert all(A >= a and B <= b for (A, B), (a, b) in pairwise(lines))
    return lines


def lower_step(H, xs, windows, values):
    """A lower bound for all adaptive questions and all randomizations."""
    T, P, Q, R, S = constants(H)
    lines = chords(xs, values)
    out = []
    for s, x, left, i, right in windows:
        best = T*values[i]                # an uninformative question
        for A, B in lines[left:i+1]:      # chords following a one
            for a, b in lines[i+1:right+1]:  # chords following a zero
                L, J = A-a, b-B
                # R*x*L/v + S*Y*J*v >= 2*s*G*sqrt(R*S*L*J).
                cost = x*(T*a+P*L) + Y*(T*B+Q*J) + 2*s*G*isqrt(R*S*L*J)
                if cost < best:
                    best = cost
        out.append(best//T)
    return out


def ceil_ratio(a, b):
    return (a+b-1)//b


def upper_step(H, windows, plans, nodes):
    """Construct feasible plans, one per grid point, plus two constant actions.

    A plan is (upper false-move bound, upper miss bound, node index).
    Restricting candidates is a heuristic here. Every accepted candidate
    gives a rigorous upper bound by its two branchwise error inequalities.
    """
    T, P, Q, R, S = constants(H)
    out = [plans[0]]
    for s, x, left, i, right in windows:
        old = plans[i+1]
        best = T*(old[0]*x+old[1]*Y)
        opt = None
        for A, B, one in plans[left:i+2]:
            for a, b, zero in plans[i+1:right+2]:
                L, J = A-a, b-B
                if L <= 0 or J <= 0:
                    continue
                M, N = T*a+P*L, T*B+Q*J
                c = isqrt(R*S*L*J)
                cost = M*x + N*Y + 2*s*G*c
                if cost < best:
                    best = cost
                    opt = M, N, L, J, c, one, zero
        if opt:
            M, N, L, J, c, one, zero = opt
            # Choose t near AM-GM equality, rounded to six decimals.
            # Recompute v = t/(h-t) and check p+q < 1.
            u, v = s*c, G*S*J
            num = (10_000*H*u + (u+v)//2)//(u+v)
            den = 10_000*H - num
            if (P+Q)*num*den + R*den**2 + S*num**2 < T*num*den:
                # Round a+p*(A-a) and B+q*(b-B) UP, using exact p and q.
                alpha = ceil_ratio(M*num+R*L*den, T*num)
                beta = ceil_ratio(N*den+S*J*num, T*den)
                old = alpha, beta, len(nodes)
                nodes.append((num, den, one, zero))
        out.append(old)
    return out+[plans[-1]]


def mix(plans):
    """Randomize once between two feasible plans to balance the errors."""
    bound, index = min((max(a, b), i) for a, b, i in plans)
    roots = [(Fraction(1), index)]
    for A, B, i in plans:
        if A <= B:
            continue
        for a, b, j in plans:
            if a >= b:
                continue
            den = (A-B)+(b-a)
            cost = ceil_ratio(A*b-a*B, den)
            if cost < bound:
                bound = cost
                roots = [(Fraction(b-a, den), i), (Fraction(A-B, den), j)]
    return bound, roots


def policy(H, n, nodes, roots):
    """Keep just the reachable nodes and report the exact decimal thresholds."""
    result = {}

    def add(i):
        if i in result:
            return
        if i < 2:
            result[i] = {"decision": "X" if i == 0 else "Y"}
            return
        num, den, one, zero = nodes[i]
        assert num+den == 10_000*H
        t = f"0.{num:06d}"
        result[i] = {"threshold": t, "after_one": one, "after_zero": zero}
        add(one)
        add(zero)

    for _, i in roots:
        add(i)
    return dict(h=str(Fraction(H, 100)), max_replies=n,
                roots=[dict(probability=str(p), node=i) for p, i in roots],
                nodes=result)


# Entries are lower and upper bounds in millionths. The first budget
# is impossible for a one percent target, and the second is attainable.
TABLE = {(21, 7): (10630, 10638), (21, 8): (8410, 8443),
         (10, 16): (11343, 11388), (10, 17): (9105, 9121),
         (7, 36): (10628, 10682), (7, 37): (9735, 9797),
         (5, 202): (10026, 10137), (5, 203): (9875, 9969)}


def run(H, requested=None):
    xs, windows = grid(H)
    values = [D*min(x, Y) for x in xs]
    move, keep = (D, 0, 0), (0, D, 1)
    plans = [move]+[move if x < Y else keep for x in xs]+[keep]
    nodes = [None, None]
    for n in range(1, BUDGET[H]+1):
        values = lower_step(H, xs, windows, values)
        plans = upper_step(H, windows, plans, nodes)
        if (H, n) in TABLE:
            low = max(r//(x+Y) for r, x in zip(values, xs))
            high, roots = mix(plans)
            lower, upper = TABLE[H, n]
            assert lower*D <= low*10**6 <= high*10**6 <= upper*D
            assert (lower > 10000 if n < BUDGET[H] else upper < 10000)
            if requested == n:
                print(json.dumps(policy(H, n, nodes, roots), indent=2))
                return
            if requested is None:
                print(f"H={H:2d}  replies={n:3d}  "
                      f"0.{lower:06d} <= minimax error <= 0.{upper:06d}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", nargs=2, type=int, metavar=("H", "N"))
    args = parser.parse_args()
    if args.policy:
        if tuple(args.policy) not in TABLE:
            parser.error(f"choose a pair from {list(TABLE)}")
        run(*args.policy)
    else:
        for H in BUDGET:
            run(H)
