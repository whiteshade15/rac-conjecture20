# best binary S (|S|=m vertices of {±1}^L): max alpha s.t. every q has y in conv(S) with q_i y_i >= alpha.  MILP via HiGHS.
import sys, itertools, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
L=int(sys.argv[1]); m=int(sys.argv[2]); tl=float(sys.argv[3]) if len(sys.argv)>3 else 600
Q=np.array(list(itertools.product([-1,1],repeat=L))); n=len(Q)
nv=n+n*n+1  # z, lam[q,a], alpha
A=lil_matrix((1+n+n*L+n*n,nv)); lo=[];hi=[]; r=0
A[r,:n]=1; lo.append(m); hi.append(m); r+=1
for q in range(n):
    A[r,n+q*n:n+(q+1)*n]=1; lo.append(1); hi.append(1); r+=1
for q in range(n):
    for i in range(L):
        for a in range(n): A[r,n+q*n+a]=Q[q,i]*Q[a,i]
        A[r,nv-1]=-1; lo.append(0); hi.append(np.inf); r+=1
for q in range(n):
    for a in range(n):
        A[r,a]=1; A[r,n+q*n+a]=-1; lo.append(0); hi.append(np.inf); r+=1
c=np.zeros(nv); c[-1]=-1
lb=np.zeros(nv); ub=np.ones(nv); lb[-1]=-1; lb[n-1]=1  # all-ones vertex in S wlog (flip symmetry)
integ=np.zeros(nv); integ[:n]=1
res=milp(c,constraints=LinearConstraint(A.tocsr(),lo,hi),bounds=Bounds(lb,ub),integrality=integ,options={'time_limit':tl,'disp':True})
print(L,m,'status',res.status,res.message,'alpha',-res.fun,'dual bound',-res.mip_dual_bound if hasattr(res,'mip_dual_bound') else None)
print([''.join('1' if x>0 else '0' for x in Q[a]) for a in range(n) if res.x[a]>0.5])
