"""Run after latexmk. Page numbers in pdf_page are one-based."""
import fitz  # PyMuPDF
import json
import re
from pathlib import Path

base = Path('quantitative-lob')
src = base.with_suffix('.tex').read_text(encoding='utf-8')
aux = base.with_suffix('.aux').read_text(encoding='utf-8')
labels = {k: (n, p, int(j)) for k, n, p, j in re.findall(
    r'\\newlabel\{([^{}]+)\}\{\{([^{}]*)\}\{(II?)--(\d+)\}', aux)}
pdf = fitz.open(base.with_suffix('.pdf'))
parts = [page for level, title, page in pdf.get_toc() if level == 1 and title.startswith(('How long is a proof', 'Can a human replace'))]
assert len(parts) == 2
starts = dict(zip(('I','II'), parts))
records = []
for m in re.finditer(r'\\begin\{(theorem|proposition|corollary|lemma)\}(.*?)\\end\{\1\}', src, re.S):
    label = re.search(r'\\label\{([^}]+)\}', m[2])
    if not label:
        raise ValueError(m[0][:80])
    key = label[1]
    number, paper, page = labels[key]
    # TeX can insert a label on the page before the visible heading.
    visible = m[1].title() + ' ' + number
    candidates = [j for j in (page, page+1, page-1)
                  if visible in pdf[starts[paper]+j-2].get_text()]
    if not candidates:
        raise ValueError(visible)
    page = candidates[0]
    records.append(dict(paper=paper, kind=m[1], number=number, label=key,
        page=f'{paper}-{page}', pdf_page=starts[paper]+page-1,
        source_line=1+src.count('\n',0,m.start()), statement_tex=m[0]))
data = dict(title='Quantitative Löb bounds and human control', version='1.0.1',
    date='2026-12-28', drafted_by='ChatGPT 6.3 Astra',
    human_understanding_and_curation=['Yash Lodha','Thomas Koberda','Arman Darbinyan'],
    curator_affiliations={'Yash Lodha':'Purdue University','Thomas Koberda':'University of Virginia','Arman Darbinyan':'University of Southampton'},
    source='quantitative-lob.tex', pdf='quantitative-lob.pdf',
    note='One-based line and PDF page numbers. Read statements with the definitions in the paper. No formal verification is claimed.',
    results=records)
Path('theorems.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(len(records),'statements',starts)
