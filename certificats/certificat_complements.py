#!/usr/bin/env python3
"""Certificats exacts: couplages de rang trois, rangs de coupure en F3."""
from itertools import product, permutations
from collections import defaultdict, Counter
from fractions import Fraction as Q
import json

# a+b sqrt(2), ordered via rational comparisons.
def plus(x,y): return (x[0]+y[0],x[1]+y[1])
def mul(x,y): return (x[0]*y[0]+2*x[1]*y[1],x[0]*y[1]+x[1]*y[0])
def inv(x):
 a,b=x; n=a*a-2*b*b; assert n
 return (a/n,-b/n)
def ge(x):
 a,b=x
 if a>=0 and b>=0:return True
 if a<0 and b<=0:return False
 if a>=0:return a*a>=2*b*b
 return 2*b*b>=a*a
zero=(Q(0),Q(0)); one=(Q(1),Q(0))
d=[one,(Q(3),Q(2)),(Q(4),Q(3))]
N={(1,1):(1,0,4),(1,2):(0,4,3),(2,2):(1,3,6)}
def mult(i,j,k):return int(k==max(i,j)) if min(i,j)==0 else N[tuple(sorted((i,j)))][k]
def P(i,j,k):return mul((Q(mult(i,j,k)),Q(0)),mul(d[k],inv(mul(d[i],d[j]))))
def sumq(xs):
 r=zero
 for x in xs:r=plus(r,x)
 return r
# Each nonzero cell: (l,m,n,a,b) represents a+b sqrt(2).
DATA = {'111': [[0, 0, 1, '577', '-408'], [0, 2, 1, '-560', '396'], [2, 0, 1, '-560', '396'], [2, 2, 1, '832', '-588'], [2, 2, 2, '-288', '204']], '112': [[0, 1, 2, '-280', '198'], [0, 2, 2, '297', '-210'], [2, 1, 0, '-280', '198'], [2, 1, 2, '552', '-390'], [2, 2, 1, '-144', '102'], [2, 2, 2, '-144', '102']], '121': [[1, 1, 0, '-280', '198'], [1, 1, 2, '416', '-294'], [1, 2, 2, '-144', '102'], [2, 1, 2, '-144', '102'], [2, 2, 1, '-144', '102'], [2, 2, 2, '297', '-210']], '122': [[1, 0, 1, '-140', '99'], [1, 1, 2, '-72', '51'], [1, 2, 1, '276', '-195'], [1, 2, 2, '-72', '51'], [2, 0, 1, '297/2', '-105'], [2, 1, 0, '297/2', '-105'], [2, 1, 2, '-72', '51'], [2, 2, 1, '-72', '51'], [2, 2, 2, '-144', '102']], '211': [[1, 0, 2, '-280', '198'], [1, 2, 0, '-280', '198'], [1, 2, 2, '552', '-390'], [2, 0, 2, '297', '-210'], [2, 2, 1, '-144', '102'], [2, 2, 2, '-144', '102']], '212': [[1, 1, 1, '119/2', '-42'], [1, 1, 2, '153/2', '-54'], [1, 2, 1, '153/2', '-54'], [1, 2, 2, '-441/2', '156'], [2, 1, 1, '153/2', '-54'], [2, 1, 2, '-441/2', '156'], [2, 2, 0, '297/2', '-105'], [2, 2, 2, '9/2', '-3']], '221': [[0, 1, 1, '-140', '99'], [0, 2, 1, '297/2', '-105'], [1, 1, 2, '-72', '51'], [1, 2, 0, '297/2', '-105'], [1, 2, 2, '-72', '51'], [2, 1, 1, '276', '-195'], [2, 1, 2, '-72', '51'], [2, 2, 1, '-72', '51'], [2, 2, 2, '-144', '102']], '222': [[0, 0, 2, '577/4', '-102'], [0, 1, 2, '297/4', '-105/2'], [0, 2, 2, '-210', '297/2'], [1, 0, 2, '297/4', '-105/2'], [1, 1, 2, '153/4', '-27'], [1, 2, 1, '-72', '51'], [1, 2, 2, '-36', '51/2'], [2, 0, 2, '-210', '297/2'], [2, 1, 1, '-72', '51'], [2, 1, 2, '-36', '51/2'], [2, 2, 0, '-210', '297/2'], [2, 2, 1, '-36', '51/2'], [2, 2, 2, '552', '-390']]}
assert len(DATA)==8
for i,j,k in product((1,2),repeat=3):
 rows=DATA[''.join(map(str,(i,j,k)))]; vals={}
 for l,m,n,a,b in rows:
  assert (l,m,n) not in vals
  vals[l,m,n]=(Q(a),Q(b));assert ge(vals[l,m,n])
 f=lambda l,m,n:vals.get((l,m,n),zero)
 for a,b in product(range(3),repeat=2):
  assert sumq(f(a,m,b) for m in range(3))==mul(P(i,j,a),P(a,k,b))
  assert sumq(f(l,a,b) for l in range(3))==mul(P(j,k,a),P(i,a,b))
  assert sumq(f(a,b,n) for n in range(3))==mul(P(i,j,a),P(j,k,b))
print('Eight rank-three couplings: all 216 marginal equalities passed.',flush=True)
open('couplages_rang3.json','w').write(json.dumps(DATA,indent=2)+'\n')

S=list(permutations(range(3))); S2=list(permutations(range(2)))
def sgn(p):return (-1)**sum(x>y for i,x in enumerate(p) for y in p[i+1:])
triples=list(product(S,repeat=3))
words=[tuple(x for j in range(3) for x in (p[j],3+q[j],6+r[j])) for p,q,r in triples]
# Sparse exact elimination of rows modulo 3.
def rank3(items):
 rows=defaultdict(dict); cols={}
 for p,q,c in items:
  if c%3:
   if q not in cols:cols[q]=len(cols)
   rows[p][cols[q]]=c%3
 piv={}
 for row in rows.values():
  row=dict(row)
  while row:
   j=min(row); v=row[j]
   if j not in piv:
    piv[j]={k:x*v%3 for k,x in row.items()};break
   for k,x in piv[j].items():
    z=(row.get(k,0)-v*x)%3
    if z:row[k]=z
    elif k in row:del row[k]
 return len(piv)
def cuts(poly,d):return [rank3((w[:j],w[j:],c) for w,c in poly.items()) for j in range(1,d)]
def letters(poly,d):
 return [sum(rank3((w[:j],w[j+1:],c) for w,c in poly.items() if w[j]==i) for j in range(d)) for i in range(d)]
G={(2+t[0],5+r[0],a[0],2+t[1],5+r[1],a[1],2+t[2],5+r[2]):sgn(a)*sgn(t)*sgn(r) for a,t,r in product(S2,S,S)}
assert cuts(G,8)==[3,9,18,18,18,9,3]
print('Degree-eight cut ranks:',cuts(G,8),flush=True)
# Same basis as mineurs.py: 3 coordinates A first, 2 C last, 1 weight B middle.
basis=[[sgn(p)*sgn(q)*sgn(r)*int(p[0]==i) for p,q,r in triples] for i in range(3)]+[[sgn(p)*sgn(q)*sgn(r)*int(r[2]==i) for p,q,r in triples] for i in range(2)]+[[sgn(p)*sgn(q)*sgn(r)*(1,0,-1)[q[1]] for p,q,r in triples]]
counts=Counter(); cutmin=999; minima=[]; records=[]
for t in product(range(3),repeat=6):
 if next((x for x in t if x),0)!=1:continue
 coeff=[sum(x*v[j] for x,v in zip(t,basis))%3 for j in range(216)]
 poly={w:c for w,c in zip(words,coeff) if c};assert poly
 r=cuts(poly,9); L=letters(poly,9); m=max(L)
 counts[m]+=1;cutmin=min(cutmin,sum(r));records.append([t,r,L,len(poly)])
 if m==18:
  assert len(poly)==72 and (len({w[0] for w in poly})==1 or len({w[-1] for w in poly})==1)
  minima.append(t)
assert counts=={18:6,27:12,28:58,30:18,32:144,36:108,42:18}
assert cutmin==79 and len(records)==364
print('Projective enumeration:',dict(sorted(counts.items())),'minimum cut sum',cutmin,flush=True)
open('rangs_projectifs.json','w').write(json.dumps({'degree8':cuts(G,8),'points':records},indent=2)+'\n')
