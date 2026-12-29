"""Exact detection boundaries when groups have equal shares.

Use Python 3.11+ with fractions or decimals.
    python3 groups.py --counts 1 2 3 21 22 200 --gain 0.07
    python3 groups.py --counts 2 --gain 0.05 --margin .1 --regret .01

This concerns distinguishability with arbitrarily many replies. It is not
a claim about finite sample budgets. See Theorem 9.3 and Proposition 12.2.
"""
from fractions import Fraction as Q
from argparse import ArgumentParser


def upper(x, B, delta):
    """Greatest compatible alternative to a given gain (Lemma 12.1)."""
    if not delta:
        return x
    if delta == 1:
        return B
    a=(1+delta)/(1-delta)
    if x <= 1-a:
        y=1-(1-x)/a**2
    elif x < 1/a-1:
        y=delta*x/(x+delta)
    else:
        y=a*a*(1+x)-1
    return min(y,B)


def endpoint_counts(groups, B, delta):
    """A list of (multiplicity, null gain, alternative gain).

    A maximizer has all but one coordinate at -B or u. The number at
    -B is determined by the required zero mean, up to the coincident
    vertex when no intermediate coordinate is necessary.
    """
    if groups<1 or not 0<B<=1 or not 0<=delta<=1:
        raise ValueError("Require positive group count, 0 < B <= 1, and 0 <= regret <= 1.")
    if upper(Q(0),B,delta)==B or delta==0:
        return [(groups,Q(0),upper(Q(0),B,delta))]
    a=(1+delta)/(1-delta)
    u=(1+B)/a**2-1
    k=groups*u//(B+u)
    z=k*B-(groups-k-1)*u
    assert -B<=z<=u and upper(u,B,delta)==B and upper(-B,B,delta)==-u
    cases=[(k,-B,-u),(1,z,upper(z,B,delta)),(groups-k-1,u,B)]
    assert sum(n*x for n,x,_ in cases)==0
    return [(n,x,y) for n,x,y in cases if n]


def limit(groups,B,delta):
    return sum(n*y for n,_,y in endpoint_counts(groups,B,delta))/groups


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--counts",nargs="+",type=int,default=[1,2,3,21,22,200])
    parser.add_argument("--gain",type=Q,default=Q(7,100))
    parser.add_argument("--margin",type=Q,default=Q(1,10))
    parser.add_argument("--regret",type=Q,default=Q(1,100))
    parser.add_argument("--pairs",action="store_true",help="show exact worst-case pairs")
    args=parser.parse_args()
    B=1-2*args.margin
    if (min(args.counts)<1 or not 0<args.gain<=B<=1 or not 0<=args.regret<=1):
        parser.error("Check the group counts, gain, margin and regret. The gain must be positive and in range.")
    print("Gains strictly above the displayed limit can be detected with enough replies.")
    print("The decision uses exact fractions. The display is rounded.")
    print(f"Target {float(args.gain):.7%}. Pooled limit {float(limit(1,B,args.regret)):.7%}.")
    for m in args.counts:
        H=limit(m,B,args.regret)
        status="detectable" if args.gain>H else "can be hidden"
        print(f"{m:>6} equal groups    separate limit {float(H):.7%}    {status}")
        if args.pairs:
            for n,x,y in endpoint_counts(m,B,args.regret):
                print(f"    {n} group(s) with gain {x} in the first world and {y} in the second.")


if __name__=="__main__":
    main()
