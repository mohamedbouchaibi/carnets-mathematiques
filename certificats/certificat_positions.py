#!/usr/bin/env python3
"""Matrix-unit certificate for d=4,5,6; uses integer bit masks only."""
from itertools import permutations, product, combinations, combinations_with_replacement
from collections import defaultdict
from math import comb
import json

def evaluation_rows(words,d):
    # A nonzero entry comes from a binary directed path of length d.
    rows=defaultdict(int)
    for col,w in enumerate(words):
        b=1<<col
        for path in product(range(2),repeat=d+1):
            a=[0]*d
            for j,i in enumerate(w):a[i]=2*path[j]+path[j+1]
            rows[tuple(a)+(path[0],path[-1])]|=b
    return list(set(rows.values()))

def check(d):
    words=list(permutations(range(d)));m=len(words);full=(1<<m)-1
    rows=evaluation_rows(words,d)
    by_word=[[] for _ in words]
    for row in rows:
        s=row
        while s:
            b=s&-s;s-=b;by_word[b.bit_length()-1].append(row)
    for candidates in by_word:candidates.sort(key=int.bit_count)
    P=list(combinations(range(d),3))
    allowed=[[sum(1<<j for j,w in enumerate(words) if w.index(i) in p) for p in P] for i in range(d)]
    seen=set();nonempty=0;total=0;max_size=0
    for pattern in combinations_with_replacement(range(len(P)),d):
        total+=1;s=full
        for i,j in enumerate(pattern):s&=allowed[i][j]
        if not s:continue
        nonempty+=1
        if s in seen:continue
        seen.add(s);max_size=max(max_size,s.bit_count())
        # A single matrix-unit evaluation isolates each eliminated monomial.
        active=s
        while active:
            rest=active;eliminated=0
            while rest:
                b=rest&-rest;rest-=b
                if any(row&active==b for row in by_word[b.bit_length()-1]):
                    active^=b;eliminated+=1
            assert eliminated,(d,pattern,active)
    out=(total,nonempty,len(seen),max_size)
    print(d,out,flush=True)
    return out

results={d:check(d) for d in (4,5,6)}
assert results=={4:(35,31,25,9),5:(2002,1702,1079,13),6:(177100,144430,72495,36)}
print('All position certificates passed.',flush=True)

# The concrete restricted identity, checked independently of the support search.
def sgn(p):return (-1)**sum(x>y for i,x in enumerate(p) for y in p[i+1:])
S=list(permutations(range(3)))
def words_for(w):
 return {tuple(x for j in range(3) for x in (p[j],3+q[j],6+r[j])):sgn(p)*sgn(q)*sgn(r)*w[q[1]] for p,q,r in product(S,repeat=3) if w[q[1]]}
def evaluate(words,units):
 out=defaultdict(int)
 for w,c in words.items():
  a=[units[i] for i in w]
  if all(a[i][1]==a[i+1][0] for i in range(len(w)-1)):out[(a[0][0],a[-1][1])]+=c
 return {k:v for k,v in out.items() if v}
units=list(product(range(2),repeat=2))
for w in ((1,0,-1),(0,1,-1)):
 words=words_for(w);assert len(words)==144
 for a,c,b in product(combinations(units,3),combinations(units,3),product(units,repeat=3)):
  assert evaluate(words,a+b+c)=={},(w,a,b,c)
print('2048 alternating matrix-unit checks for F_w passed.',flush=True)
a=((1,1),(2,2),(0,1));b=((1,2),(1,0),(2,1));c=((2,2),(1,0),(0,1))
assert evaluate(words_for((1,0,-1)),a+b+c)=={(1,1):1,(0,0):-1}
# Exact ranks for the specific polynomial F_(1,0,-1).
from sympy import Matrix

def cutrank(items):
 rows=sorted({p for p,q,c in items});cols=sorted({q for p,q,c in items});ri={v:i for i,v in enumerate(rows)};ci={v:i for i,v in enumerate(cols)}
 mat=[[0]*len(cols) for _ in rows]
 for p,q,c in items:mat[ri[p]][ci[q]]=c
 return Matrix(mat).rank()
words=words_for((1,0,-1))
ranks=[cutrank([(w[:j],w[j:],c) for w,c in words.items()]) for j in range(1,9)]
assert ranks==[3,9,27,27,27,27,9,3]
letter=[sum(cutrank(items) for j in range(9) if (items:=[(w[:j],w[j+1:],c) for w,c in words.items() if w[j]==i])) for i in range(9)]
assert letter==[28,28,28,24,6,24,28,28,28],letter
print('Exact cut ranks:',ranks,'total',sum(ranks),flush=True)
print('Exact letter-rank totals:',letter,flush=True)

# The 72-term exceptional identity, over the integers before reduction mod 3.
S2=list(permutations(range(2)))
G={ (2+tau[0],5+rho[0],alpha[0],2+tau[1],5+rho[1],alpha[1],2+tau[2],5+rho[2]): sgn(alpha)*sgn(tau)*sgn(rho)
    for alpha,tau,rho in product(S2,S,S) }
assert len(G)==72
for x,b,c in product(combinations(units,2),combinations(units,3),combinations(units,3)):
 assert all(v%3==0 for v in evaluate(G,x+b+c).values())
assert evaluate(G,((0,0),(0,1))+((0,0),(0,1),(1,0))*2)=={(0,1):-3}
assert evaluate(G,((2,2),(0,1))+((1,2),(1,0),(2,1))+((2,2),(1,0),(0,1)))=={(1,1):-1}
print('96 exceptional alternating checks and both witnesses passed.',flush=True)
