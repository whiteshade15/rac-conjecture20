# Independent review: counterexample to Conjecture 20 (arXiv:2604.21274) at (L,k) = (7,5)

All code in this folder is the reviewer's own (the author's scripts were not read or run). Tags: [P] proved by my script, [C] read in the paper extract (line given), [S] assumed.
Runs were made from a local copy of this folder (the network mount gave an import error once); `python3 X.py ...` below means run in this folder.

## Verdicts
| Claim | Verdict |
|---|---|
| (1) alpha(S) >= 27/50 for the 32 rational points | CONFIRMED [P], exact |
| (2) every binary C, |C| <= 32, L = 7 has alpha(C) < 27/50 | CONFIRMED [P], by SAT (3 solver builds, with and without symmetry breaking) plus one RUP proof checked by my own checker. In fact alpha(C) <= 7/13, with equality attained [P] |
| (3) link with the paper, (7,5) inside the conjecture's range | CONFIRMED [C]; no excluding hypothesis found |
| (4) L = 3, 5 points: 3/7 non-binary vs 1/3 binary | CONFIRMED [P], exact |
| Overall: Conjecture 20 false at (7,5) | CONFIRMED, conditional on Theorem 14 / Lemma 15 of the paper [C] (only used to translate; the geometric statement itself is [P]) |

## (1) Certificate — CONFIRMED
`python3 c1.py` [P]: 32 points, 32 distinct, each of length 7, all coordinates in [-1,1] (45 non-binary coordinates); 128 q-strings = all of {+,-}^7; for each q the 32 weights are >= 0 and sum to exactly 1; with the convention "character i of the q string = sign of coordinate i" the exact value min_q min_i q_i y_i = 3774993656133535783091492216313997/6978775798830698937601509340520175 = 0.5409249078851... >= 27/50 (exact Fraction comparison). This equals the file's `alpha_lower_bound`. With the reversed string convention the certificate fails (min = -1), so the convention is unambiguous.
Float LP (HiGHS, my formulation): alpha(S) = 0.5409249078895, max_q t_q = 1.0. Consistent (certificate is 4e-12 below the LP value).
Weakest point: none. The margin over 27/50 is 9.2e-4, verified exactly.

## (2) Binary upper bound — CONFIRMED
(a) Duality, re-derived [P by hand + numerically]: if y in conv(C) has q_i y_i >= t for all i, then for u >= 0, sum u = 1: t <= sum_i u_i q_i y_i <= max_{c in C} sum_i u_i q_i c_i (linear function on a polytope), and for c in {-1,1}^7 the sum is 1 - 2*sum_{i: c_i != q_i} u_i. So alpha(C) >= tau implies, for every q and u, a codeword with mismatch weight <= (1-tau)/2. Direction is right. With u = a/D, integer a, the condition is sum a_i <= floor(D(1-tau)/2). At tau = 27/50: D=8 gives 1.84 -> 1; D=13 gives 2.99 -> 2. Floors are correct, and the instance is non-strict (alpha >= 27/50), so UNSAT gives alpha < 27/50 strictly. The thresholds (1,2) are the same for every tau in (7/13, 9/13], so UNSAT actually proves alpha(C) <= 7/13 for all |C| <= 32; "701/1300" is true but an arbitrary number in that interval (imprecision, not an error).
   Empirical soundness test of my clause generator (`python3 sound.py`) [P]: on 14 codes (the 7/13 code, perturbations, parity code, product code, random codes of sizes 31..96), zero clauses violated at tau = alpha_LP - 1e-7.
(b) WLOG [checked by hand]: the clause family is invariant under all sign flips and coordinate permutations (all q, all permutations of u), and these preserve alpha. alpha is monotone under adding points (conv grows), so |C| < 32, and a deterministic decoder whose 32 outputs are not distinct, are covered by "|C| <= 32"; my instances use at-most-32, not exactly-32. The u=(2,1,..,1)/8 family says: every non-codeword has >= 2 code neighbours. Counting: code/non-code edges <= 7|C| <= 224 < 3*(128-|C|) (>= 288), so some non-codeword has exactly 2 code neighbours; codeword-codeword adjacency only lowers the left side. The author's symmetry breaking is valid. I nevertheless did not rely on it.
(c) Own instance (`gen.py`: 128 variables, 896 clauses of size 7, 26880 clauses of size 9, my own Sinz sequential counter for sum <= 32; counter brute-force tested on 5 small (n,k): 0 mismatches) [P]:
   - `python3 run.py 27/50 32 none cadical195` (NO symmetry breaking): UNSAT, 147 s.
   - `python3 run.py 27/50 32 w1 kissat404` (only "vertex 0 not in C", valid by translation since |C| < 128): UNSAT, 80 s.
   - `python3 run.py 27/50 32 w2 cadical195` (0 not in C, e_0 in C): UNSAT, 75 s.
   - `python3 run.py 27/50 32 author cadical195` (author's symmetry breaking): UNSAT, 15 s.
   - Proof: `python3 proof.py 27/50 32 w1 cadical153` -> UNSAT 92 s, DRAT file of 2,803,992 lines (201 MB, not stored here; sha256 62a2a1d8...d7982a for inst_w1.cnf sha256 65129e3c...a3d142). Checked with my own forward RUP checker `rup2.c` (`gcc -O2 -o rup2 rup2.c; ./rup2 inst_w1.cnf proof_w1.drat`): "top-level conflict after lemma 1428657 (RUP-checked 1427089 lemmas, 1375243 deletions applied, 62 ignored) VERIFIED", 150 s. Negative tests of the checker: a bogus first lemma -> FAILED; same proof against the instance without cardinality clauses -> FAILED; 3 toy cases behave correctly.
   - NOT finished: Glucose 4 without symmetry (killed after ~6 min), MiniSat/Glucose with author symmetry (no answer in 100 s / 60 s), CP-SAT (native linear cardinality) without symmetry and with w1: see "Late results" at the end.
   - drat-trim is not installed; the proof check rests on my 90-line checker, which is itself unverified code.
(d) Mutation tests [P]:
   - `python3 mut.py 7/13 32 author`: SAT at tau = 7/13 (thresholds 1 and 3); the first code returned, C = {1,2,12,15,17,22,26,29,36,39,41,42,51,52,56,63,69,70,72,75,80,87,91,92,96,99,109,110,114,117,121,126} (bit i set = coordinate i is -1), has alpha = 7/13 exactly: rational primal weights for all 128 q give >= 7/13 and a rational dual u gives <= 7/13 (`exact.py`). So max binary alpha at (7,32) is exactly 7/13, success 10/13.
   - no cardinality bound: SAT immediately (122 points). Cardinality matters.
   - |C| <= 33 (author symmetry, still valid: 231 < 285): UNSAT, 26 s. So even 33 binary points stay <= 7/13; the continuous 32-point set beats 33 cube vertices. Not needed for the claim.
   - consistency with the paper's Table IV: tau = 1/2, |C| <= 16: SAT; tau = 5/7, |C| <= 64: SAT (parity code evaluates to 5/7 by LP).
(e) Direct MILP: NOT attempted. No evidence independent of the weak-duality/covering argument was produced, apart from the paper's own Gurobi interval [0.75, 0.79766] for the binary (7,5) optimum [C, Table IV caption, line 1772], which contains 10/13 = 0.76923.
Weakest point: the whole of claim (2) is a computer proof; the gap is small (27/50 - 7/13 = 1/650 in alpha; 0.77046 vs 0.76923 in success probability). It is exact, not numerical, on both sides.

## (3) Link with the paper — CONFIRMED
- Theorem 14 [C, lines 961-968]: for 1 <= k <= L the optimal worst-case success is 1 - min over S in [0,1]^L, |S| = 2^k, of the directed Hausdorff distance. Lemma 15 [C, lines 1000-1040]: y = 2x-1, q = 2b-1, d_inf(b,x) = (1 - min_i q_i y_i)/2, so d = (1 - alpha)/2 and success = (1 + alpha)/2, with alpha = r(P) of eq. (144). Matches the statement.
- Conjecture 20 [C, line 1270]: "An optimal set S of the problem Eq. (121) can be chosen so that S in {0,1}^L", with |S| = 2^k as written in (121). The proof of Theorem 14 uses |S| <= 2^k [C, lines 973-976]; by monotonicity it does not matter, and the certificate has exactly 32 distinct points anyway. No hypothesis beyond 1 <= k <= L; (7,5) is inside.
- Proposition 21 [C, lines 1283-1301]: equivalent to "an optimal decoder can be chosen deterministic". Matches.
- The paper does not note any counterexample or restriction. It explicitly leaves (7,5) open: Table IV gives 0.75* for binary S with the caption that the MILP timed out and the binary optimum is in [0.75, 0.79766] [C, lines 1771-1790]. Side finding [P]: the binary optimum is 10/13, better than the 0.75 listed.
- [S] The model has private randomness only (encoder P_E(m|b), decoder P_D(b'|m)); I did not check other RAC models (shared randomness) and did not re-prove Theorem 14 beyond reading it. I read one text extract of one arXiv version.

## (4) Annex L = 3, 5 points — CONFIRMED
`python3 exact.py` [P]: the non-binary S has exact lower bound 3/7 (rational weights, all 8 q) and exact upper bound 3/7 (q = (+,+,+), u = (1/7,2/7,4/7)). All 56 five-subsets of cube vertices: exact alpha computed (primal = dual), maximum 1/3; sets of 1 to 4 vertices also <= 1/3. Not a counterexample to the conjecture (5 is not a power of 2), as the statement says.

## Defects and imprecisions found
1. "alpha(C) < 701/1300" should read "alpha(C) <= 7/13, attained"; 701/1300 has no special role.
2. ETAT.md: "|S| = 2^k or <= 2^k (equivalent, one can repeat a point)": for sets the right argument is monotonicity (add distinct points), not repetition. Harmless.
3. ENONCE: "success >= 0,77 versus at most 10/13": correct; the binary value is exactly 10/13.
4. The refutation depends on the paper's Theorem 14 only for the wording in terms of RACs; in the geometric form (Eq. 121 vs Eq. 186) it is self-contained.

## What would change my mind
An error in my clause generator that the author's shares (both derive clauses from the same two u vectors); a 32-vertex code with LP alpha > 7/13 would settle it, and `sound.py`-style tests on more codes or a finished direct MILP would reduce this risk. A bug in my RUP checker would only weaken the proof-check item, not the four solver answers.

## Late results (CP-SAT, native linear cardinality constraint, my model `cps.py`)
- `python3 cps.py 27/50 32 w1 2 600`: STATUS UNKNOWN after 600 s (2 workers). NOT a confirmation.
- `python3 cps.py 27/50 32 none 2 1600`: no answer when stopped after about 25 min (2 workers). NOT a confirmation.
So the UNSAT answer rests on CaDiCaL 1.9.5 (no symmetry; and w2), Kissat 4.0.4 (w1), CaDiCaL 1.5.3 (w1, with the RUP proof checked by my checker), all on my own CNF with my own sequential-counter encoding. I did not reproduce the author's CP-SAT result; no solver from a different family (Glucose/MiniSat/CP-SAT) finished in my time budget.
