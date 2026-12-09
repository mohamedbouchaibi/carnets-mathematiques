#!/usr/bin/env python3
"""Controle entier des quatre familles de matrices du chapitre 20."""
from itertools import product
from fractions import Fraction as F
from collections import Counter

E = tuple(tuple(sign * int(i == j) for i in range(3)) for j in range(3) for sign in (-1, 1))
T = tuple(product((-1, 1), repeat=3))
V = ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))

def tr(A):
    return tuple(zip(*A))

def mv(A, v):
    return tuple(sum(x*y for x,y in zip(row,v)) for row in A)

def det(A):
    a,b,c=A
    return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])

def invariants(A, k):
    # X = sqrt(k) A. Use trace, sum of principal minors, determinant of X^T X.
    cols=tr(A)
    G=tuple(tuple(k*sum(x*y for x,y in zip(u,v)) for v in cols) for u in cols)
    t=sum(G[i][i] for i in range(3))
    h=sum(G[i][i]*G[j][j]-G[i][j]**2 for i in range(3) for j in range(i+1,3))
    d=det(G)
    return (3 if d else 2 if h else 1, t, h, d)

# T -> T: columns are signed axes; B -> B is transpose.
C=Counter()
for cols in product(E, repeat=3):
    A=tr(cols)
    assert all(mv(tr(A),v) in T for v in T)
    C[invariants(A,F(1))]+=1
assert C=={(1,3,0,0):24,(2,3,2,0):144,(3,3,3,1):48}
print('T->T, B->B:', sorted(C.items()))

# T -> B: X = A/sqrt(3) for a sign matrix A.
C=Counter()
for rows in product(T, repeat=3):
    assert all(mv(rows,e) in T for e in E)
    assert all(mv(tr(rows),e) in T for e in E)
    C[invariants(rows,F(1,3))]+=1
assert C=={(1,3,0,0):32,(2,3,F(16,9),0):288,(3,3,F(8,3),F(16,27)):192}
print('T->B:', sorted(C.items()))

# B -> T: X = sqrt(3)/4 A, where A = sum_i v_i h_i^T.
C=Counter(); seen=set()
for images in product(E, repeat=4):
    if any(sum(v[i] for v in images) for i in range(3)):
        continue
    A=tuple(tuple(sum(v[i]*h[j] for v,h in zip(images,V)) for j in range(3)) for i in range(3))
    assert A not in seen
    seen.add(A)
    assert all(mv(A,h)==tuple(4*x for x in v) for h,v in zip(V,images))
    assert all(mv(tr(A),h) in [tuple(4*x for x in v) for v in E] for h in V)
    C[invariants(A,F(3,16))]+=1
assert C=={(1,3,0,0):18,(2,3,F(9,4),0):72}
print('B->T:', sorted(C.items()))
print('All 1034 real transports verified exactly.')
