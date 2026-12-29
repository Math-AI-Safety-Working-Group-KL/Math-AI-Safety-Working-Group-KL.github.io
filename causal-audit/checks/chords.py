"""Seven replies are insufficient, with no discretization of the questions.

This independent lower bound uses the Bayes risk for unnormalized prior
masses (x,y). It is homogeneous and concave, being an infimum of linear
functions. Maintain a lower bound which is a minimum of lines A*x+B*y.
Start from the exact terminal risk min(x,y).

An informative reply has errors p=P+K/v and q=Q+K*v for
v=(11/10)*t/(21/100-t). Use a minimizing line (A,B) after a one and
(a,b) after a zero. Since p+q < 1, the odds x/y decrease on a one and
increase on a zero. Comparing the two lines at the two posterior odds
gives A >= a and B <= b. The sum of the two weighted lower bounds is

    x*(a+P*(A-a)) + y*(B+Q*(b-B)) + K*(x*(A-a)/v + y*(b-B)*v).

By AM-GM the last term is at least 2*K*sqrt(x*y*(A-a)*(b-B)).
Taking the minimum over all ordered pairs is therefore a lower bound
uniformly in v. Identical lines cover replies carrying no information.

At x/y = s^2, y=1, tabulate the bound for 19 rational s. Join the
points by chords, including the endpoints (1,0) and (0,1) in prior
mass coordinates, where the true risk vanishes. On each interval the
corresponding line is below the true risk by concavity. The minimum
of *all* the lines is thus a valid lower bound everywhere. Repeat.
"""
from fractions import Fraction as F
from math import isqrt

P, Q, K = F(713, 7000), F(13, 140), F(33, 700)


def sqrt_down(z):
    scale = 10**8
    return F(isqrt(z * scale**2 // 1), scale)


def verify():
    grid = [F(4, 3)**j for j in range(-9, 10)]
    lines = [(1, 0), (0, 1)]
    for n in range(1, 8):
        terms = [(a + P*(A-a), B + Q*(b-B), 2*K*sqrt_down((A-a)*(b-B)))
                 for A, B in lines for a, b in lines if A >= a and B <= b]
        points = [(s*s, min(m*s*s + c + k*s for m, c, k in terms))
                  for s in grid]
        x, r = points[0]
        lines = [(r/x, 0), (0, points[-1][1])]
        for (x, r), (u, w) in zip(points, points[1:]):
            lines.append(((w-r)/(u-x), (u*r-x*w)/(u-x)))
        bound = points[9][1]/2
        print(n, "replies: 10^8 times equal-prior error >=", bound*10**8 // 1)
    assert bound > F(1038, 100000)


if __name__ == "__main__":
    verify()
