# LOCK — 2026-12-29 01:00 overnight forge
Paper: Gassert, Amsellem, Magaña Hernandez, Palmese, Poczos et al. (2026), "Identifying Subpopulations and Outliers in the GWTC-5.0 Binary Black Hole Merger Population With UMAP", arXiv:2612.39814v1 [astro-ph.HE], 24 Dec 2026. Single unrefereed preprint.

Honesty note: written after reading the abstract, Table 2, and the first 6 rows of Table 1 (Extreme Low Mass ... Intermediate Mass). The remaining Table 1 rows (High Mass groups, outlier rows) were NOT yet parsed. No code was run. The checks are physics/bookkeeping checks against published medians; we do not have the posterior samples, so we do not re-run UMAP/HDBSCAN.

## Definitions (locked)
- D1 chirp mass: Mc = (m1 m2)^{3/5} / (m1+m2)^{1/5}  [IMPORTED, leading-order GR quadrupole]
- D2 q = m2/m1 <= 1 [IMPORTED convention]
- D3 "group medians" = Table 1 pooled-posterior medians. Medians of nonlinear functions do not commute, so the identity checks carry a tolerance. [ASSUMED]
- D4 horizon scaling: for inspiral-dominated SNR, detector horizon distance D_h ∝ Mc^{5/6} (source-frame; IMPORTED). For a population roughly uniform in comoving volume up to the horizon, the median detected distance ∝ D_h. At z<~0.5 we take z ∝ D_L to first order. [ASSUMED; neglects redshifted-mass and merger/ringdown effects, which reduce the slope at high Mc]

## Predictions (locked, numeric tolerances)
- P1 Chirp identity: for every Table 1 row, Mc(m1_med, m2_med) agrees with the tabulated Mc median within 10%.
- P2 Mass-ratio identity: for every row with N_events >= 4, m2_med/m1_med agrees with tabulated q median within 25% (single-event rows: 15%).
- P3 Bookkeeping: sum of N_events over all Table 1 rows = 259 (abstract) exactly.
- P4 Component-peak mapping: using each major group's tabulated q, the implied primary mass at the abstract's chirp peaks (8 and 30 Msun) m1 = Mc (1+q)^{1/5} / q^{3/5} lies within 35% of the tabulated m1 median of the Low Mass and High Mass groups respectively; and the equal-mass mapping Mc/0.8706 lands within 15% of the IMPORTED parametric GWTC peaks ~10 and ~35 Msun.
- P5 Selection scaling (the non-trivial one): across groups with N_events >= 10, median z increases monotonically with median Mc; and z_med(High)/z_med(Low) lies within a factor 1.5 of (Mc_High/Mc_Low)^{5/6}. If the ratio falls below by more than 1.5x, KILLED (would indicate a non-volume-limited / redshifted-mass effect dominating).
- P6 Table 2 internal consistency: the stated italic local ranks (R_k=1) are consistent with the ordering of the R_k=1 values shown, and the R_k=25 values are listed in descending order.

Verdict classes: SURVIVED / KILLED / REDUCES-TO-KNOWN / NOT-TESTABLE-YET / UNSCORED.
PRR relevance: CONJECTURE only, none expected (this is GR + population astrophysics).
