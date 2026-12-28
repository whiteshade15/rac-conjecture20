import sys,time
from fractions import Fraction as F
from gen import instance
from pysat.solvers import Solver
tau=F(sys.argv[1]); K=None if sys.argv[2]=='none' else int(sys.argv[2]); sym=sys.argv[3]; name=sys.argv[4]
cls,top,info=instance(tau,K,sym)
print('tau',tau,'K',K,'sym',sym,'solver',name,'info(a,thr,#cl,size)',info,'vars',top,'clauses',len(cls),flush=True)
t=time.time()
with Solver(name=name,bootstrap_with=cls) as s:
    r=s.solve()
    print('RESULT','SAT' if r else 'UNSAT','time %.1fs'%(time.time()-t),flush=True)
    if r:
        m=s.get_model(); C=[v-1 for v in m[:128] if v>0]; print('size',len(C),'C',C)
