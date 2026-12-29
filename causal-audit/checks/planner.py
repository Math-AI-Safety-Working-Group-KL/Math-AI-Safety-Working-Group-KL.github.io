"""Example and boundary tests for the offline fixed-menu planner."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from review import errors, plan, tail


def verify():
    for h, n, k in [(21,8,5),(10,17,9),(7,37,19),(5,203,102)]:
        v=plan(gain=Q(h,100))
        assert (v["n"],v["k"]) == (n,k)
        assert max(v["bounds"]) < Q(1,100)
        assert v["bounds"] == (tail(n,v["p"],k),tail(n,v["q"],n-k+1))
    assert "obstruction" in plan(gain=Q(4,100))
    assert "obstruction" in plan(gain=Q(5,100),drift=Q(5,1000))
    assert "obstruction" in plan(gain=Q(1,5),drift=Q(1,20))
    assert plan(delta=Q(0),flip=Q(0))["n"]==1
    critical=Q(400,9801)
    assert "obstruction" in plan(gain=critical)
    assert "obstruction" not in plan(gain=critical+Q(1,10**16))
    count=0
    for h in range(1,51):
        for d in range(21):
            for tol in (0,2,7):
                gain,regret,drift=Q(h,100),Q(d,500),Q(tol,1000)
                u,w=2*drift,gain-2*drift
                flip=Q(1,9)
                target=Q(1,20)
                v=plan(gain,regret,flip,target,drift)
                feasible=w>u and (1+u)*((1+regret)/(1-regret))**2 < 1+w
                assert feasible == ("obstruction" not in v)
                if feasible:
                    t,n,k=v["t"],v["n"],v["k"]
                    p,q=errors(u,w,t,regret,flip)
                    assert u<t<w and p+q<1 and k>n*p and k-1<n*(1-q)
                    assert sum(v["weights"])==1
                    if n < 80:
                        assert max(tail(n,p,k),tail(n,q,n-k+1)) <= target
                count+=1
    print(f"Verified {count} further designs and obstructions, including drift.")


if __name__=="__main__":
    verify()
