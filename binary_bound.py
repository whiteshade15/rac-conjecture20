# [P] No binary code C in {0,1}^7 with |C| = 32 has alpha(C) >= 27/50.   One command: python3 binary_bound.py   (expected last line: UNSAT ...)
# Weak LP duality: for a word q and weights u >= 0 with sum 1,  t_q(C) <= max_{c in C} (1 - 2*sum_{i: c_i != q_i} u_i).
# Hence alpha(C) >= TAU forces, for every q and u:  some c in C with  sum_{i: c_i != q_i} u_i <= (1-TAU)/2.
# Used: u = (2,1,1,1,1,1,1)/8 and u = (3,3,2,2,1,1,1)/13, all coordinate permutations, all q.  Integer arithmetic only.
# Symmetry: family (A) forces every non-codeword to have >= 2 code neighbours; 96 non-codewords share <= 32*7 = 224 < 3*96 edges,
# so some non-codeword has exactly 2; translate it to 0 and permute coordinates so that its code neighbours are e_0, e_1.
import itertools, sys
from fractions import Fraction as F
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
L=7; n=128; M=32; TAU=F(sys.argv[1]) if len(sys.argv)>1 else F(27,50)
clauses=set()
for a,den in (((2,1,1,1,1,1,1),8),((3,3,2,2,1,1,1),13)):
    for p in set(itertools.permutations(a)):
        ms=[D for D in range(n) if F(sum(p[i] for i in range(L) if (D>>i)&1),den) <= (1-TAU)/2]
        for q in range(n): clauses.add(tuple(sorted(q^D for D in ms)))
cnf=[[v+1 for v in cl] for cl in clauses]
cnf+=[[-1],[2],[3]]+[[-((1<<i)+1)] for i in range(2,7)]
card=CardEnc.equals(lits=list(range(1,n+1)),bound=M,top_id=n,encoding=EncType.seqcounter)
s=Cadical153(bootstrap_with=cnf+card.clauses)
r=s.solve()
print('TAU =',TAU,'clauses',len(clauses),'->','SAT' if r else 'UNSAT: no binary code of size 32 in {0,1}^7 has alpha >= '+str(TAU))
if r: print('code:',[v-1 for v in s.get_model()[:n] if v>0])
