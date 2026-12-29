"""Model the exposed-atom labelling argument on arbitrary raw cuts in shared grammars."""
from collections import Counter
from functools import lru_cache
from random import Random
from check import shapes,randshape

rng=Random(7)
counts=Counter()

def random_term(n):
    if n==1:
        return rng.choice(['0','x','y'])
    if n==2 or rng.random()<.5:
        return 's'+random_term(n-1)+')'
    k=rng.randrange(1,n-1)
    return '+'+random_term(k)+random_term(n-k-1)+')'

def formula(shape):
    it=iter(shape)
    def visit():
        a=int(next(it))
        if not a:
            return '='+random_term(rng.randrange(1,6))+random_term(rng.randrange(1,6))+')'
        if a==1:
            return rng.choice('nuu')+visit()+')'
        return 'b'+visit()+visit()+')'
    return visit()

def raw(w):
    stack=[]
    mates={}
    for i,t in enumerate(w):
        if t=='x' or t=='y' or t=='0': continue
        if t==')':
            if stack: mates[stack.pop()]=i
        else: stack.append(i)
    return stack,mates

class Grammar:
    def __init__(self):
        self.cut={}
        self.labels={}
        self.rep={}
        self.cache={}
    def split(self,w):
        if w not in self.cut:
            self.cut[w]=rng.randrange(1,len(w))
        return self.cut[w]
    def row(self,w,initial):
        key=(w,initial)
        if key in self.cache:
            counts['cache hits']+=1
            return self.cache[key]
        counts['raw rows']+=1
        if (w,not initial) in self.cache: counts['dual-state rows']+=1
        if len(w)==1:
            exposed=0 if w=='=' or w=='u' and not initial else None
            tags=['waiting' if exposed is not None else 'prefix' if w=='u' else None]
        else:
            k=self.split(w)
            A,b=self.row(w[:k],initial)
            B,c=self.row(w[k:],initial and all(t=='u' for t in w[:k]))
            if c is not None:c+=k
            tags=A+B
            unmatched,mates=raw(w)
            if b is None:
                exposed=c
            elif b in unmatched:
                exposed=b
                if c is not None:
                    counts['dummy assignments']+=1
                    tags[c]='dummy'
            else:
                assert b in mates and mates[b]>=k
                tag=len(self.labels)
                self.labels[tag]=w[b:mates[b]+1]
                self.rep.setdefault(self.labels[tag],tag)
                tags[b]=tag
                exposed=c
        assert tags.count('waiting')==int(exposed is not None)
        self.cache[key]=(tags,exposed)
        return tags,exposed
    def check(self,w):
        tags,b=self.row(w,True)
        assert b is None
        stack,mates=raw(w)
        assert not stack
        initial=True
        visible_end=-1
        for i,t in enumerate(w):
            if t=='u' and initial:
                assert tags[i]=='prefix'
                continue
            initial=False
            if t not in '=u':continue
            text=w[i:mates[i]+1]
            tag=tags[i]
            if tag!='dummy':assert self.labels[tag]==text
            if i>visible_end:
                counts['visible atoms']+=1
                assert tag!='dummy'
                assert self.rep[self.labels[tag]]==self.rep[text]
                visible_end=mates[i]
            else:
                counts['hidden atoms']+=1
        counts['outputs']+=1

if __name__=='__main__':
    for ix in range(2300):
        g=Grammar()
        x=formula(randshape(rng.randrange(1,12)))
        y=formula(randshape(rng.randrange(1,12)))
        # Add one output under a new universal parent and another reused inside
        # a negation. All outputs share the same grammar dictionary.
        for w in [x,'n'+x+')','b'+x+y+')','u'+'b'+y+x+'))','b'+x+x+')']:
            g.check(w)
        assert len(g.labels)<=len(g.cache)
        counts['issued labels']+=len(g.labels)
        counts['representatives']+=len(g.rep)
    for k,v in sorted(counts.items()):print('%-28s%9d'%(k,v))
