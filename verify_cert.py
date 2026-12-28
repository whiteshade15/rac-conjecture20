# Exact verification (fractions only, no solver): the 32 points S in [-1,1]^7 satisfy alpha(S) >= bound, i.e. for every sign vector q
# the point y_q = sum_j lam_qj s_j of conv(S) has q_i*y_qi >= bound for all i.   Usage: python3 verify_cert.py [bound]
import json, sys, itertools
from fractions import Fraction as F
c=json.load(open('certificate_7_32.json')); S=[[F(x) for x in r] for r in c['S']]
assert len(S)==32 and all(len(r)==7 and all(-1<=x<=1 for x in r) for r in S)
worst=None
for q in itertools.product([-1,1],repeat=7):
    lam=[F(x) for x in c['lam'][''.join('+' if z>0 else '-' for z in q)]]
    assert len(lam)==32 and all(x>=0 for x in lam) and sum(lam)==1
    t=min(q[i]*sum(lam[j]*S[j][i] for j in range(32)) for i in range(7))
    worst=t if worst is None else min(worst,t)
bound=F(sys.argv[1]) if len(sys.argv)>1 else F(54,100)
print('alpha(S) >=',worst,'=',float(worst)); print('non-binary coordinates:',sum(1 for r in S for x in r if abs(x)!=1))
assert worst>=bound; print('OK: alpha(S) >=',bound,'> 7/13 =',float(F(7,13)))
