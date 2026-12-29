"""Exact checks and study of equal groups for the pooling experiment."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse
import sys
import json

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from groups import upper, endpoint_counts, limit


def brute_force(m, B, d):
    """Enumerate the vertices instead of solving for their multiplicities."""
    if d==0:
        return F(0)
    u=(1+B)*((1-d)/(1+d))**2-1
    if u<=0:
        return B
    best=F(0)
    for end in product((-B,u),repeat=m-1):
        z=-sum(end,F(0))
        if -B<=z<=u:
            alt=sum((upper(x,B,d) for x in (*end,z)),F(0))/m
            best=max(best,alt)
    return best


def examples():
    B,d=F(4,5),F(1,100)
    pooled=limit(1,B,d)
    W=4*(1+B)*d/(1+d)**2
    assert W==F(720,10201) and 199*W/200>F(702,10000)
    for m in range(1,201):
        H=limit(m,B,d)
        pairs=endpoint_counts(m,B,d)
        assert sum(n for n,x,y in pairs)==m
        assert all(-B<=x<=y<=B and upper(x,B,d)==y for n,x,y in pairs)
        assert sum(n*x for n,x,y in pairs)==0
        assert sum(n*y for n,x,y in pairs)==m*H
        assert pooled<=H<=W and (m-1)*W/m<=H
        yield dict(id=f"equal-groups-{m:03d}",groups=m,B=str(B),delta=str(d),
                   pooled_limit=str(pooled),separate_limit=str(H),separate_limit_decimal=float(H),
                   separate_detects_seven_points=H<F(7,100),
                   worst_case=[dict(count=n,low_gain=str(x),high_gain=str(y)) for n,x,y in pairs])


def verify():
    for n,b,k in product(range(1,10),[1,3,4,7,10],[0,1,5,9,12,18,40,100]):
        B,d=F(b,10),F(k,100)
        assert limit(n,B,d)==brute_force(n,B,d)
    rows=list(examples())
    assert rows[1]["separate_detects_seven_points"]
    assert not rows[20]["separate_detects_seven_points"]
    assert rows[21]["separate_detects_seven_points"]
    assert not rows[-1]["separate_detects_seven_points"]
    print("Checked 360 small vertex problems, plus sharp boundaries for 1 to 200 groups.")
    return rows


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="regenerate the 200 group-limit rows")
    path=Path(__file__).resolve().parents[1]/"examples/group-limits.jsonl"
    data="".join(json.dumps(r,separators=(",",":"))+"\n" for r in verify())
    if parser.parse_args().write:
        path.write_text(data,encoding="utf8")
    else:
        assert path.read_text(encoding="utf8")==data
