#!/bin/sh
# One command: sh run_checks.sh   (needs python3 with numpy, scipy, python-sat). About 1 minute.
set -e
python3 verify_cert.py 27/50        # expected last line: OK: alpha(S) >= 27/50 > 7/13 = 0.5384615384615384
python3 binary_bound.py 27/50       # expected: ... UNSAT: no binary code of size 32 in {0,1}^7 has alpha >= 27/50
python3 binary_bound.py 701/1300    # expected: ... UNSAT ...
python3 binary_bound.py 7/13        # expected: ... SAT then a code (control: the bound is tight at 7/13)
python3 verify_m5.py                # expected last line: OK: 3/7 > 1/3
