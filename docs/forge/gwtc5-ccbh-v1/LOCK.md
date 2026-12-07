# LOCK — GWTC-5.0 population bound on cosmological coupling k (arXiv:2612.06749), overnight scan 2026-12-07

Locked 2026-12-07 ~01:30 CST, BEFORE reading the paper body/tables and before any code. Inputs below are ONLY from the abstract
(and from earlier atlas records, labelled).

## Source
Jie Wu, Mengfei Sun, Jin Li, "Population Constraints on Cosmological Coupling and Gas Accretion from Binary Black Hole Mergers in GWTC-5.0",
arXiv:2612.06749v1 (gr-qc, Monday 7 Dec 2026 listing).
Abstract numbers (IMPORTED): 259 mergers from GWTC-5.0; one-sided 95% upper limit on k drops from ~1.74 (O1–O3) to ~0.48 (with O4a+O4b);
combined posterior median k = 0.22, central 68% CI 0.09–0.37. GW231123: lower bound on accreted gas mass assuming k = 3 and minimum
birth-to-merger interval 50 Myr; median bound ~45 Msun at birth-mass cap 70 Msun, drops to zero at cap 150 Msun.
Comparison (IMPORTED, atlas a.prog.ccbh / reg.ccbh): Farrah et al. 2023 (arXiv:2302.07878) k = 3.11 +1.19 −1.33.
Atlas record a.test.forge-ccbh-k-scan (LOCK d54c33f, 2026-11-17): CCBH with k ≤ 2.5 KILLED as the dark-energy source.

## Definitions (ASSUMED/IMPORTED)
- CCBH mass law M(a) = M_birth (a/a_birth)^k (IMPORTED, Croker & Weiner 2019; Farrah 2023). Coupling keeps spin angular momentum J fixed (paper's model).
- Background: flat ΛCDM, Planck 2018 H0 = 67.66 km/s/Mpc, Ωm = 0.3111 (IMPORTED) for cosmic times.
- Comoving BH energy density ∝ a^(k−3) ⇒ effective equation of state w_eff = −k/3 (DERIVED from ρ ∝ a^(−3(1+w))).
- Gaussian approximation of the reported posterior: σ ≈ (0.37 − 0.09)/2 = 0.14 (ASSUMED; posterior may be skewed / truncated at k ≥ 0).
- GW231123 source-frame masses m1 ≈ 137, m2 ≈ 103 Msun, z ≈ 0.39 (IMPORTED from memory of LVK 2025, arXiv:2507.08219; to be checked against the paper and corrected if different).

## Locked predictions (tolerances fixed now)
P1. Internal consistency of the summary: 0.22 + 1.645 × 0.14 = 0.45 must match the reported 95% upper limit 0.48 within ±0.06.
P2. Tension with Farrah et al.: (3.11 − 0.22)/sqrt(1.33² + 0.14²) = 2.16σ; recomputation must give 2.16 ± 0.05, and it must be ≥ 2.0 (i.e. k ≈ 3 disfavoured at ≥ 2σ even against the
    wide Farrah error). KILLED if < 2.0σ.
P3. Dark-energy reading: at the 95% upper limit k = 0.48, w_eff = −0.16 ≥ −0.2 — so the GWTC-5 bound (if right) rules out CCBH as the w ≈ −1 source, consistent with our
    2026-11-17 forge (k ≤ 2.5 KILLED as DE). SURVIVED if w_eff(k95) > −0.2 and the paper's k = 3 lies above its own 95% bound.
P4. Small-but-not-negligible growth: at the median k = 0.22, a BH born at z = 2 and merging at z = 0.2 grows by ((1+2)/(1+0.2))^0.22 = 1.22 (+22%), i.e. > 10%.
    SURVIVED if computed growth is in [1.15, 1.30]. And k > 0 is preferred at only ~1.6σ (0.22/0.14 = 1.57; tolerance ±0.2): SURVIVED if the paper does NOT claim a detection of k > 0.
P5. Minimum-delay coupling is tiny: for k = 3 and a 50 Myr birth-to-merger interval ending at z ≈ 0.39, the growth factor (a_m/a_b)^3 lies in [1.005, 1.03]. Hence at cap 70 Msun the
    required accreted mass is bounded above by m1 + m2 − 2×70 ≈ 100 Msun, and the paper's 45 Msun must satisfy 0 ≤ 45 ≤ 100; at cap 150 both components (< 150) need no gas,
    so a zero bound is expected. SURVIVED if all three hold with the paper's GW231123 masses.

Verdict scale: SURVIVED / KILLED / REDUCES-TO-KNOWN / NOT-TESTABLE-YET / UNSCORED. Expected overall physics label: REDUCES-TO-KNOWN (Friedmann cosmology + the
CCBH mass law); the full hierarchical inference cannot be redone tonight (no GWTC-5 posterior samples pulled; compute budget).
