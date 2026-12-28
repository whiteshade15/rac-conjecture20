import sys, itertools, numpy as np
from scipy.optimize import linprog
def alpha(S):
    S=np.array(S,float); m,L=S.shape; best=9
    for q in itertools.product([-1,1],repeat=L):
        q=np.array(q); c=np.zeros(m+1); c[-1]=-1
        A=np.hstack([-(S*q).T, np.ones((L,1))])
        r=linprog(c,A_ub=A,b_ub=np.zeros(L),A_eq=[list(np.ones(m))+[0]],b_eq=[1],bounds=[(0,None)]*m+[(None,None)],method='highs')
        best=min(best,r.x[-1])
    return best
def lin(G):
    G=np.array(G); k=len(G)
    return [1-2*((np.array(c)@G)%2) for c in itertools.product([0,1],repeat=k)]
if __name__=="__main__":
    H74=[[1,0,0,0,0,1,1],[0,1,0,0,1,0,1],[0,0,1,0,1,1,0],[0,0,0,1,1,1,1]]
    print('hamming74',alpha(lin(H74)))
    print('[6,3,3]',alpha(lin([[1,0,0,0,1,1],[0,1,0,1,0,1],[0,0,1,1,1,0]])))
    print('[6,4,2]',alpha(lin([[1,0,0,0,1,1],[0,1,0,0,1,0],[0,0,1,0,0,1],[0,0,0,1,1,1]])))
    print('[6,4] short ham',alpha(lin([r[:6] for r in H74])))
