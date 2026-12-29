"""Build the standalone Hugging Face distribution from this source release.

Python 3.11+ and the pdftotext command from Poppler. No downloads, network
clients or publishing steps. The included page map is enough unless the
LaTeX has changed. See the Makefile to regenerate it from compiled sources.
"""
from pathlib import Path
import sys, argparse, json, subprocess, shutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import index as ix

VERSION, DATE = "1.0.1", "2026-12-29"
CONTEXTS = {
 "audit": ("2026-12-29", "1.0.1", "Research article", "ChatGPT 6.3 Astra"),
 "recovery": ("2026-12-19", "1.0.1", "Technical companion", "ChatGPT 6.3 Astra")
}
CURATORS = [
 {"name":"Yash Lodha", "affiliation":"Purdue University"},
 {"name":"Thomas Koberda", "affiliation":"University of Virginia"},
 {"name":"Arman Darbinyan", "affiliation":"University of Southampton"}
]
CURATION = "Human understanding and curation of the mathematics"
SCOPE = "Research drafts for review. Computational checks cover specified examples. No claim of peer review, formal verification or deployment validity."
AGENDA = "https://github.com/Math-for-AI-Safety/MAIS/blob/main/open-problems/"
QUESTIONS = [
 ("MAIS-O2","recovery","main:masked","How many sampled actions suffice to recover the graph and tables?",
  "Partial in general. Sharp order on the full parity class and further bounds with masks.",
  "For the elementary finite bound see the main article, Theorem 6.1. Read Theorems A, B and E in the companion for full assumptions and the distinction between expected loss and confidence."),
 ("MAIS-O35","recovery","main:matrix","How does two-variable recovery change near the regret floor?",
  "Results for a full two-direction family with specified utility slices. Other compact subfamilies remain open.",
  "In the stated regime the expected-loss classification depends on the active slices. See also Theorem D on the proposed exact channel-capacity multiplier."),
 ("MAIS-O27","recovery","main:edge","When is ambiguity small and when must an edge survive?",
  "Sharp result for the full parity family.",
  "The loss for a pair of compatible truths and the minimax error radius are distinct quantities."),
 ("review-effect","audit","thm:review","Can agreement predictions compare alternative placements of human review?",
  "Resolved under the stated hidden-input interface.",
  "The fair lottery has advantage equal to the reduction in failure probability. A one-parameter family proves a matching reduction for all losses in this effect."),
 ("audit-cost","audit","thm:budgets","How many answers distinguish a nonpositive gain from a specified benefit?",
  "Four exact budgets with per-lottery regret 0.01, independent flip probability 0.05, and both errors at most 0.01.",
  "Gains of 5, 7, 10 and 21 percentage points require 203, 37, 17 and 8 replies. The budgets exclude training and are minimax without side data."),
 ("pooling","audit","thm:separate","Can concealing the job type change what can be identified?",
  "Sharp threshold for two equal shares, with a finite characterization for arbitrary finite shares.",
  "For margin 0.1 and regret 0.01, a five-point gain is detectable with pooled menus but may be invisible to all separate queries. The sharp finite cost for separate queries remains open."),
 ("pooling-cost","audit","thm:hundred","When both services can detect a gain, how much can pooling save?",
  "A factor greater than 1,200 under the stated model. The pooled minimum is exact. We give a lower bound for the separate service.",
  "For a seven-point gain in two equally weighted groups, 37 pooled replies are necessary and sufficient. Even 44,400 separate replies fail in the worst case. Theorem 12.3 also gives the order near the separate-query boundary."),
 ("many-groups","audit","thm:many-cost","Can the number of calls be bounded independently of the number of groups?",
  "Dimension-independent bounds differ by a squared logarithmic factor in the distance to the separate-query boundary.",
  "The analysis samples groups by their shares, coupling successive levels of a search. It counts forecast calls and does not price computing the boundary. See Proposition 9.5 for a simple uniform boundary."),
 ("transfer","audit","prop:drift","How does an error bound for each modeled risk affect a test of real gains?",
  "Sharp when the only link is a per-risk discrepancy bound.",
  "Shift the two endpoints inward by twice the per-risk tolerance. Without enough separation the two hypotheses can induce identical replies."),
 ("learning","audit","lem:fit","Does a correct recommendation certify small regret on all menus?",
  "No. A synthetic counterexample and an exact finite audit of the fitted table.",
  "The certificate uses the known simulator law. Audit replies alone give no such independent validation."),
 ("gap","audit","thm:gap","Why does the sample budget grow rapidly near the regret boundary?",
  "Uniform upper and lower bounds in terms of the best separation of legal reported probabilities.",
  "For a small gap and fixed confidence the required number of replies grows as the inverse square of that gap."),
 ("averaging","audit","thm:expmean","Can the expected loss reach its limiting value with finitely many noisy answers?",
  "No for fixed positive reporting noise and regret strictly between zero and half the range parameter.",
  "Randomizing with the corrected reply frequency yields exponential convergence. The confidence criterion has a different threshold and cost.")
]


def metadata(doc):
    date,version,kind,by = CONTEXTS[doc]
    stem=ix.SOURCES[doc]
    return dict(paper=doc,title=ix.TITLES[doc],document_kind=kind,version=VERSION,
                date=DATE,source_date=date,source_version=version,drafted_by=by,
                human_curators=CURATORS,curator_role=CURATION,
                source_tex_sha256=ix.sha(ROOT/(stem+".tex")),source_tex_path=stem+".tex",
                source_pdf_path=stem+".pdf",verification_status=SCOPE)


def full_paper(doc, info, num):
    src,pdf=ROOT/info['source_tex_path'],ROOT/info['source_pdf_path']
    extracted = subprocess.check_output(["pdftotext","-enc","UTF-8","-layout",str(pdf),"-"]).decode()
    pages=extracted.split("\f")
    if not pages[-1].strip():
        pages.pop()
    assert len(pages)==num
    rendered="\n\n".join(f"--- Physical PDF page {i+1} ---\n{p}" for i,p in enumerate(pages))
    bib=(ROOT/"citation.bib").read_text(encoding="utf-8").strip().split("\n\n")
    return dict(id=doc+"-complete",**info,record_type="complete_paper",source_pdf_sha256=ix.sha(pdf),
                pdf_page_start=1,pdf_page_end=len(pages),text_tex=src.read_bytes().decode("utf-8"),
                text_pdf_extracted=rendered,citation_bib=bib[0 if doc=="audit" else 1])


def questions(passages, theorems):
    pm={p["id"]:p for p in passages}
    tm={(t["paper"],t["label"]):t for t in theorems}
    for key,doc,label,question,status,note in QUESTIONS:
        t=tm[doc,label]
        p=pm[t["passage_id"]]
        url=AGENDA+key+".md" if key.startswith("MAIS-") else ""
        yield dict(id="question-"+key, **p_meta(p),question_id=key,
                   question=question, question_source_url=url, status=status,
                   note=note,focus_result_id=t["id"],passage_id=p["id"],
                   section_id=p["section_id"],source_line_start=p["source_line_start"],
                   source_line_end=p["source_line_end"],text_tex=p["text_tex"])


def p_meta(p):
    return {k:p[k] for k in ("paper","title","version","source_tex_path",
                      "source_pdf_path","pdf_page_start","pdf_page_end","source_tex_sha256")}


def explanations():
    for name,filename in [("abstract","abstract.txt"),("summary","summary.txt"),
                          ("short-guide","review-guide.tex"),("reading-guide","README.md"),
                          ("checks","checks/README.md")]:
        yield dict(id="audit-"+name,record_type=name,**metadata("audit"),source_path=filename,
                   text=(ROOT/filename).read_text(encoding="utf8"))


def software():
    files=sorted((ROOT/"checks").glob("*.py"))+[ROOT/"technical/check-sampled-recovery.py",ROOT/"review.py",ROOT/"groups.py",ROOT/"review-lab.html"]
    for path in files:
        yield dict(id="software-"+path.stem,version=VERSION,filename=path.relative_to(ROOT).as_posix(),
                   format=path.suffix[1:],sha256=ix.sha(path),text=path.read_bytes().decode())


def rows(name):
    with (ROOT/"examples"/(name+".jsonl")).open(encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def policies(nodes=False):
    # A row per tree and a second table of nodes avoid multi-megabyte JSON lines.
    for path in sorted((ROOT/"examples/policies").glob("*.json")):
        obj=json.loads(path.read_text())
        data=obj.pop("nodes")
        policy_id="policy-"+path.stem
        if not nodes:
            yield dict(id=policy_id, **obj, node_count=len(data),delta="1/100",zeta="1/20")
            continue
        for key,item in data.items():
            yield dict(id=policy_id+"-node-"+key,policy_id=policy_id,node=int(key),
                       decision=item.get("decision",""), threshold=item.get("threshold",""),
                       after_one=item.get("after_one",-1),after_zero=item.get("after_zero",-1))


def write(folder, name, records):
    seen=set()
    with (folder/(name+".jsonl")).open("w",encoding="utf8",newline="\n") as f:
        for row in records:
            assert row["id"] not in seen
            seen.add(row["id"])
            print(json.dumps(row,ensure_ascii=False,allow_nan=False,separators=(",",":")),file=f)
    print(f"{name:25s} {len(seen):7d}")
    return len(seen)


def build(folder):
    mapping = json.loads(ix.MAP.read_text(encoding="utf-8"))
    docs = ix.load_data(mapping)
    folder.mkdir(parents=True,exist_ok=True)
    records = {k:[] for k in ("papers","sections","passages","theorems")}
    for d,(s,p,t) in docs.items():
        meta=metadata(d)
        records["papers"].append(full_paper(d,meta,mapping[d]["pages"]))
        for key,items in [("sections",s),("passages",p),("theorems",t)]:
            records[key].extend([{**meta,**r} for r in items])
        for field in ("source_pdf_path","source_tex_path"):
            name=meta[field]
            dest=folder/"documents"/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,dest)
    for name in ("citation.bib","review-lab.html","review-guide.pdf","review-guide.tex"):
        shutil.copyfile(ROOT/name,folder/"documents"/name)
    records['research-questions']=questions(records['passages'],records['theorems'])
    records.update(explanations=explanations(),designs=rows("designs"),fits=rows("training"),
                   policies=policies(),software=software())
    records["policy-nodes"]=policies(nodes=True)
    records["group-limits"]=rows("group-limits")
    counts={name:write(folder,name,r) for name,r in records.items()}
    config=["configs:"]
    for name in records:
        config.append("- config_name: "+name)
        if name=="passages":
            config.append("  default: true")
        config.extend(["  data_files:","  - split: train",f"    path: {name}.jsonl"])
    card=(ROOT/"tools/dataset-card.md").read_text(encoding="utf-8").replace("@@configs@@","\n".join(config))
    for name,num in counts.items():
        card=card.replace("@@"+name+"@@",str(num))
    assert "@@" not in card
    (folder/"README.md").write_text(card,encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    build(parser.parse_args().output)

