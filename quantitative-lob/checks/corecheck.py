from pathlib import Path
import re
from itertools import product
s=Path('quantitative-lob.tex').read_text()
s=s[s.index(r'\section{How much paper'):s.index(r'\section{Putting a bound inside')]
table=s[s.index(r'&\text{written record}'):s.index('&&88')]
records=[]
for line in table.splitlines():
    if line[:1] not in '12345' or '&' not in line: continue
    i,w,c=line.split('&')
    fixed=w.replace(r'\mathtt','').replace(r'\to','→').replace(r'\mid','|').replace(r'\,','').translate(str.maketrans('','','{} '))
    size=int(c[:2])
    assert len(fixed)==size,(i,size,fixed)
    records.append(fixed)
assert sum(map(len,records))==88
defs={}
forms=[]
def expand(w):
    if 'u' not in w:
        return w
    left,right=w.split('u',1)
    d=right.index('0')
    n=int(right[d+1:d+d+1],2)
    assert n.bit_length()==d
    return left+defs[n]+expand(right[d+d+1:])
for j,w in enumerate(records):
    if w[0]=='d':
        key,data=w[1:-1].split(':')
        d=key.index('0')-1
        n=int(key[-d:],2)
        assert key=='u'+('1'*d)+'0'+bin(n)[2:]
        assert n not in defs
        expanded=defs[n]=expand(data)
    else:
        expanded=expand(w[1:-1])
        forms.append(expanded)
    print(j+1,len(w),w,'=>',len(expanded),expanded)
def imp(a,b):return '(→'+a+b+')'
def neg(a):return '(¬'+a+')'
A='(=00)';B='(=0(S0))';P=imp(A,A);Q=imp(P,P)
assert forms==[P,imp(P,Q),Q]
assert len(Q)==29
assert len('a'+Q+'|')==31
for i in range(6):
    Ai=A
    for _ in range(2**i):Ai=neg(neg(Ai))
    T=imp(Ai,imp(B,A))
    assert len(T)==24+6*2**i
    print('i',i,'negations',T.count('¬'),'characters',len(T))
i=29
print('i 29 negations',2**(i+1),'characters',24+6*2**i)
E='+x+yx))'
D=E.replace('x','S0)')
assert E[4]=='x' and D[6:9]=='S0)' and len(E)==7 and len(D)==11
print('term tokens',E,D)
chars=tuple('()→¬=0SABv+u1dc') # use A,B as digit characters
width=4
def blocks(w):return ''.join(f'{chars.index(x):04b}' for x in w)
def value(w):return int('1'+blocks(w),2)
def ctx(w):
    b=blocks(w)
    return ''.join('(A' if x=='0' else '(B' for x in b[::-1]),')'*len(b)
def numeral(w):
    a,b=ctx(w)
    return a+'(B0)'+b
def evalnum(w):
    if w=='0':return 0
    assert w[0]=='(' and w[-1]==')'
    return 2*evalnum(w[2:-1])+(w[1]=='B')
for w in (A,B,P,Q,imp(P,Q)):
    assert len(numeral(w))==4+3*width*len(w)
    assert evalnum(numeral(w))==value(w)
    for j in range(len(w)+1):
        u,v=w[:j],w[j:]
        a,b=ctx(u);c,d=ctx(v)
        assert (c+a,b+d)==ctx(w)
        assert numeral(w)==c+numeral(u)+d
        assert numeral(numeral(w))==numeral(c+a+'(B0)'+b+d)
print('Append law and quote pieces verified at every split of A, B, P, Q and P→Q, for a sample fixed block alphabet.')
