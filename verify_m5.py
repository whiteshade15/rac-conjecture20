# Exact check [P]: L=3, m=5 (not a power of two). Non-binary S reaches alpha = 3/7; every binary S (5 cube vertices) has alpha <= 1/3.
# alpha(S) = max a such that a*q in "q-dominated hull": for all q in {±1}^3 exists y in conv(S) with q_i*y_i >= a.
# Lower bound certificate: explicit lambda (rational) per q.  Upper bound certificate: u with sign(u)=q, |u|_1=1, max_j <u,s_j> <= bound.
import itertools
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
Q=list(itertools.product([-1,1],repeat=3))
def lam_float(S,q):
    m=len(S); c=[0]*m+[-1]
    A=[[-q[i]*S[j][i] for j in range(m)]+[1] for i in range(3)]
    r=linprog(c,A_ub=A,b_ub=[0]*3,A_eq=[[1]*m+[0]],b_eq=[1],bounds=[(0,None)]*m+[(None,None)],method='highs')
    return r.x[:m], r.x[-1], -r.ineqlin.marginals
def lower_exact(S):
    worst=None
    for q in Q:
        lam,_,_=lam_float(S,q); lam=[F(float(x)).limit_denominator(1000) for x in lam]
        s=sum(lam); lam=[x/s for x in lam]
        assert all(x>=0 for x in lam) and sum(lam)==1
        t=min(q[i]*sum(lam[j]*S[j][i] for j in range(len(S))) for i in range(3))
        worst=t if worst is None else min(worst,t)
    return worst
def upper_exact(S):
    best=None
    for q in Q:
        _,_,mu=lam_float(S,q); mu=[F(float(x)).limit_denominator(1000) for x in mu]
        s=sum(mu); mu=[x/s for x in mu]; assert all(x>=0 for x in mu)
        b=max(sum(mu[i]*q[i]*s_[i] for i in range(3)) for s_ in S)   # t_q <= b by weak duality
        best=b if best is None else min(best,b)
    return best
S=[(1,1,0),(1,-1,1),(-1,1,-1),(0,-1,-1),(-1,0,1)]
S=[tuple(F(x) for x in s) for s in S]
lo=lower_exact(S); print('non-binary S: alpha >=',lo); assert lo==F(3,7)
ub=max(upper_exact([tuple(F(x) for x in s) for s in B]) for B in itertools.combinations(Q,5))
print('all 56 binary 5-subsets: alpha <=',ub); assert ub==F(1,3)
print('OK: 3/7 > 1/3')
