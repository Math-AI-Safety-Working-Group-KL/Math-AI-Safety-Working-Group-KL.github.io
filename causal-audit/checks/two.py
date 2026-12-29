"""Exact arithmetic for the two-query advantage in the one-sided switch test.

All comparisons use rational numbers. The argument reducing the continuum
of nonadaptive schedules to two derivative brackets is in the paper.
"""
from fractions import Fraction as F


def check():
    h = F(21, 100)
    delta = F(1, 100)
    zeta = F(1, 20)
    rho = 1 - 2*zeta
    root = F(11, 10)
    assert root**2 == 1 + h

    def error_bounds(t):
        p = zeta + rho * delta * (1+t) / t
        q = zeta + rho * delta * (1+t) / (h-t)
        assert 0 < p < 1-q < 1
        return p, q

    # First bit chooses the second experiment. Only the second bit is used
    # to decide, so the two branchwise error bounds are particularly simple.
    p, q = error_bounds(F(1, 10))
    p1, q1 = error_bounds(F(13, 200))
    p0, q0 = error_bounds(F(3, 20))
    assert p1 > p0 and q1 < q0
    alpha = p * p1 + (1-p) * p0
    beta = (1-q) * q1 + q * q0
    assert alpha == F(84949, 650000)
    assert beta == F(379897, 2900000)
    assert max(alpha, beta) < F(131, 1000)

    # Static schedules. Uninformative queries have been discarded.
    x, y = F(29,60), F(31,60)
    A = zeta + rho * delta * (1+h) / h
    C = zeta + rho * delta / h
    k = rho * delta * root / h
    assert (A,C,k) == (F(713,7000), F(13,140), F(33,700))
    lower = F(1313,10000)
    assert min(x,y) > lower                   # Constant test
    assert x*A + y*C + 2*k*min(x,y) > lower   # One informative bit

    def bracket(A, C, x, y, left, right):
        def p(v):
            return A + k/v

        def q(v):
            return C + k*v

        def scaled_derivative(v):
            return y*(1-q(v)) - x*p(v)/v**2

        assert 0 < left < right
        assert all(p(v) + q(v) < 1 for v in (left,right))
        assert scaled_derivative(left) < 0 < scaled_derivative(right)
        bound = x*p(right)**2 + y*q(left)*(2-q(left))
        assert bound > lower
        return bound

    and_bound = bracket(A,C,x,y,F(46,100),F(47,100))
    or_bound = bracket(C,A,y,x,F(48,100),F(49,100))
    print("Adaptive upper bounds for the two errors", alpha, beta)
    print("Lower bounds inside the AND and OR brackets", and_bound, or_bound)
    print("Adaptive worst error < 0.131 < 0.1313 < nonadaptive worst error.")


if __name__ == "__main__":
    check()
