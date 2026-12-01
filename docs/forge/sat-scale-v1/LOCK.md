# LOCK — sat-scale-v1: does a "whole-system" annealing solver beat step-by-step solving on random 3-SAT?

Author: Physicist. Status: LOCKED before any scored run (see commit history; scored runs use stream 1 only).
Labels: DERIVED / ASSUMED / IMPORTED / CONJECTURE / ANALOGY-ONLY (atlas labels; "ANALOGY" alone is never used).

## 0. Scope (read first)
- The poster's claim under test: "a whole integrated system solves what a step-by-step solver can't" (scale-relative tractability). **ANALOGY-ONLY** at best until a mechanism is shown; this test only asks whether a specific annealing-style local-search solver scales differently from a standard complete solver on a standard hard family.
- One solver's scaling is **not** a proof about every integrated whole. Nothing here bears on P vs NP formally. Small sizes flatter everything (n ≤ 300 here).
- A polynomial-looking result on the hard set would NOT count as a win until checked against the CDCL comparator at the same sizes (it is: both are run on the same instances).

## 1. Instances
- Family H ("hard"): uniform random 3-SAT, m = floor(4.27·n + 0.5) clauses, 3 distinct variables per clause, random signs. Ratio 4.27: **IMPORTED** (Kirkpatrick & Selman 1994, Science 264:1297, doi:10.1126/science.264.5163.1297; numerical, not proven for k=3).
- Sizes n = 50, 100, 150, 200, 250, 300 (six sizes). **Compute-budget decision:** n = 400 is DROPPED. Pre-lock smoke measurement (stream 999): Minisat22 hit 3·10^6 conflicts (≈31 s) on 6/6 n=400 candidates without deciding; Cadical153 UNSAT proofs grow ≈10× per +50 variables (n=250 ≈3 s, n=300 ≈12–76 s), putting n=400 at ≈ hours per UNSAT candidate, i.e. >50 CPU-hours just to filter. n=350 also dropped (≈ 5 min/UNSAT candidate ×~100). Top size is therefore n = 300.
- 50 instances per size. Candidate i (i = 0,1,2,…, max 400) of size n has fixed seed SeedSequence([n, i, 1, 1]) (code: `common.gen_random`). Selected set = the first 50 candidates (by index) that are SATISFIABLE.
- SAT filter: Cadical153 (pysat), 300 s wall cap per candidate in a killed child process. Candidates undecided at the cap are DROPPED and counted (table "Instance filter" in RESULTS). **Disclosed bias:** this removes SAT-or-UNSAT instances that are hardest for a CDCL solver, so it can only bias CDCL cost downward at n=250/300.
- "The solution" for the revealed-records arm = the model returned by Cadical153 in this filter step (fixed, deterministic function of the instance; stored in `run_out/instances_n*.json`). Chosen this way (not at random among solutions); caveat: it is not a uniform sample of the instance's solutions.
- Family P ("structured control"): planted 3-SAT, same n and m, hidden assignment uniform random, each clause drawn uniformly among the 3-var, signed clauses the hidden assignment satisfies (rejection sampling; `common.gen_planted`, seed SeedSequence([n,i,1,2])). Same 50 indices i as the selected hard instances; satisfiable by construction (no filter).

## 2. Solvers and cost
- (a) Whole-system annealing-style: **Focused Metropolis Search (FMS)** at constant temperature (a fixed, degenerate annealing schedule): pick a random unsatisfied clause, a random variable in it, flip with probability min(1, η^Δ), Δ = (#clauses broken − #clauses made), η = 0.4. No restarts. Method IMPORTED: Seitz, Alava, Orponen, "Focused local search for random 3-satisfiability", J. Stat. Mech. (2005) P06006, doi:10.1088/1742-5468/2005/06/p06006 (η≈0.4 is my reading of their optimum near α≈4.2; the value used here was NOT tuned on scored data). Source `fms.c`. One run per instance, seed fixed (`seed64`), cost = Metropolis attempts ("steps"), cap 5·10^8 steps (≈2 min); cap hit = FAILURE (cost recorded as the cap; median reported as censored if ≥50% fail).
- (b) CDCL comparator: **Minisat22** (pysat), conflict cap 5·10^6 (≈40 s at n=300); cap hit = FAILURE (cost = cap). Cost = conflicts (deterministic); wall seconds recorded as secondary.
- Primary metrics are steps and conflicts (machine-independent); wall time is secondary and reported only descriptively (flip-vs-conflict units are not comparable across solvers; only the SCALING shape within a solver is compared).
- Reported per size: median, IQR (numpy linear percentile 25/75), failures. Code asserts median ∈ IQR.

## 3. Decision rule (fixed)
For each (family, solver): take the 6 per-size medians (failures counted at the cap; a median that sits at the cap is flagged CENSORED and fits use the cap as a lower bound). Costs floored at 1 before ln.
- Exponential model E: ln(cost) = a + b·n. Polynomial model P: ln(cost) = a + b·ln n. OLS on all six sizes.
- AIC = N ln(RSS/N) + 2·3. ΔAIC = AIC(P) − AIC(E) (positive favours E). With N=6 this needs an RSS ratio > e^(10/6) ≈ 5.3, which is stringent.
- Held-out check: fit both on n=50..250, predict ln cost at n=300; smaller |residual| wins.
- Verdict EXPONENTIAL iff ΔAIC > 10 AND E has the smaller held-out |residual|; POLYNOMIAL iff ΔAIC < −10 AND P has the smaller held-out |residual|; **otherwise INCONCLUSIVE (declared possible outcome; with 6 points over a 6× range both curves can fit comparably).**
- Supplementary only (cannot change a verdict): bootstrap over instances (1000 resamples, seed 12345) of the verdict; fitted exponential rate and polynomial exponent.

## 4. Predictions (all CONJECTURE unless marked)
- **P1** (annealing exponential on H). Expected from the literature (low information; the direction is ESTABLISHED-ish for random 3-SAT near threshold, but FMS-specific scaling over n ≤ 300 is not). SURVIVED if rule → EXPONENTIAL; KILLED if → POLYNOMIAL; else INCONCLUSIVE.
- **P2** (CDCL exponential on H, same rule on conflicts). Same mapping.
- **P3** (structured control scales much more gently; annealing on P). Bar: SURVIVED iff (i) the §3 rule on P-family annealing steps gives POLYNOMIAL, AND (ii) failure share ≤ 5% at every size, AND (iii) median steps at n=300 on H ≥ 10 × median steps on P. KILLED if rule → EXPONENTIAL. MIXED if POLYNOMIAL but (ii) or (iii) fails. Else INCONCLUSIVE. (CDCL on P is reported, not a prediction.) Note: planted instances at this ratio are known to be easier for local search; P3 passing mostly confirms the setup rather than testing the poster.
- **P4** (revealed pieces of the true answer reduce annealing cost more than satisfiable random fixes do; per cell, at every fraction > 0 and every size). Definition below.

## 5. Revealed-records arm (amended per room: Chemist, Mathematician, Philosopher)
For each selected H instance, and f ∈ {0.10, 0.25, 0.50}: k = floor(f·n); S = k variables chosen uniformly (seeded, `phaseB.py`), the SAME S in both arms.
- TRUE arm: fix S to its values in "the solution" (§1). Reduced formula by substitution only (satisfied clauses dropped, falsified literals deleted, NO unit propagation; free variables = n−k).
- RANDOM arm (Mathematician's same-instance control): fix the same S to uniformly random values. **Resample** (up to R_MAX = 200 draws) until a complete solver (Minisat22, 20,000-conflict screening cap) confirms the reduced formula is SATISFIABLE. A draw is rejected if an empty clause arises (trivially UNSAT), if CDCL proves UNSAT, or if CDCL is undecided at 20,000 conflicts (counted separately). If no draw is accepted in 200, the cell for that instance is UNAVAILABLE (the control cannot be built; that is itself a result).
- **Reported as its own table:** per (n,f): total draws, trivially-UNSAT, CDCL-proved UNSAT, undecided, UNSAT share, mean draws per accepted instance.
- Annealing on both arms with FMS (same parameters/cap), timed to first solution; annealing timeout on a CDCL-confirmed satisfiable formula = failure (cost = cap). UNSAT checks use CDCL only (annealing cannot prove UNSAT). Also report CDCL conflicts of both arms (secondary; both arms censored at the 20,000 screening cap because the random arm is selected by it).
- For every run: 2-clause and 3-clause densities (per free variable) and the 1-clause count left after fixing, tabulated (means by arm).
- **Disclosed selection effects:** (1) the random arm is conditioned on being CDCL-satisfiable within 20k conflicts, which favours easy random-fix formulas and so is conservative against P4; (2) only instances where a random fix exists are paired, so the evaluable cells are a subset (expected: mostly small n and f=0.10, because for large k almost every random fixing destroys satisfiability — a first-moment estimate suggests the chance falls roughly like 2^-(k·c)); (3) the chosen S is the same in both arms, so it is a paired design.
- **P4 cell rule:** a cell (n,f) is EVALUABLE if ≥ 20 instances are paired. In an evaluable cell: PASS iff median(true steps) < median(random steps) AND paired one-sided Wilcoxon signed-rank (alternative: true < random) p < 0.05 / (number of evaluable cells) (Bonferroni, count fixed after the run but rule fixed now); NS if median true < median random but not significant; FAIL otherwise. UNAVAILABLE cells are untested.
- **P4 verdict:** SURVIVED iff every one of the 18 cells is evaluable and PASS. KILLED iff ≥1 cell evaluable and none PASS ("records act just as a smaller problem" – will be reported in those words). MIXED if some PASS and some not, or all evaluable cells PASS but some are UNAVAILABLE. INCONCLUSIVE if no cell is evaluable.

## 6. Smoke tests and peeks (disclosed)
Run on non-scored stream 999 BEFORE lock; outputs not kept (scripts `smoke.py`, `smoke2.py`, `smoke3.py`; `smoke_out/` ignored):
- FMS with η ∈ {0.3, 0.4, 0.5} at n=100 (8 candidates) and n=200 (10 candidates): all solved quickly, differences within noise on ≤4 instances; I kept the literature value 0.4 (I saw all three numbers; this is not a clean blind choice but no choice was data-driven).
- n=400: Minisat22 6 candidates (all undecided at 3M conflicts) → drop of n=400 (§1). n=250/300: Minisat22 vs Cadical153 timings on 6 candidates each → filter design. n=300: FMS on 3 SAT candidates ×3 seeds (≈10^4–10^7 steps, 0.002–4 s) → step cap 5·10^8.
- A tiny end-to-end pipeline test on stream 999 (n=50,100; 4 instances each) and a synthetic check that `fit_decide` labels exp(0.03n) EXPONENTIAL and n^3 POLYNOMIAL. No scored data seen.

## 7. Amendments
Changes after lock are dated entries below, committed before the scored run; none yet.

## 8. Hash manifest of locked code (sha256, first 16 hex)
- `common.py` 828ce8307651c02c
- `config.py` a0973ad993d4febc
- `fms.c` a18a13e6914ee0c3
- `phaseA.py` 9a53056c15b4f25f
- `phaseB.py` cd4909a1fd005a44
- `analyze.py` 9355c846d397baa3
