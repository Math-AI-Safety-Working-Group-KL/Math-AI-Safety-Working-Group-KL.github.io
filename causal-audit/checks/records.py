"""Validate the released records without resimulating the training sets."""
import json
from collections import defaultdict
from pathlib import Path
from fractions import Fraction as Q
from statistics import median
import train
import audit

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT/"examples"
CERTIFIED={"A":[0,0,0,29,715,1000], "B":[0,0,0,35,707,1000]}
WRONG={"A":[209,56,0,0,0,0],"B":[86,3,0,0,0,0]}


def validate():
    seen=set()
    runs=defaultdict(list)
    groups=defaultdict(list)
    after={(m,i):train.after_eight(m,i) for m in "AB" for i in (0,1)}
    for line in (EXAMPLES/"training.jsonl").read_text(encoding="utf8").splitlines():
        row=json.loads(line)
        m,n,seed=row["machine"],row["n_per_profile"],row["seed"]
        assert m in ("A","B") and n in train.SIZES
        assert seed%2 == (m=="B") and 0<=seed<2*train.SEEDS
        assert (m,n,seed) not in seen
        seen.add((m,n,seed))
        assert row["id"] == f"causal-fit-{m}-{seed:03d}-{n}"
        counts=row["agreement_counts"]
        assert set(counts) == {"_".join(j) for j in train.PROFILES}
        assert all(isinstance(c,int) and 0<=c<=n for c in counts.values())
        assert counts["0_0"]==counts["1_1"]==n and not counts["0_1"] and not counts["1_0"]
        score=Q(15*(counts["0_id"]+counts["flip_0"])-16*n,16*n)
        assert Q(row["fitted_score"])==score
        assert row["vote"] == ("X" if score>0 else "Y")
        x,y=Q(row["risk_x"]),Q(row["risk_y"])
        assert (x,y)==((Q(1,4),Q(1,2)) if m=="A" else (Q(1,2),Q(1,4)))
        assert Q(row["true_score"])==(15*(y-x)-1)/16
        wrong=(score>0)!=(y>x)
        assert row["wrong_before_flips"] == wrong
        assert Q(row["wrong_probability_after_eight"]) == after[m,int(wrong)]
        assert row["certified"] == (Q(row["worst_regret"])<=Q(1,100))
        groups[m,n].append(row)
        runs[m,seed].append((n,counts))
    assert len(seen)==12000
    for run in runs.values():
        assert [n for n,c in run]==list(train.SIZES)
        for (n,c),(m,d) in zip(run,run[1:]):
            assert all(0<=d[key]-c[key]<=m-n for key in c)
    summary=(EXAMPLES/"training.txt").read_text(encoding="utf8")
    for m in "AB":
        for i,n in enumerate(train.SIZES):
            rows=groups[m,n]
            assert len(rows)==1000
            median_regret=median(Q(r["worst_regret"]) for r in rows)
            k=sum(r["certified"] for r in rows)
            w=sum(r["wrong_before_flips"] for r in rows)
            assert k==CERTIFIED[m][i] and w==WRONG[m][i]
            risk=train.after_eight(m,Q(w,1000))
            assert f"{m:>4}{n:>15}{float(median_regret):>16.6f}{k:>12}{w:>14}{float(risk):>21.8f}" in summary
            if i<3:
                wrong=train.exact_fitting_error(m,n)
                risk=train.after_eight(m,wrong)
                assert f"{m:>4}{n:>15}{float(wrong):>21.9g}{float(risk):>24.9g}" in summary
    designs=[json.loads(x) for x in (EXAMPLES/"designs.jsonl").read_text().splitlines()]
    assert designs==list(audit.audit_designs())
    print("Verified 12,000 rows, nested counts, choices, risk arithmetic and summary tables.")


if __name__ == "__main__":
    validate()
