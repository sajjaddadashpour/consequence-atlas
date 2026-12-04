# LOCK — 2026-12-04 01:00 overnight forge: blinded TRGB-calibrated SN Ia H0

Paper: arXiv:2612.05932v1, "How Uncertain is H0?: A blinded estimate from the Type Ia supernova distance ladder and consistency
with the standard cosmological model" (companion TRGB paper: Jang et al. 2026). PDF in papers/h0.pdf, text papers/h0.txt.

Honesty note: before writing this lock I grepped the text and saw these numbers: fiducial H0 = 68.65 ± 0.98 (stat) ± 1.21 (sys, SN)
± 1.2 (sys, TRGB); Table 9 row "68.65 ± 1.97, 0.61, 1.97"; "0.6σ agreement" with early universe; SH0ES 73.04 ± 1.04; Planck 67.4 ± 0.5;
SH0ES-only subset 74.33 ± 1.23; "simple combination gives 72.59 ± 2.7 ... within 1.9σ of Planck and 0.2σ of SH0ES"; Eq. 13/14
(log H0 = (M_B + 5 a_B + 25)/5, cosmographic intercept with q0 = −0.55, j0 = 1, z < 0.1). I have NOT yet read Table 9's column headers,
Section 8.5 (impact of q0, j0), or the Hubble-flow redshift distribution. P1–P3 are therefore arithmetic-consistency checks, not blind.

## Definitions (locked)
- IMPORTED: Planck 2018 ΛCDM H0 = 67.4 ± 0.5; SH0ES 73.04 ± 1.04 (Riess et al. 2022); Ωm = 0.315 (Planck 2018) → ΛCDM q0 = 3Ωm/2 − 1 = −0.5275, j0 = 1.
- Tension Nσ = |ΔH0| / sqrt(σ1² + σ2²) (Gaussian, independent errors). ASSUMED to be the paper's convention.
- Total error = quadrature sum of stat, SN-sys, TRGB-sys. ASSUMED to be the paper's convention.
- Eq. 14 intercept a_B(z; q0, j0) = log10(cz[1 + (1−q0)z/2 − (1−q0−3q0²+j0)z²/6]) − 0.2 m_B. IMPORTED from paper.

## Predictions (locked, with tolerances)
- P1: sqrt(0.98² + 1.21² + 1.2²) = 1.97 within ±0.01 (paper Table 9 total). 
- P2: tension vs Planck = 0.61σ within ±0.03.
- P3: tension vs SH0ES 73.04 ± 1.04 lies in [1.8, 2.1]σ (my pre-computation-free guess from Table 9 second number 1.97, column meaning unknown).
- P4 (CONJECTURE-risky): the "simple combination 72.59 ± 2.7" is NOT an inverse-variance average of 68.65 ± 1.97 and 74.33 ± 1.23.
  I predict an IV average gives mean 72.7 ± 0.2 and σ 1.05 ± 0.05, i.e. σ off from 2.7 by > 1. KILLED if an IV average reproduces 72.59 ± 2.7 to ±0.1.
- P4b: the quoted "1.9σ of Planck" and "0.2σ of SH0ES" follow from 72.59 ± 2.7 by the Nσ definition, each to ±0.1.
- P5 (DERIVED test of their cosmography): switching (q0, j0) from (−0.55, 1) to Planck ΛCDM (−0.5275, 1) shifts H0 by |ΔH0| < 0.10 km/s/Mpc
  for any single Hubble-flow SN at z ≤ 0.06, and the third-order truncation error of Eq. 12 vs exact flat ΛCDM dL is < 0.3% in dL at z = 0.06.
- P6 (atlas consequence, DERIVED from P2/P3 if they survive): with this ladder, the Planck–local discrepancy is < 1σ, so the atlas
  statement "Local H0 ≈ 73 vs CMB ≈ 67 at ~5σ" is calibrator-dependent; the card must say the tension is contested at the ladder level.

Verdict scale: SURVIVED / KILLED per prediction; overall REDUCES-TO-KNOWN expected (no PRR physics enters).
