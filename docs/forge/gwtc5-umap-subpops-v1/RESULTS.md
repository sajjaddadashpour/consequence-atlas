# RESULTS — GWTC-5.0 UMAP subpopulations (arXiv:2612.39814v1)
Run: 2026-12-29 ~01:30 America/Regina. LOCK b53d358 committed before any code. Code: check.py; raw output: output.txt (real run, python3).

## Paper's numbers (IMPORTED from Table 1, pooled-posterior medians)
| group | N | Mc | m1 | m2 | q | z |
|---|---|---|---|---|---|---|
| Extreme Low Mass | 4 | 5.84 | 8.7 | 5.3 | 0.60 | 0.09 |
| Low Mass Bridge (GW240925) | 1 | 6.94 | 9.2 | 6.99 | 0.76 | 0.06 |
| Low Mass | 48 | 8.4 | 12.9 | 7.4 | 0.58 | 0.15 |
| Low q, High chi_eff (GW241011? single-event) | 1 | 9.09 | 19.5 | 6.04 | 0.31 | 0.04 |
| Low Mass, Low chi_eff (single-event) | 1 | 9.86 | 14.7 | 8.9 | 0.61 | 0.14 |
| Intermediate Mass | 32 | 15.2 | 24.4 | 13.6 | 0.61 | 0.21 |
| High Mass | 171 | 31 | 45 | 30 | 0.68 | 0.39 |
| Extreme High Mass (GW231123) | 1 | 106 | 132 | 112 | 0.86 | 0.27 |
(Which single-event row is which outlier event is our reading, not stated in Table 1 itself; not scored.)

## Scored predictions
- P1 chirp identity (tol 10%): SURVIVED. Max deviation +3.46% (Intermediate Mass), +2.76% (High Mass); all single/narrow groups <= 0.61%. The larger deviations are in the broadest groups, as expected from medians of a nonlinear function [DERIVED].
- P2 q identity: SURVIVED. Max -8.6% (Intermediate Mass, tol 25%); single-event rows <= 0.8%.
- P3 bookkeeping: SURVIVED. 4+1+48+1+1+32+171+1 = 259, exactly the abstract's 259.
- P4 component-peak mapping: SURVIVED. m1 at Mc=8 (q=0.58) = 12.16 vs 12.9 (-5.8%); m1 at Mc=30 (q=0.68) = 41.94 vs 45 (-6.8%). Equal-mass: 8/0.8706 = 9.19 vs IMPORTED ~10 peak (-8.1%); 30/0.8706 = 34.46 vs ~35 (-1.5%). So the paper's two big chirp-mass groups are the familiar ~10 and ~35 Msun features of the LVK parametric fits, seen agnostically.
- P5 selection scaling (non-trivial): SURVIVED. z_med increases monotonically with Mc across the three N>=10 groups (0.15, 0.21, 0.39). z(High)/z(Low) = 2.600 vs (Mc ratio)^{5/6} = 2.969, obs/pred = 0.876 (tol factor 1.5). Info: IM/LM obs 1.400 vs 1.639; HM/IM obs 1.857 vs 1.811. The undershoot at the top is in the direction expected from cosmological volume and redshifted-mass effects [ASSUMED interpretation, not tested].
- P6 Table 2 internal consistency: SURVIVED. R_k=25 strictly descending; local-rank ordering implied by R_k=1 values = [1,2,4,3,5] = stated; GW190521 (rank 10) and GW240925 (rank 21) ordering consistent.

## Verdict: REDUCES-TO-KNOWN, 6/6 SURVIVED
The published group summaries obey the leading-order GR chirp-mass definition, the q convention, the abstract's event count, and the expected Malmquist-type horizon scaling z ∝ Mc^{5/6} to within 13%. The new content (UMAP/HDBSCAN groups, the 4-event Extreme Low Mass hint at Mc ~ 5.8, intermediate group with broad q, sign flip of the q-chi_eff correlation between low and high mass in hierarchical inference) is NOT reproduced: we do not have the posterior samples and did not re-run UMAP or the hierarchical inference.

Scope/labels:
- IMPORTED: chirp-mass formula, horizon scaling D_h ∝ Mc^{5/6}, LVK parametric peaks ~10 and ~35 Msun.
- ASSUMED: medians commute with nonlinear functions to within the tolerances; z ∝ D_L.
- CONJECTURE (paper's, not ours): the groups track a shift from isolated-field to dynamical formation along chirp mass; the Extreme Low Mass group is partial-fallback isolated binaries. The paper itself says many seeds with the same hyperparameters do not find an Intermediate Mass group, so that group is seed-sensitive.
- PRR relevance: none distinctive. This is GR + population astrophysics; it does not test any PRR-specific claim. No PRR prediction was attempted.

## Honest caveat
LOCK was written after reading the abstract, Table 2 and 6 of 8 Table 1 rows (no code run). The checks are identities and a standard selection scaling, so prior sight of the numbers cannot have tuned them much, but it is not a blind test.
