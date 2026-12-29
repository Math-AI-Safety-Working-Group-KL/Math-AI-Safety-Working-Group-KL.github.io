"""Small finite tests for the examples and recurrences in fields.tex.

This is independent of the LaTeX model, and tests no global formalization or
complexity result. Run with python check.py.
"""
from collections import Counter
from itertools import product
from functools import lru_cache
from random import Random
from dataclasses import dataclass
from typing import NamedTuple

rnd = Random(20261228)
counts = Counter()
# Logical leaf (terms implicit), unary, binary
OPS = ['f','niuv','bdg']
ARITY = {o:i for i,os in enumerate(OPS) for o in os}
CONST = {'u':0, 'v':1, 'd':0, 'g':1}

@lru_cache(None)
def shapes(n):
    if n == 1:
        return ('0',)
    ans = ['1'+s for s in shapes(n-1)]
    for k in range(1,n-1):
        ans.extend('2'+s+t for s in shapes(k) for t in shapes(n-1-k))
    return tuple(ans)

@lru_cache(None)
def brackets(n):
    if n==1: return (None,)
    return tuple((k,L,R) for k in range(1,n) for L in brackets(k) for R in brackets(n-k))

def randshape(n):
    if n==1: return '0'
    if n==2 or rnd.random()<0.4: return '1'+randshape(n-1)
    k=rnd.randrange(1,n-1)
    return '2'+randshape(k)+randshape(n-1-k)

def randbrackets(n):
    if n==1: return None
    k=rnd.randrange(1,n)
    return (k,randbrackets(k),randbrackets(n-k))

def tests():
    # Every unary/binary tree shape, every grammar split at unit boundaries.
    for n in range(1,8):
        for s in shapes(n):
            for g in brackets(n):
                for _ in range(2 if n==7 else 7):
                    yield ''.join(rnd.choice(OPS[int(t)]) for t in s),g
    # Random larger instances, with ordinary implications more frequent.
    for _ in range(1800):
        n=rnd.randrange(8,60)
        yield ''.join(rnd.choice(['f','nnniuv','bbbbbdg'][int(t)]) for t in randshape(n)), randbrackets(n)

def op(o,u=0,v=0):
    if o in CONST: return CONST[o]
    if o=='f': return 0
    if o=='n': return 1-u
    if o=='i': return u
    if o=='b': return int(u<=v)
    raise AssertionError()

class Step(NamedTuple):
    kind: str
    root: int
    left: int=-1

@dataclass
class Fragment:
    lo: int
    hi: int
    P: list
    Q: list

class Tree:
    def __init__(self,word):
        self.w=word
        n=len(word)
        self.n=n
        self.arity=[ARITY[o] for o in word]
        self.children=[[] for _ in word]
        self.enter=[0]*n # binary right child
        self.end=[0]*n # unit offset just after the subtree
        self.opens=[0]*n # raw position of opening or leaf
        self.closes=[0]*n # raw position of close or leaf
        self.raw=[]
        def visit(i):
            self.opens[i]=len(self.raw)
            self.raw.append(('(' if self.arity[i] else '*',i))
            j=i+1
            for k in range(self.arity[i]):
                self.children[i].append(j)
                self.enter[j]=int(k>0)
                j=visit(j)
            if self.arity[i]:
                self.raw.append((')',i))
            self.closes[i]=len(self.raw)-1
            self.end[i]=j
            return j
        assert visit(0)==n
        self.opens.append(len(self.raw))
        self.guards=[] # stage and order, identified also by raw-token position
        self.bits={i:0 for i in range(n) if not self.arity[i]}
        self.labels=[rnd.randrange(2) if a==1 else -1 for a in self.arity]

    def direct(self,x,y):
        # Directly read a fragment, independently of concatenation laws.
        P=[];Q=[];i=x
        while i<y and self.end[i]<=y:
            Q.insert(0,i)
            i=self.end[i]
        while i<y:
            assert self.arity[i] and self.end[i]>y
            if self.arity[i]==1:
                P.append(Step('N',i))
                i+=1
            elif self.end[i+1]>y:
                P.append(Step('B',i))
                i+=1
            else:
                P.append(Step('A',i,i+1))
                i=self.end[i+1]
        return Fragment(x,y,P,Q)

    def printed(self,root=0,override=None,mode='value',active=(0,0)):
        # Evaluate the whole marked tree, applying active guard bits by the
        # position at which they were installed. Equal-root later guards win.
        def in_range(k): return active[0]<=k<active[1]
        updates={}
        for r,pos,layer,c in self.guards:
            if mode=='value' or in_range(pos):
                updates[r]=c if mode!='left' else 1-c
        if override:
            updates[override[0]]=override[1]
        def visit(i):
            if i in updates: return updates[i]
            args=[visit(j) for j in self.children[i]]
            if mode=='value': return op(self.w[i],*args)
            if mode=='left' and in_range(self.opens[i]) and (self.w[i] in CONST or not self.arity[i]):
                return 1
            return int(any(args))
        return visit(root)

    def Pinfo(self,P):
        d=0
        for k,(kind,r,l) in enumerate(P):
            if self.w[r] in CONST: return (d,k,CONST[self.w[r]])
            if kind=='A' and not self.bits[l]: return (d,k,1)
            if kind=='B': d+=1
        return None
    def Qinfo(self,Q):
        return next((i for i,t in enumerate(Q) if self.bits[t]),None)

    def summary(self,P):
        pm=self.Pinfo(P)
        if pm is None:return None
        d,k,bit=pm
        return d,bit,sum(self.w[s.root]=='n' for s in P[:k])%2

    def calculated(self,P,Q,pm,qm):
        ell=len(Q)-1
        assert ell==sum(s.kind=='B' for s in P)
        assert pm==self.Pinfo(P) and qm==self.Qinfo(Q)
        if pm is not None and (qm is None or pm[0]<=qm):
            j,end,start=pm
            counts['P wins']+=1
            counts['ties won by P']+=int(j==qm)
        elif qm is None or qm==ell:
            j,end,start=ell,len(P),int(qm==ell)
            counts['bottom']+=1
        else:
            j,start=qm,1
            end=[k for k,s in enumerate(P) if s.kind=='B'][j]
            counts['Q wins above bottom']+=1
        neg=sum(self.w[s.root]=='n' for s in P[:end])
        return start^(j%2)^(neg%2)

    def join(self,X,Y):
        P,Q=X.P,Y.Q
        p=sum(s.kind=='B' for s in P)
        q=len(Q)
        if not P or not Q:
            counts['no fill']+=1
            return Fragment(X.lo,Y.hi,P+Y.P,Q+X.Q)
        pm,qm=self.Pinfo(P),self.Qinfo(Q)
        oldX,oldY=self.summary(X.P),self.summary(Y.P)
        revX,revY=self.Qinfo(X.Q),self.Qinfo(Y.Q)
        if q<=p:
            a=p-q
            k=[j for j,s in enumerate(P) if s.kind=='B'][a]
            selected=P[k]
            fillP,fillQ=P[k+1:],Q
            T=selected.root+1
            assert self.end[T]==(Y.P[0].root if Y.P else Y.hi)
            block=pm is not None and pm[0]<=a
            mark=(self.opens[P[0].root], self.opens[X.hi])
            suppressed=(T,0) if fillP else None
            printed=self.printed(mode='left',active=mark,override=suppressed)
            assert block==printed
            if not block and pm is not None:
                pm=(pm[0]-a-1,pm[1]-k-1,pm[2])
            if fillP:
                position=self.opens[self.end[T]]-1
                assert self.closes[T]==position
                layer='R'
                counts['2 nonempty']+=1
            else:
                position=self.opens[Y.lo]
                assert T==Y.lo and len(Q)==1
                layer='extra L'
                counts['2 reuse']+=1
            result=Fragment(X.lo,Y.hi,P[:k]+[Step('A',selected.root,T)]+Y.P,X.Q)
            counts['blocked left']+=block
        else:
            d=q-p-1
            fillP,fillQ=P,Q[d:]
            T=P[0].root
            block=qm is not None and qm<d
            mark=(self.opens[Y.lo],self.opens[Y.P[0].root if Y.P else Y.hi])
            printed=self.printed(mode='right',active=mark,override=(T,0))
            assert block==printed
            if not block and qm is not None:
                qm-=d
            position=self.opens[T]
            layer='L'
            result=Fragment(X.lo,Y.hi,Y.P,Q[:d]+[T]+X.Q)
            counts['3 complete']+=1
            counts['blocked right']+=block
        assert X.lo<=T<self.end[T]<=Y.hi
        assert not any(r==T and (l==layer or layer!='extra L') for r,_,l,_ in self.guards)
        before=self.printed()
        if block:
            assert before==self.printed(override=(T,0))==self.printed(override=(T,1))
        else:
            bit=self.calculated(fillP,fillQ,pm,qm)
            assert bit==self.printed(T)
            assert before==self.printed(override=(T,bit))
        # For later joins, set this completion to an arbitrary bit, even
        # where that violates the implication needed for this single step.
        actual=rnd.randrange(2)
        self.guards.append((T,position,layer,actual))
        self.bits[T]=actual
        if q<=p:
            prev=sum(self.w[s.root]=='n' for s in P[:k])%2
            if block: nxt=oldX
            elif not actual: nxt=a,1,prev
            elif oldY is not None: nxt=(a+oldY[0],oldY[1],oldY[2]^prev)
            else: nxt=None
            assert self.summary(result.P)==nxt
            assert self.Qinfo(result.Q)==revX
        else:
            if block: nxt=revY
            elif actual: nxt=d
            elif revX is not None: nxt=d+1+revX
            else: nxt=None
            assert self.Qinfo(result.Q)==nxt
            assert self.summary(result.P)==oldY
        counts['first mark updates']+=1
        return result

    def grammar_test(self,g):
        def visit(x,y,g):
            if g is None:
                assert y==x+1
                return self.direct(x,y)
            k,L,R=g
            X=visit(x,x+k,L)
            Y=visit(x+k,y,R)
            Z=self.join(X,Y)
            assert Z==self.direct(x,y)
            assert all(q in self.bits for q in Z.Q)
            assert all(r.left in self.bits for r in Z.P if r.kind=='A')
            self.direction(x,x+k,y)
            return Z
        final=visit(0,self.n,g)
        assert not final.P and final.Q==[0]
        assert self.printed()==self.bits[0]

    def prepare_heights(self):
        self.L=[0]
        self.R=[0]
        for i,a in enumerate(self.arity):
            closers=self.opens[i+1]-self.opens[i]-1
            self.L.append(self.L[-1]+a-1)
            self.R.append(self.R[-1]+self.enter[i]+int(a==1)-closers)
        assert self.L[-1]==-1 and self.R[-1]==0
        def visit(i,l,r):
            assert self.L[i]==l and self.R[i]+self.enter[i]==r
            for k,j in enumerate(self.children[i]):
                visit(j,l+int(k==0 and self.arity[i]==2),r+int(k>0 or self.arity[i]==1))
        visit(0,0,0)

    def direction(self,x,m,y):
        for name in [0,1]:
            U=next((i for i in range(x,m) if self.labels[i]==name and self.end[i]>m),None)
            V=next((i for i in range(m,y) if self.labels[i]==name and self.end[i]>y),None)
            W=next((i for i in range(x,y) if self.labels[i]==name and self.end[i]>y),None)
            for R,H in enumerate((self.L,self.R)):
                counts['directional decisions']+=1
                def first(i,base): return None if i is None else H[i]+R*self.enter[i]-H[base]
                f=first(U,x)
                rhs=min(H[m:y+1])-H[x]
                survives=U is not None and (f<rhs if R else f<=rhs)
                if survives: ans=f
                elif V is not None: ans=H[m]-H[x]+first(V,m)
                else: ans=None
                assert ans==first(W,x)
                assert survives==(W is not None and W<m)

    def mark_test(self):
        # Arbitrary cuts in the raw text, even at closers.
        for _ in range(4):
            n=len(self.raw)
            if n<2: return
            x,m,y=sorted(rnd.sample(range(n+1),3))
            name=rnd.randrange(2)
            def visit(i):
                k,j=self.opens[i],self.closes[i]
                block=x<=k<m and self.labels[i]==name
                after_open=k==y-1
                after_close=j==y-1
                child=any(visit(c) for c in self.children[i])
                return after_close or (not block and (after_open or child))
            assert (not visit(0))==any(x<=self.opens[i]<m and y<=self.closes[i] and self.labels[i]==name for i in range(self.n))
            counts['raw mark decisions']+=1

def spellings():
    imp=lambda x,y:(not x) or y
    for p,c,u in product((False,True),repeat=3):
        L=imp(not(p and c),not imp(not p,not u))
        R=imp(imp(u,p),p and c)
        assert L==R==(c if p else u)
    for p,q,m,v in product((False,True),repeat=4):
        B=lambda p,v:not imp(not p,not v)
        assert imp(not B(p,imp(not q,v)),m)==(m or (not p and (q or v)))

if __name__=='__main__':
    spellings()
    for word,g in tests():
        tree=Tree(word)
        tree.prepare_heights()
        tree.grammar_test(g)
        tree.mark_test()
        counts['inputs']+=1
    for k,v in sorted(counts.items()):
        print('%-28s%9d'%(k,v))
