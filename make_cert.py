# Build an exact rational certificate from a float solution: S (32 points in [-1,1]^7) and, for each q, convex weights lambda_q.
import sys, itertools, json, numpy as np
from fractions import Fraction as F
from scipy.optimize import linprog
S=np.load(sys.argv[1]); m,L=S.shape; D=int(sys.argv[2]) if len(sys.argv)>2 else 1000
Sr=[[max(F(-1),min(F(1),F(round(float(x)*D),D))) for x in row] for row in S]
Sf=np.array([[float(x) for x in r] for r in Sr])
cert={'S':[[str(x) for x in r] for r in Sr],'lam':{}}; worst=None
for q in itertools.product([-1,1],repeat=L):
    c=np.zeros(m+1); c[-1]=-1
    A=np.hstack([-(Sf*np.array(q)).T, np.ones((L,1))])
    r=linprog(c,A_ub=A,b_ub=np.zeros(L),A_eq=[list(np.ones(m))+[0]],b_eq=[1],bounds=[(0,None)]*m+[(None,None)],method='highs')
    lam=[F(float(x)).limit_denominator(10**6) if x>1e-12 else F(0) for x in r.x[:m]]; s=sum(lam); lam=[x/s for x in lam]
    t=min(q[i]*sum(lam[j]*Sr[j][i] for j in range(m)) for i in range(L))
    worst=t if worst is None else min(worst,t)
    cert['lam'][''.join('+' if z>0 else '-' for z in q)]=[str(x) for x in lam]
cert['alpha_lower_bound']=str(worst); print('exact alpha >=',worst,float(worst))
json.dump(cert,open('certificate_7_32.json','w'))
