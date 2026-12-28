# empirical soundness test of the clause generator: for codes C with LP alpha a, every clause at tau<=a must be satisfied;
# and report whether the clauses at tau slightly above a are violated (tightness, not required).
import random,itertools
from fractions import Fraction as F
import numpy as np
from gen import all_cover,N,L
from exact import tq_lp
random.seed(1)
best=[1, 2, 12, 15, 17, 22, 26, 29, 36, 39, 41, 42, 51, 52, 56, 63, 69, 70, 72, 75, 80, 87, 91, 92, 96, 99, 109, 110, 114, 117, 121, 126]
def alpha(C):
    P=np.array([[-1 if v>>i&1 else 1 for i in range(L)] for v in C],float)
    return min(tq_lp(P,np.array(q))[0] for q in itertools.product([1,-1],repeat=L))
codes=[best,[v for v in range(N) if bin(v).count('1')%2==0],list(range(64)),[v for v in range(N) if bin(v&15).count('1')%2==0 and bin(v>>4).count('1')%2==0]]
for _ in range(6):
    C=list(best)
    for _ in range(random.randint(1,4)): C[random.randrange(32)]=random.randrange(N)
    codes.append(sorted(set(C)))
for _ in range(4): codes.append(random.sample(range(N),random.choice([32,48,64,96])))
for C in codes:
    a=alpha(C); Cs=set(v+1 for v in C)
    tau=F(a-1e-7).limit_denominator(10**7)
    cl,_=all_cover(tau); bad=sum(1 for c in cl if not Cs&set(c))
    tau2=F(a+1e-7).limit_denominator(10**7)
    cl2,_=all_cover(tau2) if tau2<1 else ([],0); bad2=sum(1 for c in cl2 if not Cs&set(c))
    print(len(C),'alpha_LP=%.6f'%a,'violated at tau=alpha-1e-7:',bad,'(must be 0)','| violated at alpha+1e-7:',bad2,flush=True)
    assert bad==0
