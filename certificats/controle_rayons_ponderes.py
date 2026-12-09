"""Exact checks of the local examples in chapter 21 (Python 3, SymPy)."""
import sympy as S
from itertools import product
R = S.Rational
I = S.I
sq = S.sqrt
E = S.eye(3)

def clean(x):
    return S.simplify(S.expand_complex(x))

def sm(M):
    return M.applyfunc(clean)

def proj(x):
    return sm(x*x.H)

def equal(A,B):
    assert sm(A-B) == S.zeros(*A.shape)

def prob(x,y):
    return clean((x.H*y)[0]*S.conjugate((x.H*y)[0]))

def normal(a):
    b=a/(3*a-1); c=1/(3*a); d=1/(3*(1-a))
    # Three phases on each circle; two isolated points.
    om=-R(1,2)+I*sq(3)/2
    phases=[1,om,sm(S.Matrix([[om**2]]))[0]]
    L=[S.Matrix([sq(a),0,t*sq(1-a)]) for t in phases]
    L += [S.Matrix([0,sq(b),sg*sq(1-b)]) for sg in (1,-1)]
    Q=[S.Matrix([sq(c),t*sq(1-c),0]) for t in phases]
    Q += [S.Matrix([0,sq(1-d),sg*I*sq(d)]) for sg in (1,-1)]
    wl=[c/3]*3+[(1-c)/2]*2
    wr=[a/3]*3+[(1-a)/2]*2
    for rays,weights in ((L,wl),(Q,wr)):
        equal(sum((w*proj(y) for w,y in zip(weights,rays)),S.zeros(3)),E/3)
        assert S.Matrix.hstack(*(S.Matrix(9,1,list(proj(y))) for y in rays)).rank()==5
        assert all(prob(x,y)!=0 for x,y in product(rays,rays))
    assert all(prob(x,y)==R(1,3) for x,y in product(L,Q))
    J=S.Matrix([[0,0,0],[0,0,-I],[0,I,0]])
    Hs=[S.diag(1/c,0,0)]+[S.diag(0,0,1/(2*d))+sg*J/(4*sq(d*(1-d))) for sg in (1,-1)]
    for j,H in enumerate(Hs):
        vals=[clean((y.H*H*y)[0]) for y in Q]
        assert vals==[[1,1,1,0,0],[0,0,0,1,0],[0,0,0,0,1]][j]
        assert clean(S.trace(H)/3)==[a,(1-a)/2,(1-a)/2][j]
    X=S.Matrix([[1,0,0],[0,1,0],[sq((1-a)/a),sq((1-b)/b),0]])
    equal(X*X,X)
    assert sm(X.H*X).charpoly().as_expr().expand()==(S.Symbol('lambda')*(S.Symbol('lambda')-1)*(S.Symbol('lambda')-2)).expand()
    assert all(clean((X*x).norm()**2)==1 for x in L)
    for y in Q:
        z=X.H*y
        assert clean(abs(z[0])**2)==c and clean(abs(z[1])**2)==1-c and clean(z[2])==0

for a in [R(5,9),R(3,5),R(7,11),R(13,20)]:
    normal(a)
print('4 normal configurations: means, ranks, all 100 cross overlaps, probes, idempotents verified.')

def tetra(A):
    C=R(3,2)-A; B=1-A; D=1-C
    rays=[S.Matrix([sg/sq(2*A),0,sq(D/A)]) for sg in (1,-1)]
    rays += [S.Matrix([0,sg/sq(2*C),-sq(B/C)]) for sg in (1,-1)]
    left=[S.Matrix([i*I,j*I,1])/sq(3) for i,j in product((1,-1),repeat=2)]
    weights=[A,A,C,C]
    equal(sum((w*proj(x) for x,w in zip(rays,weights)),S.zeros(3)),E)
    equal(sum((proj(x) for x in left),S.zeros(3)),4*E/3)
    assert all(prob(x,y)==R(1,3) for x,y in product(rays,left))
    for i in range(4):
        for j in range(i):
            assert prob(rays[i],rays[j])==((1-weights[i])*(1-weights[j]))/(weights[i]*weights[j])
    return rays,weights

r,weights=tetra(R(4,5)); r2,weights2=tetra(R(7,8)); y,z=r[0],r[2]
F=S.Matrix.hstack(sq(2*weights2[0])*y,sq(2*weights2[2])*z,S.zeros(3,1))
for a,b in zip(r2,[y,-y,z,-z]): equal(F*a,b)
assert F.rank()==2
assert clean(S.trace(F*F.H))==3
L=S.Symbol('lambda')
assert S.simplify((F*F.H).charpoly(L).as_expr()-L*(L**2-3*L+4*weights2[0]*weights2[2]*(1-prob(y,z))))==0
print('Two nonuniform tetrahedra: weights, Gram matrices, unbiased rays and rank-two transport verified.')

def v2(x):
    if not x:return float('inf')
    n,d=map(abs,S.fraction(S.Rational(x))); n=int(n); d=int(d)
    def v(n): return (n&-n).bit_length()-1
    return v(n)-v(d)
count=0
for den in range(2,150):
    for num in range(den//2+1, (2*den+2)//3):
        a=R(num,den)
        if not (R(1,2)<a<R(2,3)):continue
        c=1/(3*a); h=(1-a)/2; k=(1-c)/2
        assert not (v2(a)<v2(h) and v2(c)<v2(k))
        count+=1
print(f'{count} rational parameter checks of the incompatibility of the two minimal circle masses.')
