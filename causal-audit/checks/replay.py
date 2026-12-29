"""Check an exported decision tree from standard input, independent of its search.

Example: python brackets.py --policy 21 8 | python replay.py
The bound uses exact rational arithmetic with upward rounding at each node.
"""
import json
import sys
from fractions import Fraction as Q
from functools import cache
from math import ceil

D = 10**13
UPPER = {(21, 7): 10638, (21, 8): 8443, (10, 16): 11388,
         (10, 17): 9121, (7, 36): 10682, (7, 37): 9797,
         (5, 202): 10137, (5, 203): 9969}


def check(policy):
    h = Q(policy["h"])
    n = policy["max_replies"]
    nodes = policy["nodes"]

    @cache
    def walk(i):
        node = nodes[str(i)]
        if "decision" in node:
            assert node["decision"] in ("X", "Y")
            return (D, 0, 0) if node["decision"] == "X" else (0, D, 0)
        t = Q(node["threshold"])
        assert 0 < t < h
        p = Q(1, 20)+Q(9, 1000)*(1+t)/t
        q = Q(1, 20)+Q(9, 1000)*(1+t)/(h-t)
        assert p+q < 1
        a, b, i1 = walk(node["after_one"])
        u, v, i0 = walk(node["after_zero"])
        # Allow any probability from 0 to p of a one under the low
        # hypothesis, or from 0 to q of a zero under the high hypothesis.
        false_move = ceil(max(p*a+(1-p)*u, u))
        miss = ceil(max(q*v+(1-q)*b, b))
        return false_move, miss, 1+max(i0, i1)

    mass = false_move = miss = 0
    for root in policy["roots"]:
        weight = Q(root["probability"])
        assert 0 <= weight <= 1
        mass += weight
        a, b, steps = walk(root["node"])
        assert steps <= n
        false_move += weight*a
        miss += weight*b
    assert mass == 1
    high = UPPER[100*h, n]
    assert max(false_move, miss)*10**6 <= high*D
    print(f"h={h}, N={n}: both error probabilities at most 0.{high:06d}")


if __name__ == "__main__":
    check(json.load(sys.stdin))
