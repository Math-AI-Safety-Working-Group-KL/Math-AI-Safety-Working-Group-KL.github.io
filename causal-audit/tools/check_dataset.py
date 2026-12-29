"""Check the Hugging Face release against the source files. No network access."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys
import re

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import index as ix


def validate(folder, arrow):
    def rows(key):
        with (folder/(key+".jsonl")).open(encoding="utf8") as f:
            for line in f:
                yield json.loads(line)

    card=(folder/"README.md").read_text(encoding="utf8")
    assert "@@" not in card
    header=card.split("---\n",2)[1]
    assert header.count("  default: true")==1
    keys=re.findall(r"^- config_name: ([\w-]+)$",header,flags=re.M)
    assert len(keys)==len(set(keys))==12
    assert set(keys)=={p.stem for p in folder.glob("*.jsonl")}
    if arrow:
        from pyarrow import json as arrowjson
        import yaml
        meta=yaml.safe_load(header)
        assert [c["config_name"] for c in meta["configs"] if c.get("default")]==["passages"]
        for c in meta["configs"]:
            assert c["data_files"]==[dict(split="train", path=c["config_name"]+".jsonl")]

    ids=set()
    for key in keys:
        path=folder/(key+".jsonl")
        n=0
        for item in rows(key):
            assert item['id'] not in ids, item['id']
            ids.add(item['id'])
            n+=1
        assert n and f"| {chr(96)}{key}{chr(96)} " in card
        if arrow:
            table=arrowjson.read_json(path)
            assert table.num_rows==n
            assert all(c.null_count==0 for c in table.columns)
        print(key,n)

    texts={}
    for item in rows("papers"):
        text=item["text_tex"]
        assert hashlib.sha256(text.encode()).hexdigest()==item["source_tex_sha256"]
        for ext in ("tex","pdf"):
            src=item["source_"+ext+"_path"]
            assert ix.sha(folder/"documents"/src)==ix.sha(ROOT/src)==item["source_"+ext+"_sha256"]
        texts[item["paper"]]=text.splitlines(keepends=True)
    sections={r['id']:r for r in rows("sections")}
    passages={r['id']:r for r in rows("passages")}
    statements={r['id']:r for r in rows("theorems")}
    assert list(statements)==[r['id'] for r in json.loads((ROOT/'theorems.json').read_text())]
    for entry in [*sections.values(),*passages.values(),*statements.values(),*rows("research-questions")]:
        lines=texts[entry["paper"]]
        start=entry.get('source_line_start',entry.get('source_line'))
        assert "".join(lines[start-1:entry["source_line_end"]])==entry.get("text_tex",entry.get("statement_tex"))
        if "passage_id" in entry:
            p=passages[entry['passage_id']]
            assert entry["section_id"]==p["section_id"]
        if 'section_id' in entry:
            assert entry['section_id'] in sections
        if 'focus_result_id' in entry:
            assert statements[entry['focus_result_id']]['passage_id']==entry["passage_id"]
    for entry in rows("software"):
        assert hashlib.sha256(entry["text"].encode()).hexdigest()==ix.sha(ROOT/entry["filename"])==entry["sha256"]
    for filename in ("review-lab.html","review-guide.pdf","review-guide.tex","citation.bib"):
        assert ix.sha(folder/"documents"/filename)==ix.sha(ROOT/filename)
    assert any(item["id"]=="audit-short-guide" for item in rows("explanations"))
    for item in rows("explanations"):
        assert (ROOT/item["source_path"]).read_text(encoding="utf8")==item["text"]
    for key,filename in [("fits","training"),("designs","designs"),("group-limits","group-limits")]:
        src=ROOT/"examples"/(filename+".jsonl")
        assert list(rows(key))==[json.loads(line) for line in src.read_text().splitlines()]
    # Rebuild all policies using only the exported JSON Lines and run the
    # independent checker on the recovered graph, including root mixtures.
    plans={r["id"]:r for r in rows("policies")}
    trees={name:dict(h=p["h"],max_replies=p["max_replies"],roots=p["roots"],nodes={})
           for name,p in plans.items()}
    for r in rows("policy-nodes"):
        key=r["policy_id"]
        node=str(r["node"])
        assert node not in trees[key]["nodes"]
        if r["decision"]:
            assert r["after_one"]==r["after_zero"]==-1 and not r["threshold"]
            value=dict(decision=r["decision"])
        else:
            value={f:r[f] for f in ("threshold","after_one","after_zero")}
        trees[key]["nodes"][node]=value
    for k,t in trees.items():
        path=ROOT/"examples/policies"/(k.removeprefix("policy-")+".json")
        assert len(t["nodes"])==plans[k]["node_count"] and t==json.loads(path.read_text())
        subprocess.run([sys.executable,"-B",str(ROOT/"checks/replay.py")],input=json.dumps(t),text=True,check=True)
    print("All source links, hashes and policy reconstructions passed.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--arrow",action="store_true",help="also test PyArrow JSON and PyYAML")
    args=parser.parse_args()
    validate(args.folder,args.arrow)

