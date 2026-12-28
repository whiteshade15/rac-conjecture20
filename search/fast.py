# Fast SLP: one block LP per evaluation. usage: fast.py L m seed seconds [init.npy]
import sys, itertools, time, numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, coo_matrix
L=int(sys.argv[1]); m=int(sys.argv[2]); seed=int(sys.argv[3]); T=float(sys.argv[4]); init=sys.argv[5] if len(sys.argv)>5 else None
rng=np.random.default_rng(seed)
Q=np.array(list(itertools.product([-1,1],repeat=L))); nq=len(Q)
nv=nq*(m+1)
# rows: for each q,i:  -q_i * sum_j lam_qj S_ji + t_q <= 0 ; eq: sum_j lam_qj = 1
rows=np.repeat(np.arange(nq*L),m+1)
cols=(np.repeat(np.arange(nq),L*(m+1))*(m+1)+np.tile(np.arange(m+1),nq*L))
Aeq=csr_matrix((np.ones(nq*m),(np.repeat(np.arange(nq),m),(np.repeat(np.arange(nq),m)*(m+1)+np.tile(np.arange(m),nq)))),shape=(nq,nv))
c=np.zeros(nv); c[m::m+1]=-1
bounds=[(0,None)]*m+[(None,None)]; bounds=bounds*nq
def evalS(S):
    # block for q: L x (m+1): [-(S*q).T , 1]
    blk=np.concatenate([-(S[None,:,:]*Q[:,None,:]).transpose(0,2,1), np.ones((nq,L,1))],axis=2)  # nq,L,m+1
    A=csr_matrix((blk.ravel(),(rows,cols)),shape=(nq*L,nv))
    r=linprog(c,A_ub=A,b_ub=np.zeros(nq*L),A_eq=Aeq,b_eq=np.ones(nq),bounds=bounds,method='highs')
    x=r.x.reshape(nq,m+1); mu=-r.ineqlin.marginals.reshape(nq,L)
    ts=x[:,m]; G=x[:,:m,None]*(mu*Q)[:,None,:]
    return ts,G
def climb(S,iters=300):
    ts,G=evalS(S); f=ts.min(); rho=0.3
    for it in range(iters):
        n2=m*L+1; cc=np.zeros(n2); cc[-1]=-1
        act=np.where(ts<f+2*rho+0.05)[0]
        A=np.hstack([-G[act].reshape(len(act),m*L), np.ones((len(act),1))])
        lo=np.maximum(-rho,-1-S.ravel()); hi=np.minimum(rho,1-S.ravel())
        r=linprog(cc,A_ub=A,b_ub=ts[act],bounds=list(zip(lo,hi))+[(None,None)],method='highs')
        if r.x is None: break
        S2=S+r.x[:-1].reshape(m,L); ts2,G2=evalS(S2); f2=ts2.min()
        if f2>f+1e-11: S,ts,G,f=S2,ts2,G2,f2; rho=min(0.5,rho*1.5)
        else: rho*=0.5
        if rho<1e-7: break
    return S,f
best=-1; Sb=None; t0=time.time(); rs=0; vals=[]
S0=np.load(init) if init else None
while time.time()-t0<T:
    u=rng.random()
    if Sb is not None and u<0.4: S=np.clip(Sb+rng.normal(0,rng.choice([0.03,0.1,0.3]),Sb.shape)*(rng.random(Sb.shape)<rng.choice([0.1,0.5,1])),-1,1)
    elif S0 is not None and u<0.7: S=np.clip(S0*rng.choice([1,1,1,1,0,0.5],size=S0.shape)+rng.normal(0,0.1,S0.shape),-1,1)
    elif u<0.85: S=rng.uniform(-1,1,(m,L))
    else: S=np.sign(rng.uniform(-1,1,(m,L)))*rng.choice([1,1,1,0.5,0],size=(m,L))
    try: S,f=climb(S)
    except Exception as e: print('err',e); continue
    rs+=1; vals.append(round(f,5))
    if f>best+1e-8: best=f; Sb=S; print('rs',rs,round(time.time()-t0),'alpha',round(f,7),flush=True); np.save(f'fast_{L}_{m}_s{seed}.npy',S)
print('BEST',L,m,best,'restarts',rs,sorted(vals)[-6:])
