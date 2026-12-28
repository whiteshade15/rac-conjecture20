# Upper bound for BINARY codes, L=7, m=32: show no C subset {0,1}^7, |C|=32, has alpha(C) >= TAU.
# Valid clause (weak LP duality): for q in {±1}^7 and u >= 0, sum u = 1:  t_q(C) <= max_{c in C} sum_i u_i q_i c_i.
# So alpha(C) >= TAU forces C to meet N(q,u) = {c : sum_{i: c_i != q_i} u_i <= (1-TAU)/2}.   (exact rational arithmetic)
# CEGAR: solve the covering problem (CP-SAT), evaluate the code found (float LP, heuristic only), add violated clauses, repeat.
import sys, itertools, time, json
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
from ortools.sat.python import cp_model
L=7; n=128; M=32; TAU=F(sys.argv[1]) if len(sys.argv)>1 else F(27,50)
THR=(1-TAU)/2
import math
masksets=set(); clauses=set(); duals=[]
def add_dual(u, allperm=True):
    # exact integer arithmetic: u_i = a_i/den ; mask D allowed iff sum_{i in D} a_i <= floor(THR*den)
    den=1
    for z in u: den=den*z.denominator//math.gcd(den,z.denominator)
    a=[int(z*den) for z in u]; K=math.floor(THR*den)
    new=0
    for p in set(itertools.permutations(a)):
        ms=frozenset(D for D in range(n) if sum(p[i] for i in range(L) if (D>>i)&1) <= K)
        if ms in masksets: continue
        masksets.add(ms); duals.append([str(F(z,den)) for z in p])
        for q in range(n):
            s=tuple(sorted(q^D for D in ms))
            if s not in clauses: clauses.add(s); new+=1
    return new
add_dual([F(2,8)]+[F(1,8)]*6, True)            # 2-domination
add_dual([F(2,9)]*2+[F(1,9)]*5, True)
add_dual([F(1,7)]*7, True)
Qs=np.array([[1-2*((v>>i)&1) for i in range(L)] for v in range(n)],float)
def evalC(C):
    S=Qs[C]; out=[]
    for q in range(n):
        if q in C: continue
        c=np.zeros(M+1); c[-1]=-1
        A=np.hstack([-(S*Qs[q]).T, np.ones((L,1))])
        r=linprog(c,A_ub=A,b_ub=np.zeros(L),A_eq=[list(np.ones(M))+[0]],b_eq=[1],bounds=[(0,None)]*M+[(None,None)],method='highs')
        out.append((r.x[-1],q,-r.ineqlin.marginals))
    return out
t0=time.time(); it=0
while True:
    it+=1
    mdl=cp_model.CpModel(); x=[mdl.NewBoolVar(f'x{v}') for v in range(n)]
    mdl.Add(sum(x)==M)
    # WLOG (translation + coordinate permutation): 0 is a non-codeword with exactly two code neighbours, e_0 and e_1.
    # Such a word exists when C is 2-dominating: sum over the 96 non-codewords of (number of code neighbours) <= 32*7 = 224 < 3*96.
    mdl.Add(x[0]==0); mdl.Add(x[1]==1); mdl.Add(x[2]==1)
    for i in range(2,7): mdl.Add(x[1<<i]==0)
    for v in range(n): mdl.Add(2*x[v]+sum(x[v^(1<<i)] for i in range(L))>=2)
    for s in clauses: mdl.AddBoolOr([x[v] for v in s])
    sol=cp_model.CpSolver(); sol.parameters.num_workers=4; sol.parameters.max_time_in_seconds=3000; sol.parameters.random_seed=it
    st=sol.Solve(mdl)
    print('iter',it,'clauses',len(clauses),'status',sol.StatusName(st),'t',round(time.time()-t0),flush=True)
    if st==cp_model.INFEASIBLE:
        json.dump({'TAU':str(TAU),'clauses':sorted(clauses)},open('clauses2_final.json','w'))
        json.dump(duals,open('duals2_final.json','w'))
        print('INFEASIBLE: no binary code of size 32 in {0,1}^7 has alpha >=',TAU); break
    if st not in (cp_model.OPTIMAL,cp_model.FEASIBLE): print('UNKNOWN, stop'); break
    C=[v for v in range(n) if sol.Value(x[v])]
    ev=evalC(C); a=min(e[0] for e in ev)
    print('   code alpha',round(a,6),C,flush=True)
    if a>=float(TAU)-1e-9: print('BINARY CODE REACHES TAU',C); break
    new=0
    for t,q,mu in sorted(ev,key=lambda e:e[0])[:12]:
        if t>=float(TAU): break
        u=[F(float(z)).limit_denominator(24) for z in np.maximum(mu,0)]; s=sum(u); u=[z/s for z in u]
        # exact check that this dual really cuts off C at q
        assert not any(sum(u[i] for i in range(L) if ((c^q)>>i)&1) <= THR for c in C), 'dual does not cut (rounding)'
        new+=add_dual(u)
    print('   new clauses',new,flush=True)
