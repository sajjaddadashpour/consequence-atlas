# RESULTS — Gaia DR3 quasar proper-motion bound on the nHz GW background (arXiv:2612.00258)

Paper: C. R. Contaldi & G. Mentasti, arXiv:2612.00258v1 [gr-qc], listed Wed 2 Dec 2026 (v1 dated 30 Nov). https://arxiv.org/abs/2612.00258
LOCK commit 6af3e4c (before any code). Test + output commit 1ca0177. Code: test.py (runs in ~12 s, numpy/scipy only). Raw output: output.txt.

## What the paper claims (IMPORTED, quoted)
- Quaia (1 295 502 Gaia DR3 quasar candidates), E/B decomposition of proper motions. Decoupled quadrupole
  C2E = 24.2, C2B = 7.0 µas² yr⁻² (Eq. 26) → face value Ω_GW = 6.8e-2, h_c = 2.0e-11.
- 95% bound with the background's sampling variance: Ω_GW < 1.8e-1, h_c < 3.3e-11 at f_c = 1/T = 11.35 nHz (Eq. 27).
  Old-style "realised power" limits: 0.088 (E+B) and 0.046 (2B), vs literature 0.087 (Jaraba+23) and 0.023 (Darling 2025).
- Statistical floor σ(Ω) = 2.4e-3 (Eq. 28): the measured quadrupole is ×28 above it, so DR3 is systematics-limited.
- The excess violates E = B at 3.0σ, is odd under the antipodal map (scan-circle errors), and appears with the same
  amplitude in CRF3 quasars not in Quaia → an astrometric-solution systematic, not a GW signal.
- DR4 forecast σ(Ω) = 2.4e-4 at 5.85 nHz, reachable only if the systematic is reduced.

## Results against the lock (all numbers are real outputs of test.py)
| P | What | Result | Score |
|---|------|--------|-------|
| P1a | sky-mean ⟨abs(δn)²⟩ for h_ij h^ij = 2 | 0.166667 (+ and ×), ratio to 1/6 = 1.00000 | SURVIVED (DERIVED) |
| P1b | C_ℓ^E = C_ℓ^B, ℓ=2..8 | E/B = 1.00000 at every ℓ | SURVIVED |
| P1c | no dipole | C1/C2 = 5.7e-13 | SURVIVED |
| P1d | C_ℓ/C_2 = 144/[(ℓ−1)ℓ²(ℓ+1)²(ℓ+2)] | 0.100000, 0.020000, 0.005714, 0.002041 (ℓ=3..6) = prediction to 6 digits | SURVIVED |
| P1e | ℓ=2 share of power = 5/6 | analytic (ℓ≤2000) 0.833333; sim (ℓ≤8) 0.834879 (+0.19%, truncation) | SURVIVED |
| P2 | fitted-slope response R = 3j1(u)/u | lstsq fit 0.93965/0.77402/0.30392 vs formula 0.93966/0.77404/0.30396 at fT = 0.25/0.5/1 | SURVIVED |
| P2-iii | abs(1−R) ≤ 0.06 for fT ≤ 1/4 | max 0.0603 | KILLED as written (paper's "within 6%" is 6.03%, a rounding) |
| P3a | H0 | 2.2685e-18 s⁻¹ = 14.766 µas/yr | SURVIVED |
| P3b | face value | Ω = 0.0683, h_c = 2.037e-11, rms quadrupole 3.523 µas/yr | SURVIVED |
| P3c | f_c month convention | 30-day months: 11.347 / 5.845 nHz (match); Julian months: 11.184 / 5.761 nHz (no) | SURVIVED (prediction that 30-day months are used) |
| P3d | h_c bound | 3.307e-11 (Ω=0.18), 3.288e-11 (0.178) | SURVIVED |
| P3e | narrow-band | h_c(1 nHz) = 3.760e-10, h_c(1 pHz) = 3.731e-7, R(1)⁻² = 10.82, Ω(f_c) < 1.927 | SURVIVED |
| P3f | Eq. 32 | h_c(0.4 nHz) = 9.340e-10, h0 = 1.477e-9; floor h0 = 1.715e-10 | SURVIVED |
| P3g | floor ratios | 28.47, 74.17; floor h_c = 3.818e-12 | SURVIVED |
| P3h | literature rms speeds; (5C)^½ | 3.976, 2.088, 2.044 µas/yr; 5.916 (B), 11.000 (E) | SURVIVED |
| P4a | (Cobs−N)/q05 shortcut → 0.178 within 3% | 0.1697 (−4.6%); Cobs/q05 alone gives 0.1822 (+2.4%) | KILLED (shortcut ≠ their simulation-calibrated number; bound itself not affected) |
| P4b | scaled-χ² q05 (ν=8.7) = 0.375 ± 0.015 | 0.3615 (Δ = −0.0135) | SURVIVED (marginal) |
| P4c | "63% cosmic variance of C2" vs own ν_eff | √(2/8.7) = 0.479, √(2/7.3) = 0.523; 63% = √(2/5) | KILLED as locked (labelling inconsistency: 63% is the full-sky single-spectrum value, not their E+B ν_eff ≈ 48%) |
| P4d | ℓ=2 alone gives floor to 1.0% | 0.987% | SURVIVED |
| P5 | Table II I(n), shares, Ω_c | I = 8.6716, 1.0324, 0.5999, 0.2630, 0.1816, 0.1520 (paper 8.67, 1.032, 0.600, 0.263, 0.182, 0.152); shares 0.15/1.42/2.67/8.03/15.76/29.98% (paper 0.1/1.4/2.7/8.0/15.8/30.0); Ω_c 0.0205/0.172/0.297/0.677/0.980/1.171 | SURVIVED (all within tolerance) |
| P6 | PTA context (NANOGrav-15 A = 2.4e-15, γ = 13/3) | h_c(11.35 nHz) = 4.76e-15 → Ω = 3.73e-9; DR3 bound / PTA = 4.8e7; DR4 σ / PTA(5.85 nHz) = 1.0e5 | SURVIVED |

Verdict rule (LOCK): P1, P2 (main), P5 hold; P3 12/12 sub-items hold → machinery reproduces.

## Verdict: REDUCES-TO-KNOWN
The astrometric response my own code derives from the Book–Flanagan deflection formula (Eq. 1) is exact: E = B at every ℓ,
no dipole, C_ℓ ∝ 1/[(ℓ−1)ℓ²(ℓ+1)²(ℓ+2)], 5/6 of the power in the quadrupole, sky-mean ⟨abs(δn)²⟩ = h_ij h^ij/12. The
fitted-slope response, the whole Ω ↔ h_c ↔ µas/yr arithmetic chain, the narrow-band and power-law (Table II) bounds all
reproduce. Three small KILLs are bookkeeping, not physics: the "(Cobs−N)/q05" shortcut gives 0.170 not 0.178 (their number
comes from full simulations); the "63% cosmic variance" is √(2/5), not their own ν_eff = 8.7 (√(2/8.7) = 48%); "within 6%" is 6.03%.

Plain meaning: Gaia can in principle see the same nanohertz gravitational-wave hum the pulsar arrays report, through a
tiny shimmer of distant quasars. Today it is ~50 million times too weak to see what the pulsars see (Ω ≈ 4e-9 vs bound 0.18),
and even Gaia DR4 (forecast 2.4e-4) stays ~100 000 times short. The paper's own measured quadrupole is a Gaia scanning
systematic, not a wave.

## Not tested (UNSCORED / NOT-TESTABLE-YET offline)
- The data-side numbers (C2E = 24.2, C2B = 7.0, E≠B at 3.0σ, antipodal parity, CRF3 replication): would need the
  Quaia + Gaia DR3 proper-motion catalogue and a cut-sky pseudo-C_ℓ pipeline; skipped for compute budget. Their pipeline
  is public (github.com/contaldi/GAIA-Analysis), so this is testable later.
- q05 = 0.375 from their 10⁴ cut-sky simulations: only checked against a scaled-χ² model (0.3615).
- DR4 forecast 2.4e-4 (needs their epoch-astrometry simulator).

## Labels
- DERIVED: P1 (own VSH quadrature of Eq. 1, 40 000 Fibonacci points), P2 (own least-squares fit), P5 (own integral).
- IMPORTED: Eq. 1 (Book & Flanagan 2011, arXiv:1009.4192), C2E/C2B/N/q05/ν_eff/T from the paper, NANOGrav-15 amplitude.
- ASSUMED: scaled-χ² model for q05 (P4b); H0 = 70 km/s/Mpc as in the paper.
- CONJECTURE: none of mine; the paper's systematic-origin reading is their inference (3.0σ), recorded as such in the card.

## Atlas
Existing set q.physics.nanohertz-gwb (x.physics.nanohertz-gwb-question + 3 rivals + other) covers PTAs only; no card
covers the astrometric channel → new card x.physics.gwb-astrometric-channel (related to the question card, not a rival).

## Timing note
The LOCK header says "01:40 CST"; that was a guess written before committing. True LOCK commit time per git is
01:12:53 CST (6af3e4c), before test.py existed. LOCK.md left unedited.
