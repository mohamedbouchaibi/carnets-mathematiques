"""Exact certificates for the interleaved evaluation matrix."""
from itertools import permutations, product
from collections import defaultdict
import numpy as np
from sympy import Matrix
from sympy.polys.matrices import DomainMatrix
import json
S=list(permutations(range(3)))
triples=list(product(S,repeat=3))
words=[tuple(x for j in range(3) for x in (p[j],3+q[j],6+r[j])) for p,q,r in triples]
def sgn(p):return (-1)**sum(x>y for i,x in enumerate(p) for y in p[i+1:])
rows=defaultdict(list)
for col,w in enumerate(words):
    for path in product(range(2),repeat=10):
        a=[0]*9
        for j,i in enumerate(w):a[i]=2*path[j]+path[j+1]
        rows[tuple(a)+(path[0],path[-1])].append(col)
keys=sorted(rows)
assert len(keys)==26768
E=np.zeros((len(keys),216),dtype=np.int64)
for i,k in enumerate(keys):E[i,rows[k]]=1
v=np.array([[sgn(p)*sgn(q)*sgn(r)*w[q[1]] for p,q,r in triples] for w in [(1,0,-1),(0,1,-1)]],dtype=np.int64).T
assert not (E@v).any()
B=np.array([[sgn(p)*sgn(q)*sgn(r)*int(p[0]==i) for p,q,r in triples] for i in range(3)]+[[sgn(p)*sgn(q)*sgn(r)*int(r[2]==i) for p,q,r in triples] for i in range(2)]+[list(v[:,0])],dtype=np.int64).T
assert not ((E@B)%3).any()
def pivots(A,p):
    # First nonzero pivot, returning original row and column indices.
    A=A.copy()%p; ids=np.arange(len(A));r=0;cs=[]
    for j in range(A.shape[1]):
        cand=np.flatnonzero(A[r:,j])
        if not len(cand):continue
        h=r+int(cand[0]);A[[r,h]]=A[[h,r]];ids[[r,h]]=ids[[h,r]]
        A[r,j:]=A[r,j:]*pow(int(A[r,j]),-1,p)%p
        for start in range(r+1,len(A),2048):
            end=min(start+2048,len(A)); block=A[start:end,j:]
            block[:]=(block-block[:,0:1]*A[r:r+1,j:])%p
        cs.append(j);r+=1
        if r==len(A):break
    return list(map(int,ids[:r])),cs

def det(A):return int(DomainMatrix.from_Matrix(Matrix(A.tolist())).det())
assert len(pivots(v.T,2)[0])==2
assert len(pivots(B.T,3)[0])==6
# Select a single representative of each distinct row, in row order.
seen=set();idx=[]
for i,k in enumerate(keys):
    s=tuple(rows[k])
    if s not in seen:seen.add(s);idx.append(i)
print('Distinct nonzero rows:',len(idx),flush=True)
records={}
for p in (2,3):
    I,J=pivots(E[idx],p); I=[idx[i] for i in I]
    D=det(E[np.ix_(I,J)])
    print(p,len(I),D,flush=True)
    records[str(p)]={'rows':I,'columns':J,'determinant':D}
    assert len(I)==(210 if p==3 else 214)
    assert D%p
open('mineurs.json','w').write(json.dumps(records,indent=2)+'\n')
