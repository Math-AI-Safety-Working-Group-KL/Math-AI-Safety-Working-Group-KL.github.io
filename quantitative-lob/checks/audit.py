from itertools import product
from collections import Counter
from functools import lru_cache
from dataclasses import dataclass
from math import ceil, log2
from random import Random
import sys
rng = Random(123)
stats = Counter()
LABELS='xyz'
arity = {'+':2,'a':1,'b':1}
def sub(E,T):
    return E.replace('x',T)
def make(E,T):
    return '+'+E+T+')'
def parse(E):
    rows = {}
    def go(p,dep,addr):
        sy=E[p]
        q=p+1
        if sy in arity:
            for i in range(arity[sy]):
                q=go(q,dep+1,addr+(i,))
            assert E[q]==')'
            q+=1
        rows[addr] = (p,q)
        return q
    assert go(0,0,())==len(E)
    return rows
def groups(pieces,S,interval):
    return [(a,b) for a,b in pieces if interval[0]<=a<b<=interval[1]]
def partitions(n):
    height=ceil(log2(n))
    slots={}
    def go(a,b):
        if b-a==1:
            return
        c=(a+b)//2
        slots[a,b]=c
        go(a,c)
        go(c,b)
    go(0,n)
    @lru_cache(None)
    def parts(p,q):
        if p==q:
            return []
        def rec(a,b):
            if q<=a or p>=b: return []
            if (p<a and b<q) or b-a==1:
                return [(a,b)]
            c=slots[a,b]
            return rec(a,c)+rec(c,b)
        ret=rec(0,n)
        assert len(ret)<=2*height+4
        return ret
    return height,parts
def outside(E,S):
    taboo=set(LABELS)-S
    ret={}
    for p in range(len(E)+1):
        left=max((i+1 for i,e in enumerate(E[:p]) if e in taboo),default=0)
        right=min((i for i,e in enumerate(E[p:],start=p) if e in taboo),default=len(E))
        ret[p]=(left,right)
    return ret
def check(E,T):
    D=sub(E,T)
    u=len(T);L=u-1;m=T.count('x');S=set(T)&set(LABELS);s=len(S)
    pairs=[(p,p+L*E[:p].count('x')) for p in range(len(E)+1)]
    f=dict(pairs)
    stats['word pairs']+=1
    if not L:
        assert len(E)==len(D)
        return
    if not m:
        for p,q0 in pairs:
            for q in range(len(D)+1):
                if q<p or (q-p)%L: continue
                k=(q-p)//L
                if all(D[:q].count(y)-E[:p].count(y)==k*(T.count(y)-(y=='x')) for y in LABELS):
                    assert q==q0
                    stats['x absent, exact cut']+=1
        return
    r=2**int(log2(m))
    V=parse(E)
    W=parse(D)
    # term node occurrence map
    for a,(p,t) in V.items():
        assert (f[p],f[t])==W[a]
    # exclude added internal nodes and nothing else
    for a,(q,w) in W.items():
        inside = any((w2-q2)==u and 'x' in D[q2:w2] for q2,w2 in (W[a[:i]] for i in range(len(a))))
        assert inside==(a not in V)
    H,part=partitions(len(D))
    d=2*H+4
    def cls(X,terms):
        enough=[(a,b) for a,b in terms.values() if len(set(X[a:b])&set(LABELS))>=s]
        return [(a,b) for a,b in enough if sum((a<=c<e<=b) for c,e in enough)==1]
    n=len(cls(T,parse(T)))
    assert n>0
    clusters=cls(D,W)
    @lru_cache(None)
    def A(p,q):
        count=0
        for a,b in part(p,q):
            contained=[(u,v) for u,v in W.values() if a<=u<v<=b]
            sG=max((len(set(D[u:v])&set(LABELS)) for u,v in contained),default=0)
            assert sG<=s
            count+= (sG==s)*sum((a<=u<v<=b) for u,v in clusters)
        exact=sum((p<=u<v<=q) for u,v in clusters)
        assert 0<=exact-count<=d
        return exact,count
    src=outside(E,S)
    dst=outside(D,S)
    passcuts=set()
    for p in range(len(E)+1):
        p0,p1=src[p]
        for z,q in pairs:
            if q<p or (q-p)%L: continue
            k=(q-p)//L
            if any(D[:q].count(y)-E[:p].count(y)!=k*(T.count(y)-(y=='x')) for y in LABELS):
                continue
            stats['prefix pass']+=1
            ell=k-E[:z].count('x')
            assert z-p==ell*L
            assert E[:z].count('x')-E[:p].count('x')==ell*(m-1)
            assert q-f[p]==ell*m*L
            q0,q1=dst[q]
            assert (f[p0],f[p1])==(q0,q1)
            C=(q1-q0-p1+p0)//L
            K=(q-q0-p+p0)//L
            assert C==E[p0:p1].count('x')
            assert K==ell+E[p0:z].count('x')
            if not 0<=K<=C: continue
            stats['local pass']+=1
            eI,cI=A(q0,q)
            eJ,cJ=A(q0,q1)
            assert eI==n*E[p0:z].count('x')
            assert eJ==n*C
            if abs(K*cJ-C*cI)>d*C: continue
            assert abs(ell)<=2*d
            stats['all tests pass']+=1
            passcuts.add((p,q))
    assert all(pair in passcuts for pair in pairs)
    for a,b in product(V,V):
        if len(a)!=len(b): continue
        p,t=V[a]
        q,w=W[b]
        if (p,q) not in passcuts or (t,w) not in passcuts: continue
        stats['guard passes']+=1
        if a==b: continue
        stats['false guard']+=1
        assert t-p<=2*d*L and w-q<=4*d*r*L
        assert abs((W[a][1]-W[a][0])-(w-q))==m*abs(t-p-(V[b][1]-V[b][0]))
        for j in range(len(a)):
            if a[:j]!=b[:j]: break
            c=a[:j]
            P=V[c][1]-V[c][0];Q=W[c][1]-W[c][0]
            assert P>L and Q>r*L
            assert 2*(t-p)<=P or 2*(w-q)<=Q

if __name__=='__main__':
    c='x'
    source=make(make('x','z'),make('x','x'))
    term=make(make('x','y'),make('x','y'))
    test=make(make('ax)','bx)'),'x')
    for E,T in [(source,term),(test,make('x','x')),('a'*32+'x'+')'*32,'ax)')]:
        print(E,T,sub(E,T))
        check(E,T)
    def closure(x):
        return set(x)|{a+E+')' for a in 'ab' for E in x}|{make(*p) for p in product(x,x)}
    U=closure(set(LABELS+'0'))
    V=closure(U)
    print(len(U),len(V))
    for E,T in product(sorted(V),sorted(U)):
        check(E,T)
    for E,T in product(sorted(U),sorted(V)):
        check(E,T)
    for _ in range(15000):
        E=rng.choice(sorted(V))
        T=rng.choice(sorted(V))
        check(E,T)
    def B(k):
        if k==1: return 'x'
        return make(B(k//2),B(k-k//2))
    check('a'*128+B(64)+')'*128,'ax)')
    print(stats)
