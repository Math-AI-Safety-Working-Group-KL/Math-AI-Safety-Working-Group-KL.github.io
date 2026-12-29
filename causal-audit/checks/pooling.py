"""Check the 37 versus more than 44,400 separation with rational arithmetic.

See Theorem 9.4 in the main article. The near-critical gain is 7 points.
This checks the pooled design and the lower bound for separate queries. The lower bound for pooling is in brackets.py.
"""
from fractions import Fraction as Q
from audit import tail, DELTA, ZETA, RHO, envelope


def check():
    B = Q(4,5)
    h = Q(7,100)
    a = (1+DELTA)/(1-DELTA)
    u = (1+B)/a**2-1
    H = (B+envelope(-u))/2
    pooled_limit = a**2-1
    assert pooled_limit < Q(5,100) < H < h
    assert (B+1)*(1-1/a**4)/2 == H
    assert u >= a-1 and envelope(u) == B

    # Move in both groups from Y to X. Each pure comparison has advantage d_i.
    # 100 tickets use each group and seven force disagreement.
    assert 4*50+7 == 207
    assert 2*Q(50,207)==1/(2*(1+h/2))
    p = ZETA + RHO*DELTA*207/7
    assert p == Q(2213,7000)
    e = tail(37,p,19)
    assert e < Q(979,100000)
    print("Pooled: 37 replies, worst error %.12f." % e)

    # The two worlds give overall gains zero and h, respectively.
    # Reflect group 2 so that both comparisons have positive endpoints.
    b, v = Q(72858,100000), Q(66,100)
    assert (b-b)/2 == 0 and (B-v)/2 == h
    assert 0 < v < b < B
    e = Q(989,2000)
    ell = e/(1-e)
    assert ell == Q(989,1011)
    for lo, hi in ((b,B),(v,b)):
        # r=(t-lo)/(hi-t). For each of the two weighted sums of errors,
        # multiply the inequality by (hi-lo)/(.009) and use AM-GM.
        # p=ZETA+.009*(1+hi+(1+lo)/r)/(hi-lo)
        # q=ZETA+.009*(1+lo+(1+hi)*r)/(hi-lo).
        for a,c in ((1,ell),(ell,1)):
            need = ((ell-ZETA*(a+c))*(hi-lo)/(DELTA*RHO)
                    - a*(1+hi)-c*(1+lo))
            assert max(0,need)**2 < 4*a*c*(1+lo)*(1+hi)
        # The shorter, common bound displayed in the paper.
        assert (1+lo)+ell*(1+hi) < (1+hi)+ell*(1+lo)

    # For each question the two nonnegative simulation probabilities
    # in the paper sum to <=1 because p+q<=1. Check the coefficients
    # of the inverse channel map.
    assert (1-e)/(1-ell)-e*ell/(1-ell) == 1
    assert e-(1-e)*ell == 0

    # A majority of 44,401 independent guesses is optimal at equal priors.
    # Even the first 251 terms of its error tail exceed one percent.
    # The scaled integers are rounded DOWN at each multiplication.
    from math import comb
    n, k, D = 44401, 22201, 10**12
    assert 2*k == n+1 and n-1 == 1200*37
    term = D*comb(n,k)*989**k*1011**(n-k)//2000**n
    assert term == 255129230
    total = 0
    for i in range(k,k+251):
        total += term
        term = term*(n-i)*989//((i+1)*1011)
    assert total == 10224632876
    assert Q(total,D) > Q(1022,100000) > Q(1,100)
    print("Separate: even 44,401 guesses have average error at least 0.%012d." % total)
    print("The separate budget must exceed 1,200 times the pooled minimum.")


if __name__=="__main__":
    check()
