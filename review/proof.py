import sys,time
from fractions import Fraction as F
from gen import instance
from pysat.solvers import Solver
tau=F(sys.argv[1]); K=int(sys.argv[2]); sym=sys.argv[3]; name=sys.argv[4]
cls,top,info=instance(tau,K,sym)
with open(f'inst_{sym}.cnf','w') as f:
    f.write(f'p cnf {top} {len(cls)}\n')
    for c in cls: f.write(' '.join(map(str,c))+' 0\n')
t=time.time()
s=Solver(name=name,bootstrap_with=cls,with_proof=True)
r=s.solve(); print(sym,name,'RESULT','SAT' if r else 'UNSAT','%.1fs'%(time.time()-t),flush=True)
p=s.get_proof()
with open(f'proof_{sym}.drat','w') as f:
    for l in p: f.write(l+'\n')
print('proof lines',len(p))
