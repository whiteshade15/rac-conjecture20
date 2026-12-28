# A counterexample to Conjecture 20 of Kondo et al. on worst-case random access codes, at (L, k) = (7, 5)

**Author:** Cyrus White (whiteshade15). Found and checked with the help of an AI system (Claude, Anthropic); a second, separate AI
agent re-verified every claim with its own programs (see `review/REVIEW.md`). Date: 28 December 2026.

## Statement

Source: R. Kondo, Y. Sato, H. Yano, Y. Maeda, K. Ito, N. Yamamoto, *Random Access Codes: Explicit Constructions, Optimality, and
Classical-Quantum Gaps*, [arXiv:2604.21274](https://arxiv.org/abs/2604.21274) (v3, 16 July 2026).

For a finite set S of points of [-1,1]^L and a sign vector q in {-1,+1}^L, let

    t_q(S) = max { t : there is y in conv(S) with q_i * y_i >= t for all i },      alpha(S) = min_q t_q(S).

By Theorem 14 and Lemma 15 of the paper (with x = (y+1)/2), the best worst-case decoding success probability of a classical
(L,k) random access code without shared randomness is (1 + max alpha(S)) / 2, the maximum being over sets S of 2^k points of [-1,1]^L.

**Conjecture 20** of the paper: the maximum is attained by some S contained in {-1,+1}^L. By Proposition 21 of the paper this is
equivalent to: an optimal decoder can be chosen deterministic.

**Result.** The conjecture fails for (L, k) = (7, 5):

1. `certificate_7_32.json` gives 32 rational points S of [-1,1]^7 with alpha(S) >= 0.5409 > 27/50
   (worst-case success probability >= 0.77046, with a randomised decoder).
2. Every set C of at most 32 vertices of {-1,+1}^7 has alpha(C) <= 7/13 = 0.53846..., and 7/13 is attained
   (worst-case success probability exactly 10/13 = 0.76923... with a deterministic decoder).

The gap is small (1/650 in alpha) but both sides are established in exact arithmetic.

Annex: when the number of points is not a power of two the gap already shows in dimension 3: five points reach alpha = 3/7,
while any five cube vertices give at most 1/3 (`verify_m5.py`).

## Status of each claim

- [proved here, exact] Claim 1: `python3 verify_cert.py` (fractions only, no solver).
- [proved here, computer proof] Claim 2, upper bound: `python3 binary_bound.py`. Weak LP duality: for any q and any u >= 0 with
  sum 1, t_q(C) <= max_{c in C} (1 - 2 * sum_{i : c_i != q_i} u_i). So alpha(C) >= tau forces, for every q and u, a codeword c with
  sum_{i : c_i != q_i} u_i <= (1 - tau)/2: a covering clause. With u = (2,1,1,1,1,1,1)/8 and u = (3,3,2,2,1,1,1)/13, all coordinate
  permutations and all q, plus |C| = 32, the clauses are unsatisfiable for every tau in (7/13, 9/13] (CaDiCaL, 12 s).
  The reviewer obtained UNSAT again with their own encoding, without any symmetry breaking (CaDiCaL 1.9.5, Kissat 4.0.4), and checked
  a DRAT proof with their own RUP checker (`review/rup2.c`).
- [proved by the reviewer, exact] Claim 2, attainment of 7/13: rational primal and dual certificates (`review/`).
- [cited, read] The reduction to alpha (Theorem 14, Lemma 15) and the statement of Conjecture 20 and Proposition 21 are taken from
  the paper; they were read but not re-proved here.
- [assumed] Novelty. The follow-up paper by Kondo and Maeda, [arXiv:2610.38429](https://arxiv.org/abs/2610.38429) (28 October 2026),
  still refers to Conjecture 20 as a conjecture; two web searches on 28 December 2026 found no refutation. This is not proof that
  nobody has noticed the counterexample.
- [assumed, local optimiser only] No gap was found for (L,k) = (3,2), (4,3), (5,3), (5,4), (6,3), (6,4), (6,5), (7,4).

## Reproduce

    pip install numpy scipy python-sat
    sh run_checks.sh

Expected output (about one minute):

    OK: alpha(S) >= 27/50 > 7/13 = 0.5384615384615384
    TAU = 27/50 clauses 27776 -> UNSAT: no binary code of size 32 in {0,1}^7 has alpha >= 27/50
    TAU = 701/1300 clauses 27776 -> UNSAT: no binary code of size 32 in {0,1}^7 has alpha >= 701/1300
    TAU = 7/13 clauses 27776 -> SAT          (control: the bound is tight)
    OK: 3/7 > 1/3

## Files

- `certificate_7_32.json`: the 32 points and, for each sign vector q, convex weights witnessing t_q >= 27/50.
- `verify_cert.py`, `binary_bound.py`, `verify_m5.py`, `run_checks.sh`: the checks.
- `cegar2.py`: how the two weight vectors were found (counterexample-guided loop with CP-SAT); `make_cert.py`: rounding to rationals.
- `search/`: the numerical search (sequential linear programming, `fast.py`, seed 1) and the float solution it produced.
- `review/`: the independent review and its programs.

## Weakest points

- The binary upper bound is a computer proof resting on one argument (the covering clauses); all UNSAT answers come from
  CaDiCaL/Kissat-family solvers plus CP-SAT, and the DRAT proof was checked with a short home-made checker, not drat-trim.
- The link with random access codes depends on Theorem 14 of the paper. The geometric statement does not.
- The symmetry reduction in `binary_bound.py`: a code with alpha > 1/2 leaves every non-codeword with at least two code neighbours;
  96 non-codewords share at most 32*7 = 224 < 3*96 such edges, so one has exactly two, and it can be moved to 0 with neighbours e_0, e_1.

## Open

The exact non-binary optimum at (7,5); whether (7,5) is the smallest counterexample; an infinite family.

## Licence

MIT (see `LICENSE`).
