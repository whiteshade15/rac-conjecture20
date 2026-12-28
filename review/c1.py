import json,itertools
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
d=json.load(open('/mnt/project-files/rac-worstcase/certificate_7_32.json'))
S=[tuple(F(x) for x in p) for p in d['S']]
assert len(S)==32 and len(set(S))==32 and all(len(p)==7 for p in S)
assert all(-1<=x<=1 for p in S for x in p)
print('distinct points',len(set(S)),'nonbinary coords',sum(1 for p in S for x in p if abs(x)!=1))
lam=d['lam']; assert len(lam)==128
allq=set(''.join(t) for t in itertools.product('+-',repeat=7)); assert set(lam)==allq
for conv in ('fwd','rev'):
    mn=None;ok=True
    for qs,w in lam.items():
        w=[F(x) for x in w]; assert len(w)==32
        if any(x<0 for x in w) or sum(w)!=1: ok=False;break
        q=[1 if ch=='+' else -1 for ch in qs]
        if conv=='rev': q=q[::-1]
        y=[sum(w[j]*S[j][i] for j in range(32)) for i in range(7)]
        t=min(q[i]*y[i] for i in range(7))
        mn=t if mn is None else min(mn,t)
    print(conv,'weights ok',ok,'min_q min_i q_i y_i =',mn,float(mn),'>=27/50:',mn>=F(27,50))
print('claimed lower bound',F(d['alpha_lower_bound']),float(F(d['alpha_lower_bound'])))
# float LP
A=np.array([[float(x) for x in p] for p in S])
def tq(P,q):
    m=len(P)
    # vars lam, t ; max t ; q_i sum lam P_i >= t
    c=np.zeros(m+1);c[-1]=-1
    Aub=np.hstack([-(P*q).T,np.ones((P.shape[1],1))])
    r=linprog(c,A_ub=Aub,b_ub=np.zeros(P.shape[1]),A_eq=[[1]*m+[0]],b_eq=[1],bounds=[(0,None)]*m+[(None,None)],method='highs')
    return -r.fun
vals=[tq(A,np.array(q)) for q in itertools.product([-1,1],repeat=7)]
print('LP alpha',min(vals),'max t_q',max(vals))
