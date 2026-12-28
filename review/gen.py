# Reviewer's own generator. Vertex v in 0..127, bit i of v = 1 means coordinate i is -1 (irrelevant by symmetry).
import itertools, sys
from fractions import Fraction as F
L=7; N=1<<L
def cover_clauses(a, D, tau):
    """a: integer weights (sum = D). alpha(C) >= tau forces, for each q and each permutation of a,
    a codeword c with sum_{i: c_i != q_i} a_i <= D*(1-tau)/2 ; integers => <= floor."""
    assert sum(a)==D
    thr = F(D)*(1-F(tau))/2
    thr = thr.numerator//thr.denominator   # floor (thr>=0)
    out=set()
    for p in set(itertools.permutations(a)):
        ms=[m for m in range(N) if sum(p[i] for i in range(L) if m>>i&1)<=thr]
        for q in range(N):
            out.add(frozenset(q^m for m in ms))
    return out, thr
def all_cover(tau, vecs=((2,1,1,1,1,1,1),(3,3,2,2,1,1,1))):
    cl=set(); info=[]
    for a in vecs:
        c,thr=cover_clauses(a,sum(a),tau); cl|=c; info.append((a,thr,len(c),len(next(iter(c)))))
    # remove subsumed-identical only (keep all)
    return [sorted(v+1 for v in c) for c in cl], info
def atmost_seq(lits, k, top):
    """Sinz sequential counter: sum(lits) <= k. returns clauses, new top."""
    n=len(lits); cls=[]
    s=[[0]*(k+1) for _ in range(n)]
    for i in range(n-1):
        for j in range(1,k+1):
            top+=1; s[i][j]=top
    cls.append([-lits[0], s[0][1]])
    for j in range(2,k+1): cls.append([-s[0][j]])
    for i in range(1,n-1):
        cls.append([-lits[i], s[i][1]]); cls.append([-s[i-1][1], s[i][1]])
        for j in range(2,k+1):
            cls.append([-lits[i], -s[i-1][j-1], s[i][j]]); cls.append([-s[i-1][j], s[i][j]])
        cls.append([-lits[i], -s[i-1][k]])
    cls.append([-lits[n-1], -s[n-2][k]])
    return cls, top
def instance(tau, K=32, sym='none'):
    cl,info=all_cover(tau)
    card,top=atmost_seq(list(range(1,N+1)),K,N) if K is not None else ([],N)
    extra=[]
    if sym=='w1': extra=[[-1]]                 # 0 not in C (translation; exists since |C|<128)
    if sym=='w2': extra=[[-1],[2]]             # + e_0 in C (0 has a code neighbour by the radius-1 clause; permute coords)
    if sym=='author': extra=[[-1],[2],[3]]+[[-(1+(1<<i))] for i in range(2,7)]
    return cl+card+extra, top, info
if __name__=='__main__':
    tau=F(sys.argv[1]); K=None if sys.argv[2]=='none' else int(sys.argv[2]); sym=sys.argv[3]
    cls,top,info=instance(tau,K,sym)
    print('c',info,file=sys.stderr)
    with open(sys.argv[4],'w') as f:
        f.write(f'p cnf {top} {len(cls)}\n')
        for c in cls: f.write(' '.join(map(str,c))+' 0\n')
