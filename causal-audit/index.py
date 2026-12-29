"""Source-grounded index for the two research drafts. Python 3.11+.

Use 'python index.py' with the included page map. After editing the TeX,
'make pdf' and 'make index' regenerate that map from the LaTeX auxiliary files.
All source line numbers and PDF pages are 1-based, both limits inclusive.
"""
from pathlib import Path
from bisect import bisect_right
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
SOURCES = {"audit": "causal-audit", "recovery": "technical/sampled-causal-recovery"}
TITLES = {"audit": "Which report should a human check? Learning the effect of an intervention from an AI forecaster",
          "recovery": "Recovering causal graphs from sampled decisions"}
MAP = ROOT/"tools"/"locations.json"
RESULTS = ROOT/"theorems.json"
LABEL = re.compile(r"\\label\{([^}]+)\}")
STATEMENT = re.compile(r"\\begin\{(theorem|mainthm|lemma|corollary|proposition)\}(?:\[(.*?)\])?")
HEADER = re.compile(r"\\(subsection|section)(\*?)\{(.+?)\}(?=\\(?:label|phantomsection)|\s*$)")
MARKER = re.compile(r"^% @page ([a-z0-9-]+) \| (.*?) \| (.+)$")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def formatted(x):
    return json.dumps(x, ensure_ascii=False, indent=2) + "\n"


def from_aux(doc, folder):
    stem = ROOT/SOURCES[doc]
    path = folder/(stem.name+".aux")
    text = path.read_text(encoding="utf8")
    labels = {key: [n, int(p)] for key,n,p in
              re.findall(r"\\newlabel\{([^}]+)\}\{\{([^{}]*)\}\{(\d+)\}",text)
              if key.startswith(("pg:", "main:", "thm:", "lem:", "prop:", "cor:", "sec:", "app:"))}
    toc = [[kind,n,int(p)] for kind,n,p in re.findall(
        r"\\contentsline \{(section|subsection)\}\{\\numberline \{([^}]+)\}.*?\}\{(\d+)\}\{(?:appendix|section|subsection)\.", text)]
    pages = int(re.search(r"\\@abspage@last\{(\d+)\}",text)[1])
    return {"tex_sha256": sha(stem.with_suffix(".tex")), "pages":pages, "labels":labels, "toc":toc}


def main_pages(lines, loc):
    sec, title, anchor = "opening", "Opening and reading guide", ""
    pages = []
    counter = 0
    for i, line in enumerate(lines,1):
        marker = MARKER.match(line)
        if not marker:
            continue
        key, part, subject = marker.groups()
        page = 1 if key == "start" else loc["labels"]["pg:"+key][1]
        if key == "references":
            sec, title, anchor = "references", "References", ""
        else:
            for h in lines[i:i+8]:
                m = HEADER.search(h)
                if m and m[1] == 'section' and not m[2]:
                    counter += 1
                    sec, title, anchor = str(counter), m[3], LABEL.search(h)[1]
                    break
        pages.append(dict(line=i, page=page, part=part, section=sec, section_title=title,
                          section_label=anchor, key=key, passage_title=subject))
    assert [a['page'] for a in pages] == list(range(1,loc['pages']+1))
    return pages


def recovery_pages(lines, loc):
    """Follow numbered headings in the original companion and its unnumbered front matter."""
    toc = iter(loc['toc'])
    unnumbered = iter([16,17,18,19,19,20,20,21,72])
    pages = []
    for i, line in enumerate(lines,1):
        m = HEADER.search(line)
        if not m and r"\begin{thebibliography}" not in line:
            continue
        if not m:
            key, subject, page = "references", "References", loc["pages"]
            sec,title,label = key,subject,""
        else:
            kind, star, subject = m.groups()
            subject = subject.replace(r"~\ref{main:exact}", " F").replace(r"~\ref{main:noise}", " D")
            if not star:
                k, number, page = next(toc)
                assert k == kind
                key = ("sec-" if kind=="section" else "sub-")+number
            elif kind == "section":
                if subject == "Introduction":
                    number, page = "opening",1
                    i = next(j+1 for j,t in enumerate(lines) if r"\begin{document}" in t)
                elif subject.startswith("Which questions"):
                    number, page = "guide",2
                else:
                    number, page = "mais",loc['labels']['sec:results'][1]
                key = number
            else:
                page = next(unnumbered)
                key = "topic-"+str(i)
            if kind == "section":
                sec, title = number,subject
                label = LABEL.search(line)[1] if LABEL.search(line) else ""
        pages.append(dict(line=i,page=page,part="Companion",section=sec,section_title=title,
                          section_label=label,key=key,passage_title=subject))
    assert next(toc,None) is None and next(unnumbered,None) is None
    # Fold very short section lead-ins into the first subsection.
    out = []
    for p in pages:
        if (out and out[-1]['section']==p['section'] and
                p['line']-out[-1]['line'] <= 4 and p['page']==out[-1]['page']):
            prev = out.pop()
            p['line'] = prev['line']
            p['passage_title'] = prev['passage_title']+" / "+p['passage_title']
        out.append(p)
    return out


def read_doc(doc, loc):
    stem = ROOT/SOURCES[doc]
    path = stem.with_suffix(".tex")
    assert sha(path)==loc["tex_sha256"], "Source changed. Rebuild the PDF and page map."
    lines = path.read_text(encoding="utf8").splitlines(keepends=True)
    pages = (main_pages if doc=="audit" else recovery_pages)(lines,loc)
    starts = [p["line"] for p in pages]
    assert starts == sorted(set(starts))
    passages,sections,results = [],[],[]
    for pos, p in enumerate(pages):
        start = p["line"]
        end = (starts[pos+1]-1 if pos+1<len(starts) else len(lines))
        last = (p["page"] if doc=="audit" else
                pages[pos+1]["page"] if pos+1<len(pages) else loc["pages"])
        # In the companion the next heading can occur on the last content page.
        # Its page is an inclusive navigation bound, not an exact line anchor.
        secid = doc+"-section-"+p["section"]
        shared = dict(paper=doc, part=p["part"], section=p["section"],
                      section_title=p["section_title"], section_id=secid,
                      section_label=p["section_label"], pdf_page_start=p["page"],pdf_page_end=last,
                      source_line_start=start,source_line_end=end, text_tex="".join(lines[start-1:end]))
        row = dict(id=doc+"-passage-"+p["key"], passage_title=p["passage_title"],**shared)
        passages.append(row)
        if sections and sections[-1]["id"]==secid:
            prev=sections[-1]
            prev["text_tex"]+=row["text_tex"]
            prev.update(pdf_page_end=last,source_line_end=end)
        else:
            sections.append(dict(id=secid, **shared))

    for i,line in enumerate(lines,1):
        m = STATEMENT.search(line)
        if not m or line.lstrip().startswith("%"):
            continue
        env, short = m.groups()
        j = next(k+1 for k in range(i-1,len(lines)) if "\\end{"+env+"}" in lines[k])
        label = LABEL.search(line)[1]
        number, page = loc["labels"][label]
        passage=passages[bisect_right(starts,i)-1]
        assert passage["pdf_page_start"] <= page <= passage["pdf_page_end"], (page, label)
        assert j <= passage["source_line_end"]
        content="".join(lines[i-1:j])
        results.append(dict(id=doc+"-result-"+number,paper=doc,part=passage["part"],
                            kind="theorem" if env=="mainthm" else env, number=number,
                            heading=short or "",label=label,pdf_page=page,source_line=i,
                            source_line_end=j,source_tex_path=SOURCES[doc]+".tex",
                            source_pdf_path=SOURCES[doc]+".pdf",source_tex_sha256=loc["tex_sha256"],
                            section_id=passage["section_id"], passage_id=passage["id"],
                            statement_tex=content, status="Statement in a research draft. Read the proof and hypotheses in context."))
    for rows in (passages,sections,results):
        assert len(rows)==len({r["id"] for r in rows})
    return sections,passages,results


def load_data(mapping=None):
    if mapping is None:
        mapping = json.loads(MAP.read_text(encoding="utf-8"))
    return {d:read_doc(d, mapping[d]) for d in SOURCES}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aux",nargs=2,metavar=("MAIN_DIR","COMPANION_DIR"),type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    if args.aux:
        mapping={d:from_aux(d,folder) for d,folder in zip(SOURCES,args.aux)}
        load_data(mapping)
        MAP.write_text(formatted(mapping),encoding="utf-8")
    docs=load_data()
    rows=[r for _,_,rs in docs.values() for r in rs]
    for d,(s,p,t) in docs.items():
        print(d, len(s), "sections,", len(p), "passages,",len(t),"statements")
    if args.check:
        assert RESULTS.read_text(encoding="utf-8")==formatted(rows)
    else:
        RESULTS.write_text(formatted(rows),encoding="utf-8")

