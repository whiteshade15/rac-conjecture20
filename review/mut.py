# mutation tests: tau=7/13 must be SAT and yield (after own lazy refinement) a code with alpha = 7/13 exactly
import sys,itertools,time
from fractions import Fraction as F
import numpy as np
from gen import instance, N, L
from exact import exact_bounds, tq_lp
from pysat.solvers import Solver
tau=F(sys.argv[1]); K=None if sys.argv[2]=='none' else int(sys.argv[2]); sym=sys.argv[3]
cls,top,info=instance(tau,K,sym); print('tau',tau,'K',K,sym,info,flush=True)
def pt(v): return tuple(F(-1 if v>>i&1 else 1) for i in range(L))
s=Solver(name='cadical195',bootstrap_with=cls)
for it in range(400):
    t=time.time(); r=s.solve()
    if not r: print('iter',it,'UNSAT'); break
    C=[v-1 for v in s.get_model()[:N] if v>0]
    S=[pt(v) for v in C]
    lo,hi,(q,u)=exact_bounds(S,den=100000)
    print('iter',it,'SAT |C|=',len(C),'alpha in [',lo,',',hi,'] %.1fs'%(time.time()-t),flush=True)
    if lo>=tau: print('FOUND code with alpha >=',tau,': exact lo',lo,'hi',hi,'C=',C); break
    # refine: exact weak-duality clause from rational u for worst q: need c with sum_{c_i!=q_i} u_i <= (1-tau)/2
    assert hi<tau
    qm=sum(1<<i for i in range(L) if q[i]==-1)
    clause=[c+1 for c in range(N) if sum(u[i] for i in range(L) if (c^qm)>>i&1) <= (1-tau)/2]
    assert not any((c-1) in C for c in clause)
    s.add_clause(clause)
