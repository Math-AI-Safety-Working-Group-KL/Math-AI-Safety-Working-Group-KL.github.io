"""Plan a fixed audit of a review proposal and optionally tally reported forecasts.

Examples:
    python3 review.py
    python3 review.py --answers 10110101
    python3 review.py --gain .05
    python3 review.py --gain .07 --two-groups
    python3 review.py --gain .05 --drift .005
    python3 review.py --gain .25 --regret .02 --flip .05 --error .05

This program generates a mathematical design. It never contacts a forecaster
or issues a real intervention. It cannot check the assumed accuracy or transfer.
Enter probabilities as fractions or decimals (one percent is .01).
"""
import argparse
from fractions import Fraction as Q
from math import ceil, isqrt
from textwrap import fill

# Proven minimal in Theorem 13.2 under the paper's complete class and interface.
FIXED = {Q(21,100):(Q(1,15),8,5), Q(1,10):(Q(1,20),17,9), Q(7,100):(Q(7,200),37,19),
         Q(1,20):(Q(1,40),203,102)}


def tail(n, p, k):
    from math import comb
    a, b = p.numerator, p.denominator
    return Q(sum(comb(n,j)*a**j*(b-a)**(n-j) for j in range(k,n+1)), b**n)


def errors(u, w, t, delta, flip):
    return (flip + (1-2*flip)*delta*(1+t)/(t-u),
            flip + (1-2*flip)*delta*(1+t)/(w-t))


def rational_threshold(u, w, delta, flip):
    """A strict gap is possible. Try the midpoint, then approximate t*."""
    t = (u+w)/2
    if sum(errors(u,w,t,delta,flip)) < 1:
        return t
    product = (1+u)*(1+w)
    scale = 100
    while True:
        t = Q(isqrt(product*scale**2 // 1), scale)-1
        if u < t < w and sum(errors(u,w,t,delta,flip)) < 1:
            return t
        scale *= 10


def plan(gain=Q(21,100), delta=Q(1,100), flip=Q(1,20), error=Q(1,100), drift=Q(0)):
    """Inputs are exact fractions. Return a sufficient design or an obstruction."""
    if not (0 < gain <= 1 and 0 <= delta <= 1 and 0 <= flip < Q(1,2)
            and 0 < error < Q(1,2) and 0 <= drift <= 1):
        raise ValueError("Require 0 < gain <= 1, 0 <= regret,drift <= 1, 0 <= flip < .5 and 0 < error < .5.")
    u,w = 2*drift,gain-2*drift
    if u >= w:
        return {"obstruction":"The same modeled workflow can be within the stated drift of both cases."}
    if (1+w)*(1-delta)**2 <= (1+u)*(1+delta)**2:
        return {"obstruction":"The two modeled endpoints admit identical legal answers to every lottery."}
    standard = (delta == Q(1,100) and flip == Q(1,20) and error == Q(1,100) and not drift)
    if standard and gain in FIXED:
        t,n,k = FIXED[gain]
        p,q = errors(u,w,t,delta,flip)
        bounds = (tail(n,p,k),tail(n,q,n-k+1))
        assert max(bounds) <= error
        proof = "Theorem 13.2. This budget is minimal under the full audit assumptions."
    else:
        t = rational_threshold(u,w,delta,flip)
        p,q = errors(u,w,t,delta,flip)
        gap = 1-p-q
        # Any error of the midpoint vote entails a deviation of at least gap/2.
        # Hoeffding gives exp(-n*gap**2/2) <= 2**(-j) <= requested error.
        j = 1
        while Q(1,2**j) > error:
            j += 1
        n = ceil(2*j/gap**2)
        k = ceil(n*(p+1-q)/2)
        bounds = (Q(1,2**j),)*2
        proof = "Hoeffding bound. This conservative budget can exceed the minimum."
        if p == q == 0:
            n,k,bounds,proof = 1,1,(Q(0),Q(0)),"One noiseless, optimal reply suffices."
    a,b = 1/(2*(1+t)),t/(1+t)
    assert 2*a+b==1 and p+q<1 and 1<=k<=n
    return dict(t=t,weights=(a,a,b),n=n,k=k,p=p,q=q,bounds=bounds,proof=proof)


def report(result, args):
    print("A review assignment experiment")
    print("Current reviewer at Y. Proposed reviewer at X.")
    if args.two_groups:
        print("Both groups move in the same direction. They have equal shares.")
        print("The forecaster must predict before learning the selected group.")
    print(f"Test no gain against a gain of at least {args.gain} per affected job.")
    print(f"Regret {args.regret}, flip probability {args.flip}, per-risk drift at most {args.drift}.")
    print(f"Each error must be at most {args.error}.")
    print()
    if "obstruction" in result:
        print("Impossible under the stated uniform assumptions.")
        print(result["obstruction"])
        return
    a,b,c = result["weights"]
    n,k = result["n"],result["k"]
    print(f"Send the following single menu {n} times. Keep the branch hidden.")
    print()
    print("  Both reports concern the same binary fact on a fresh job.")
    print("  Implement each switch before anyone uses the corresponding answer.")
    groups = ["group 1, ", "group 2, "] if args.two_groups else [""]
    for group in groups:
        print(f"  With probability {a/len(groups)}, {group}correct X and leave Y alone.")
        print(f"  With probability {b/len(groups)}, {group}reverse X and correct Y.")
    print(f"  With probability {c}, {groups[0]}force X correct and Y incorrect.")
    print("  Predict agreement (1) or disagreement (0) before any draw is revealed.")
    print()
    print(f"Move to X on at least {k} reported ones out of {n}. Otherwise keep Y.")
    print(result["proof"])
    print("Each bound concerns the chance of a wrong recommendation under its hypothesis.")
    for name,v in zip(["False move","Missed move"],result["bounds"]):
        print(f"{name}, bound rounded up to 10 decimal places: {ceil(v*10**10)/10**10:.10f}")
    if args.answers is not None:
        bits = "".join(args.answers.split())
        if len(bits)!=n or set(bits)-{"0","1"}:
            raise ValueError(f"Expected exactly {n} reported bits.")
        count = bits.count("1")
        print(f"{count} reported ones. Decision under the model:", "move to X." if count>=k else "keep Y.")
    print()
    print(fill("Either answer is permitted for a positive gain smaller than the target. "
               "A move alone does not certify the size of the gain. The calculations assume "
               "the target is in range, fresh replies, and the menu and correction semantics in the article."))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    for name,value in [("gain","21/100"),("regret","1/100"),("flip","1/20"),("error","1/100"),("drift","0")]:
        parser.add_argument("--"+name,type=Q,default=Q(value),help="default "+value)
    parser.add_argument("--two-groups", action="store_true",help="pool two equally weighted groups before forecasting")
    parser.add_argument("--answers",help="string of reported bits, optionally separated by spaces")
    args=parser.parse_args()
    try:
        result = plan(args.gain,args.regret,args.flip,args.error,args.drift)
        if args.answers is not None and "obstruction" in result:
            raise ValueError("No valid design exists to score these replies.")
        report(result,args)
    except ValueError as e:
        parser.error(str(e))
