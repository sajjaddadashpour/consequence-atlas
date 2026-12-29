# LOCK — Gaia DR4 asteroid inverse-square test (arXiv:2612.43910), daytime forge 2026-12-29

Written 2026-12-29 ~08:30 America/Regina BEFORE any code. Inputs are only the published abstract numbers.

Source: L. Perivolaropoulos (2026), "Reconstructing Solar Gravity between Mars and Jupiter with Gaia DR4 Asteroid Orbits", arXiv:2612.43910v1 (single author, unrefereed).
Published numbers used (IMPORTED from the abstract):
- differential fractional excess D_obs = f(2.7 AU) - mean[f(2.3), f(3.1)] = (-0.22 ± 3.69)e-10 (1σ formal)
- Gaussian-bump 95% limit on extra acceleration at 2.7 AU (σ_r = 0.20 AU): 3.12e-13 m/s² (alternatives 2.8–9.1e-13)
Constants (IMPORTED): GM_sun = 1.32712440018e20 m³/s², AU = 1.495978707e11 m, MOND a0 = 1.2e-10 m/s², Pioneer anomaly size a_P = 8.74e-10 m/s² (Anderson et al. 1998).

Definitions: g_N(r) = GM/r². Fractional excess f(r) = δg(r)/g_N(r).
For a constant added acceleration δg = A (r-independent): f(r) = A r²/GM, so
D_A = (A AU²/GM)·(2.7² − (2.3² + 3.1²)/2)   [DERIVED; not absorbed by the GM fit because f ∝ r² is not constant]

Predictions (pass/fail, locked):
- P1 (internal consistency): f95 = 3.12e-13 / g_N(2.7 AU) lies within [0.2, 5] × (1.96 × 3.69e-10). Different statistics, so loose.
- P2 (MOND, "simple" interpolation ν(y)=1/2+sqrt(1/4+1/y), no external-field effect; ASSUMED): large-y tail gives δg ≈ a0 constant. Predict |D_a0 − D_obs| / 3.69e-10 > 5, i.e. this dataset alone excludes the simple-ν tail at >5σ, and D_a0 < 0.
- P3 (MOND, "standard" μ(x)=x/sqrt(1+x²); ASSUMED): δg ≈ a0²/(2 g_N). Predict |D| / 3.69e-10 < 1 (untestable here).
- P4 (Pioneer-sized constant sunward acceleration): predict |D_P − D_obs| / 3.69e-10 > 5 (excluded; consistent with the known thermal explanation).

Caveats locked now: (a) assumes the paper's radial reconstruction is unbiased for a smooth r² fractional profile (ASSUMED); (b) EFE from the Galaxy and AQUAL curl terms ignored (ASSUMED); (c) planetary ephemerides already constrain these MOND tails, so a pass is a new independent dataset, not a new exclusion of MOND as a whole.
PRR relevance: none distinctive expected (tests GR/Newton limit only).
