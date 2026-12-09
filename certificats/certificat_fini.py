"""Calculs finis exacts pour les exemples matriciels et les orbites sur F2."""
from itertools import product, permutations
from fractions import Fraction as F
import json

def check_chain_matrices():
    mats = list(product(range(3), repeat=4))
    def scalar(a,b): return 0 if a*b == 0 else max(a,b)
    def mul(a,b):
        return tuple(max(scalar(a[2*i+k], b[2*k+j]) for k in range(2))
                     for i in range(2) for j in range(2))
    def perp(a): return tuple(2-a[2*j+i] for i in range(2) for j in range(2))
    def le(a,b): return all(x<=y for x,y in zip(a,b))
    O,I,D,T=(0,0,0,0),(1,0,0,1),(1,2,2,1),(2,2,2,2)
    A={O,I,D,T}
    center=[]
    for a in mats:
        assert mul(a,I)==a==mul(I,a)
        assert perp(perp(a))==a
        if all(mul(a,b)==mul(b,a) for b in mats): center.append(a)
        for b in mats:
            assert (le(mul(a,b),D)) == le(b,perp(a))
            if a in A and b in A:
                assert mul(a,b) in A
                assert perp(mul(perp(b),a)) in A
                assert perp(mul(a,perp(b))) in A
    assert set(center)=={O,I,(2,0,0,2)}
    assert A.intersection(center)=={O,I}
    # Associativity for every triple, with a multiplication table for speed.
    idx={x:i for i,x in enumerate(mats)}
    tab=[[idx[mul(a,b)] for b in mats] for a in mats]
    for a,b,c in product(range(81),repeat=3):
        assert tab[tab[a][b]][c]==tab[a][tab[b][c]]
    print('Centre (chaîne): all 81^3 associativity cases, 81^2 duality cases, center and tail closure passed.',flush=True)

def check_boolean_matrices():
    # Encode subsets of C2 by two bits; group multiplication is xor.
    def scalar(a,b):
        r=0
        for x,y in product(range(2),repeat=2):
            if a>>x&1 and b>>y&1: r |= 1<<(x^y)
        return r
    def mul(a,b):
        return tuple(scalar(a[2*i],b[j])|scalar(a[2*i+1],b[2+j])
                     for i in range(2) for j in range(2))
    def perp(a): return tuple(3^a[2*j+i] for i in range(2) for j in range(2))
    def le(a,b): return all(x&y==x for x,y in zip(a,b))
    mats=list(product(range(4),repeat=4))
    O,I,D,T=(0,0,0,0),(1,0,0,1),(2,3,3,2),(3,3,3,3)
    A={O,I,D,T}; center=[]
    for a in mats:
        assert mul(a,I)==a==mul(I,a)
        assert perp(perp(a))==a
        if all(mul(a,b)==mul(b,a) for b in mats): center.append(a)
        for b in mats:
            assert le(mul(a,b),D)==le(b,perp(a))
            if a in A and b in A:
                assert mul(a,b) in A
                assert perp(mul(perp(b),a)) in A
                assert tuple(x&y for x,y in zip(a,b)) in A
                assert tuple(x|y for x,y in zip(a,b)) in A
        if a in A: assert tuple(3^x for x in a) in A
    assert set(center)=={(s,0,0,s) for s in range(4)}
    assert A.intersection(center)=={O,I}
    print('Centre (variante booléenne): all 256^2 duality cases; exact center and Boolean tail closure passed.',flush=True)
    # 11.3 uses ordinary Boolean 2x2 matrices in two factors.
    def mm(a,b): return tuple(int(any(a[2*i+k] and b[2*k+j] for k in range(2))) for i in range(2) for j in range(2))
    def pp(a): return tuple(1-a[2*j+i] for i in range(2) for j in range(2))
    O,I,D,T=(0,0,0,0),(1,0,0,1),(0,1,1,0),(1,1,1,1)
    FF={O,I,D,T}; AA=set(product(FF,{O,T}))|{(I,I),(D,D)}
    assert len(AA)==10
    for a in AA:
        assert tuple(pp(x) for x in a) in AA
        for b in AA: assert tuple(mm(x,y) for x,y in zip(a,b)) in AA
    B=set(product({O,I},repeat=2))
    assert AA&B=={(O,O),(I,O),(I,I)}
    assert (O,I) not in AA
    print('Centre (dix valeurs finales): ten tail values closed under product/duality; forbidden central residual confirmed.',flush=True)

def finite_field_classification():
    # vectors in F2^2 encoded 0,1,2,3; two bilinear products by four outputs each.
    def span_add(span,v): return span | {x^v for x in span}
    def bil(table,a,b):
        r=0
        for i,j in product(range(2),repeat=2):
            if a>>i&1 and b>>j&1: r ^= table[2*i+j]
        return r
    candidates=[]; invertibles=0
    def visit(cols,span):
        nonlocal invertibles
        if len(cols)<4:
            for v in range(1,16):
                if v not in span: visit(cols+[v],span_add(span,v))
            return
        invertibles+=1
        tables=[tuple(v&3 for v in cols),tuple(v>>2 for v in cols)]
        for g,h in product(range(2),repeat=2):
            for a,b,c in product((1,2),repeat=3):
                if bil(tables[h],bil(tables[g],a,b),c) != bil(tables[g^h],a,bil(tables[h],b,c)):
                    return
        candidates.append(tuple(tables))
    visit([],{0})
    assert invertibles==20160 and len(candidates)==12
    gl2=[(a,b) for a,b in permutations((1,2,3),2)]
    def lin(mat,v): return (mat[0] if v&1 else 0)^(mat[1] if v&2 else 0)
    def transform(t,mat):
        inv={lin(mat,v):v for v in range(4)}
        return tuple(tuple(lin(mat,bil(tt,inv[a],inv[b])) for a,b in product((1,2),repeat=2)) for tt in t)
    representatives=[((1,0,2,0),(0,2,0,1)),((1,0,0,2),(0,2,1,0)),((1,2,2,3),(1,2,3,1))]
    orbits=[{transform(t,mat) for mat in gl2} for t in representatives]
    assert [len(o) for o in orbits]==[6,3,3]
    assert set.union(*orbits)==set(candidates)
    print('Orbites sur F2: all 20,160 invertible matrices tested; 12 solutions; displayed orbits exactly 6,3,3.',flush=True)

def other_checks():
    b,t=F(10,21),F(1,21)
    assert t+2*b==1 and b>4*t
    C=((0,1,1,1),(-1,0,1,-1),(-1,-1,0,1),(-1,1,-1,0))
    for i,j in product(range(4),repeat=2):
        assert C[i][j]==-C[j][i]
        assert sum(C[i][k]*C[j][k] for k in range(4))==(3 if i==j else 0)
    print('Carrés de projections: rational non-unistochastic witness and 4x4 conference identities passed.',flush=True)

if __name__=='__main__':
    check_chain_matrices();check_boolean_matrices();finite_field_classification();other_checks()
