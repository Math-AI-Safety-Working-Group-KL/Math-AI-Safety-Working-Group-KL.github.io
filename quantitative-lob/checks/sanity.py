"""Finite example checks for the delegation, replacement, and receipt sections.
The proofs in the article apply to arbitrary inputs. This script checks notation
and examples in the edited text rather than the theorems."""
from itertools import product
from math import ceil, log2

def index(mask,team,release):
    return 4*mask + 2*team + release

def numeral(num):
    assert num>0
    out="0"
    for bit in format(num,"b"):
        out="(D"+bit+out+")"
    return out

def triples(bits):
    return {bits[n:n+3] for n in range(len(bits)-2)}

assert [index(3,team,rel) for team,rel in [(1,0),(1,1),(0,0)]]==[14,15,12]
assert 50-43==7

alpha,beta,gamma="(=(D0","(D0","(D10)))v"
assert alpha+beta+gamma+")"=="(="+numeral(4)+"v)"
assert ("(="+numeral(7)+"v)").endswith(gamma+")")
assert format(36,"b")[::-1]=="001001"
assert format(index(int("1101111",2),1,1),"b")[::-1]=="111111011"

ecount,icount=0,0
etriples,itriples=set(),set()
for depth in range(11):
    es=[4]
    for _ in range(depth):
        es=[8*e+4*delta for delta in [0,1] for e in es]
    assert len(set(es))==2**depth
    for e in es:
        bits=format(e,"b")[::-1]
        assert bits[0]=="0" and bits[-2:]=="01"
        etriples.update(triples(bits))
        assert "(D0"+numeral(e//2)+")"==numeral(e)
        ecount+=1
for N in range(1,31):
    inds=set()
    for chunks in product("01",repeat=N//3):
        occ="".join("11"+bit for bit in chunks)+"1"*(N%3)
        i=index(int(occ,2),1,1)
        assert 0<=i<2**(N+2)
        inds.add(i)
        bits=format(i,"b")[::-1]
        assert bits[0]=="1" and bits[-2:]=="11"
        itriples.update(triples(bits))
        icount+=1
    assert len(inds)==2**(N//3)
assert all(x.count("1")<=1 for x in etriples)
assert all(x.count("1")>=2 for x in itriples)
assert etriples.isdisjoint(itriples)
print("Examples passed including the schedule delay, handover indices and partial numeral expansion.")
print("Checked",ecount,"service numerals and",icount,"occupancy indices.")
print("Service digit triples",sorted(etriples))
print("Index digit triples  ",sorted(itriples))
checks=0
for C in range(2,1025):
    c=ceil(log2(C))
    for h in range(1,101):
        if h-c>=1:
            assert C*2**(h-c) <= 2**h
            checks+=1
print("Role transition inequality passed for",checks,"admissible examples.")
