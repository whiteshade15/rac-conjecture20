import sys,time
from fractions import Fraction as F
from gen import all_cover,N
from ortools.sat.python import cp_model
tau=F(sys.argv[1]); mode=sys.argv[2]; sym=sys.argv[3]; workers=int(sys.argv[4])
cl,info=all_cover(tau)
m=cp_model.CpModel(); x=[m.NewBoolVar(f'x{v}') for v in range(N)]
for c in cl: m.AddBoolOr([x[v-1] for v in c])
if sym=='w1': m.Add(x[0]==0)
if mode=='min': m.Minimize(sum(x))
else: m.Add(sum(x)<=int(mode))
s=cp_model.CpSolver(); s.parameters.num_workers=workers; s.parameters.max_time_in_seconds=float(sys.argv[5])
t=time.time(); r=s.Solve(m)
print('tau',tau,'mode',mode,'sym',sym,info,'STATUS',s.StatusName(r),'time %.1f'%(time.time()-t), 'obj',s.ObjectiveValue() if mode=='min' and r in (cp_model.OPTIMAL,cp_model.FEASIBLE) else None,'bound',s.BestObjectiveBound() if mode=='min' else None)
if r in (cp_model.OPTIMAL,cp_model.FEASIBLE): print('C',[v for v in range(N) if s.Value(x[v])])
