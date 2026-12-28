# exact alpha bounds from rationalised LP primal/dual solutions (reviewer's code)
import itertools
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
def tq_lp(P,q):
    m,L=P.shape
    c=np.zeros(m+1);c[-1]=-1
    Aub=np.hstack([-(P*q).T,np.ones((L,1))])
    r=linprog(c,A_ub=Aub,b_ub=np.zeros(L),A_eq=[[1]*m+[0]],b_eq=[1],bounds=[(0,None)]*m+[(None,None)],method='highs')
    return -r.fun, r.x[:m], -r.ineqlin.marginals   # u = duals of the L inequalities (>=0, sum 1)
def rat(v,den):
    w=[F(float(x)).limit_denominator(den) if x>1e-9 else F(0) for x in v]; s=sum(w); return [x/s for x in w]
def exact_bounds(S,den=10000):
    """S list of tuples of Fractions. returns (lo,hi,qhi,uhi): lo<=alpha(S)<=hi proved exactly."""
    L=len(S[0]); P=np.array([[float(x) for x in p] for p in S])
    lo=None; hi=None; arg=None
    for q in itertools.product([1,-1],repeat=L):
        t,lam,u=tq_lp(P,np.array(q))
        w=rat(lam,den); y=[sum(w[j]*S[j][i] for j in range(len(S))) for i in range(L)]
        l=min(q[i]*y[i] for i in range(L))            # primal: t_q >= l
        uu=rat(u,den); h=max(sum(uu[i]*q[i]*s[i] for i in range(L)) for s in S)   # weak duality: t_q <= h
        assert l<=h
        lo=l if lo is None else min(lo,l)
        if hi is None or h<hi: hi=h; arg=(q,uu)
    return lo,hi,arg
if __name__=='__main__':
    S=[(1,1,0),(1,-1,1),(-1,1,-1),(0,-1,-1),(-1,0,1)]
    S=[tuple(F(x) for x in p) for p in S]
    print('L=3 nonbinary: lo,hi =',exact_bounds(S))
    V=[tuple(F(x) for x in p) for p in itertools.product([1,-1],repeat=3)]
    best=None;cnt=0
    for C in itertools.combinations(V,5):
        lo,hi,arg=exact_bounds(list(C)); cnt+=1
        assert lo==hi, (C,lo,hi)
        best=hi if best is None else max(best,hi)
    print('L=3 binary, all',cnt,'5-subsets of vertices: every alpha exact (lo==hi); max alpha =',best)
    # also <=5 points incl. smaller sets
    b2=max(exact_bounds(list(C))[1] for k in range(1,5) for C in itertools.combinations(V,k))
    print('max upper bound over binary sets of size 1..4:',b2)
