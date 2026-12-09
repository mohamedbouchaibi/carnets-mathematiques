#!/usr/bin/env python3
"""Exact fusion certificate. Reconstructs all data from fixed supports."""
from itertools import product, permutations, combinations
from functools import lru_cache, cmp_to_key
from pathlib import Path
import json
from sympy import QQ,Poly,symbols
from sympy.polys.polyclasses import ANP
MOD=[1,-9,13,22,4]; u=ANP([1,0],MOD,QQ)
Z=ANP([],MOD,QQ); O=ANP([1],MOD,QQ)
def K(x):return ANP([QQ(x)],MOD,QQ) if x else Z
def encode(x):return [str(t) for t in x.to_list()]
def decode(x):return ANP([QQ(t) for t in x],MOD,QQ)
def polyval(c,x):
 y=QQ(0)
 for a in c:y=y*x+a
 return y
X=symbols('X');assert Poly(X**4-9*X**3+13*X**2+22*X+4,X,domain=QQ).is_irreducible
lo,hi=QQ(6),QQ(7)
assert polyval(MOD,lo)<0<polyval(MOD,hi)
for p in ([4,-27,26,22],[12,-54,26],[24,-54]):assert polyval(p,lo)>0
for _ in range(100):
 m=(lo+hi)/2
 if polyval(MOD,m)<0:lo=m
 else:hi=m
@lru_cache(None)
def sign(x):
 if not x:return 0
 a,b=lo,hi
 while True:
  l=h=QQ(0)
  for c in x.to_list():
   vals=(l*a,l*b,h*a,h*b);l,h=min(vals)+c,max(vals)+c
  if l>0:return 1
  if h<0:return -1
  m=(a+b)/2
  if polyval(MOD,m)<0:a=m
  else:b=m
def approx(x):return float(polyval(x.to_list(),(lo+hi)/2))
def dot(a,b):return sum((x*y for x,y in zip(a,b)),Z)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def scale(c,a):return tuple(c*x for x in a)
def solve(A,b):
 n=len(A[0]);m=len(A);a=[list(r)+[v] for r,v in zip(A,b)];r=0
 for j in range(n):
  h=next((i for i in range(r,m) if a[i][j]),None)
  if h is None:return None
  a[h],a[r]=a[r],a[h];x=a[r][j];a[r]=[v/x for v in a[r]]
  for i in range(m):
   if i==r or not a[i][j]:continue
   x=a[i][j];a[i]=[v-x*w for v,w in zip(a[i],a[r])]
  r+=1
 if any(any(row) for row in a[r:]):return None
 return tuple(a[i][-1] for i in range(n))
N=[[[0]*4 for _ in range(4)] for _ in range(4)]
for i in range(4):N[0][i][i]=N[i][0][i]=1
for i,j,v in [(1,1,[1,6,5,3]),(1,2,[0,5,1,2]),(1,3,[0,3,2,0]),(2,2,[1,1,4,1]),(2,3,[0,2,1,0]),(3,3,[1,0,0,4])]:N[i][j]=N[j][i]=v
for i,j,k,l in product(range(4),repeat=4):assert sum(N[i][j][a]*N[a][k][l] for a in range(4))==sum(N[j][k][a]*N[i][a][l] for a in range(4))
r=(u*u-K(4)*u-K(2))/(u+K(2));d=[O,r*u,u,K(2)*r+O]
assert all(sign(v)>0 for v in d)
for i,j in product(range(4),repeat=2):assert sum((K(N[i][j][k])*d[k] for k in range(4)),Z)==d[i]*d[j]
P=[[[K(N[i][j][k])*d[k]/(d[i]*d[j]) for k in range(4)] for j in range(4)] for i in range(4)]
def marginals(i,j,k):
 return ([[P[i][j][l]*P[l][k][n] for n in range(4)] for l in range(4)],[[P[j][k][m]*P[i][m][n] for n in range(4)] for m in range(4)],[[P[i][j][l]*P[j][k][m] for m in range(4)] for l in range(4)])
def lp_system(i,j,k):
 A,B,C=marginals(i,j,k);cols=[(l,m,n) for l,m,n in product(range(4),repeat=3) if A[l][n] and B[m][n] and C[l][m]];mat=[];rhs=[]
 for v,W in [(1,A),(0,B),(2,C)]:
  for a,b in product(range(4),repeat=2):
   mat.append([K(int(tuple(x for t,x in enumerate(c) if t!=v)==(a,b))) for c in cols]);rhs.append(W[a][b])
 return cols,mat,rhs
SUPPORTS = {
 '1,1,1': (
  '001 011 021 031 101 110 111 112 113 121 123 131 132 201 '
  '211 212 213 221 222 231 301 311 321 322 332 '
 ),
 '1,1,2': (
  '012 022 032 111 112 113 121 131 210 211 212 213 221 222 '
  '223 231 232 311 312 321 332 '
 ),
 '1,1,3': (
  '013 023 111 112 121 122 211 212 221 310 313 323 '
 ),
 '1,2,1': (
  '110 111 112 113 121 122 123 131 132 211 212 213 221 231 '
  '311 312 321 331 '
 ),
 '1,2,2': (
  '101 111 112 113 121 122 123 131 132 201 210 212 221 222 '
  '223 231 301 311 312 321 331 '
 ),
 '1,2,3': (
  '111 112 121 122 211 212 221 310 313 323 '
 ),
 '1,3,1': (
  '110 111 112 113 121 122 123 211 212 213 221 '
 ),
 '1,3,2': (
  '111 112 113 121 122 123 210 211 212 213 221 '
 ),
 '1,3,3': (
  '101 131 132 201 231 232 '
 ),
 '2,1,1': (
  '102 111 112 113 120 121 122 123 131 132 202 211 212 213 '
  '221 231 302 311 312 321 332 '
 ),
 '2,1,2': (
  '111 113 121 122 123 131 132 211 212 213 220 221 231 311 '
  '312 321 331 332 '
 ),
 '2,1,3': (
  '111 112 121 122 211 212 221 313 320 323 '
 ),
 '2,2,1': (
  '011 021 031 111 112 113 120 121 122 131 211 213 221 222 '
  '223 231 232 311 312 321 332 '
 ),
 '2,2,2': (
  '002 012 022 032 102 111 121 122 123 131 202 211 212 213 '
  '220 222 223 231 232 302 311 321 322 331 332 '
 ),
 '2,2,3': (
  '013 023 111 112 122 211 212 221 222 313 320 323 '
 ),
 '2,3,1': (
  '111 112 113 120 121 122 123 211 212 213 221 '
 ),
 '2,3,3': (
  '102 131 132 202 231 232 '
 ),
 '3,1,1': (
  '103 111 112 121 122 130 133 203 211 212 221 233 '
 ),
 '3,1,2': (
  '111 112 121 122 133 211 212 221 230 233 '
 ),
 '3,1,3': (
  '111 112 121 122 211 212 221 '
 ),
 '3,2,1': (
  '111 112 121 122 130 133 211 212 221 233 '
 ),
 '3,2,2': (
  '103 111 112 121 122 133 203 212 221 222 230 233 '
 ),
 '3,2,3': (
  '111 112 121 122 211 212 221 '
 ),
 '3,3,1': (
  '011 021 311 312 321 322 '
 ),
 '3,3,2': (
  '012 022 311 312 321 322 '
 ),
 '3,3,3': (
  '003 033 303 330 333 '
 ),
}
cert={}; count=0
for ijk in product(range(1,4),repeat=3):
 if ijk==(2,3,2):continue
 cols,mat,rhs=lp_system(*ijk);key=','.join(map(str,ijk))
 support=[tuple(map(int,s)) for s in SUPPORTS[key].split()]
 assert len(set(support))==len(support) and set(support)<=set(cols)
 ids=[cols.index(c) for c in support]
 xs=solve([[row[i] for i in ids] for row in mat],rhs)
 assert xs is not None,ijk
 cert[key]=[[list(c),encode(x)] for c,x in zip(support,xs)]
 entries=dict(zip(support,xs));vals=[entries.get(c,Z) for c in cols]
 assert all(sign(x)>=0 for x in vals)
 assert all(dot(row,vals)==b for row,b in zip(mat,rhs)),ijk
 count+=1
Path(__file__).with_name('couplages_exacts.json').write_text(json.dumps(cert,indent=2)+'\n')
assert count==26
A,B,C=marginals(2,3,2)
gap=sum((A[1][n]+B[1][n]-sum((A[l][n] for l in range(4)),Z) for n in (1,3)),Z)-C[1][1]
assert sign(gap)>0 and gap*d[3]**2*d[2]**2==K(3)*r*u-K(2)*u-O
print('26 exact couplings; positive gap',approx(gap),flush=True)
# Normalized coordinate g1,g2,g3,t. V atoms are pointwise ordered.
b=P[2][3][1];weights=(b,O-b);D=(P[1][2],P[2][2]);assert [P[3][2][i] for i in (1,2)]==list(weights)
E=[tuple(K(int(j==i)) for j in range(4)) for i in range(4)];sumg=add(add(E[0],E[1]),E[2]);t=E[3]
counts={'orders':0,'vertices':0,'cells':0,'forms':0,'nonnegative_gram':0,'other_grams':0,'stationary':0,'singular':0}
quadratic_certificates=[]
counts.update({'negative_part_psd':0,'rank_one_psd':0})
def psd_terms(H):
 """Exact elimination, yielding H=sum c v v^T with c>0."""
 M=[row[:] for row in H];n=len(M);terms=[]
 for i in range(n):
  a=M[i][i]
  if sign(a)<0:return None
  if not a:
   if any(M[i][j] for j in range(i+1,n)):return None
   continue
  v=[Z]*i+[O]+[M[j][i]/a for j in range(i+1,n)]
  terms.append((a,v))
  for j in range(i+1,n):
   for k in range(j,n):
    M[j][k]=M[k][j]=M[j][k]-M[j][i]*M[k][i]/a
 return terms

def check_gram(G,vertices,order,us,c,side):
 counts['forms']+=1;n=len(G);assert all(sign(G[i][i])>=0 for i in range(n))
 if all(sign(v)>=0 for row in G for v in row):counts['nonnegative_gram']+=1;return
 counts['other_grams']+=1
 H=[[G[i][j] if i==j or sign(G[i][j])<0 else Z for j in range(n)] for i in range(n)]
 terms=psd_terms(H);hub=None
 if terms is not None:
  counts['negative_part_psd']+=1;method='negative-part'
 else:
  edges=[(i,j) for i in range(n) for j in range(i+1,n) if sign(G[i][j])<0]
  hub=next(i for i in range(n) if all(i in e for e in edges));assert sign(G[hub][hub])>0
  v=[G[hub][i] if i==hub or sign(G[hub][i])<0 else Z for i in range(n)]
  terms=[(O/G[hub][hub],v)];counts['rank_one_psd']+=1;method='rank-one'
 assert all(sign(a)>0 for a,v in terms)
 S=[[sum((a*v[i]*v[j] for a,v in terms),Z) for j in range(n)] for i in range(n)]
 N=[[G[i][j]-S[i][j] for j in range(n)] for i in range(n)]
 assert all(sign(x)>=0 for row in N for x in row)
 quadratic_certificates.append({'order':list(order),'U_signs':list(us),'V_cut':c,'side':side,'vertices':[[encode(x) for x in v] for v in vertices],'gram':[[encode(x) for x in row] for row in G],'method':method,'hub':hub,'positive_terms':[[encode(a),[encode(x) for x in v]] for a,v in terms],'nonnegative_remainder':[[encode(x) for x in row] for row in N]})
 # Independent stationarity check, retained as a cross-check.
 for j in range(2,min(n,4)+1):
  for T in combinations(range(n),j):
   if all(sign(G[i][h])>=0 for i in T for h in T):continue
   M=[tuple(G[i][h] for h in T)+(-O,) for i in T]+[(O,)*j+(Z,)];sol=solve(M,[Z]*j+[O]);counts['stationary']+=1
   if sol is None:counts['singular']+=1;continue
   assert not (all(sign(x)>0 for x in sol[:-1]) and sign(sol[-1])<0),('negative',T,sol)

for order in permutations(range(4)):
 counts['orders']+=1;aa=[None]*4
 for i,l in enumerate(order):aa[l]=tuple(K(int(j<i)) for j in range(4))
 U=[tuple(sum((D[q][l]*aa[l][j] for l in range(4)),Z) for j in range(4)) for q in range(2)]
 cuts={Z,O};cum=[]
 for q in range(2):
  x=Z;row=[]
  for l in order:x=x+D[q][l];row.append((x,l));cuts.add(x)
  assert x==O;cum.append(row)
 cuts=sorted(cuts,key=cmp_to_key(lambda a,b:sign(a-b)));V=[];vw=[]
 for a,c in zip(cuts,cuts[1:]):
  m=(a+c)/K(2);ls=[next(l for upper,l in cum[q] if sign(upper-m)>0) for q in range(2)]
  V.append(add(scale(weights[0],aa[ls[0]]),scale(weights[1],aa[ls[1]])));vw.append(c-a)
 assert sum(vw,Z)==O
 rows=[sub(a,t) for a in U+V];facets=[E[0],E[1],E[2],t,sub(sumg,t)]
 H=list(dict.fromkeys(facets+rows));points=set()
 for S in combinations(H,3):
  v=solve([sumg,*S],[O,Z,Z,Z])
  if v is not None and all(sign(dot(a,v))>=0 for a in facets):points.add(v)
 counts['vertices']+=len(points);points=sorted(points,key=lambda v:tuple(tuple(encode(x)) for x in v))
 Y0=[[dot(h,v) for h in rows] for v in points];signs=[[sign(y) for y in row] for row in Y0]
 for us in product((0,1),repeat=2):
  for c in range(len(V)+1):
   vs=[0]*c+[1]*(len(V)-c);ss=list(us)+vs
   ids=[j for j,sg in enumerate(signs) if all(z*(1 if s else -1)>=0 for z,s in zip(sg,ss))];Y=[Y0[j] for j in ids];vertices=[points[j] for j in ids]
   if not Y:continue
   counts['cells']+=1
   for side in (0,1):
    coeff=[-weights[i] if us[i]==side else Z for i in range(2)]+[vw[j] if vs[j]==side else Z for j in range(len(V))]
    G=[[sum((a*x*y for a,x,y in zip(coeff,r1,r2)),Z) for r2 in Y] for r1 in Y];check_gram(G,vertices,order,us,c,side)
 print('order',counts['orders'],order,'forms',counts['forms'],flush=True)
print(json.dumps(counts,indent=2),flush=True)
assert len(quadratic_certificates)==20
assert all(counts[k]==v for k,v in {'orders':24,'cells':362,'forms':724,'nonnegative_gram':704,'other_grams':20,'stationary':316,'singular':20,'negative_part_psd':16,'rank_one_psd':4}.items())
Path(__file__).with_name('certificats_quadratiques.json').write_text(json.dumps(quadratic_certificates,indent=2)+'\n')
Path(__file__).with_name('bilan_exact.json').write_text(json.dumps(counts,indent=2)+'\n')
print('All exact checks passed.',flush=True)
