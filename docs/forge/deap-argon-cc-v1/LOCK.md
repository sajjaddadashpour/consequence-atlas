# LOCK — DEAP-3600 first evidence of 8B solar-nu CC absorption on 40Ar (PRL 137, 231001)

Locked 2027-01-01 ~08:35 America/Regina, BEFORE any code ran. Not blind: I read the abstract first.
This is a cheap consistency check of published numbers, not a reanalysis.

## Source (IMPORTED)
DEAP Collaboration, "First Evidence of Neutrino Absorption on Argon Using 8B Solar Neutrinos in DEAP-3600", Phys. Rev. Lett. 137, 231001 (published 30 Nov 2026), doi:10.1103/ss4t-vqxr. Refereed.
Abstract numbers: exposure 7.29±0.05 t·yr; ROI 10.5–13.0 MeV; N_obs = 6 (5 single-peak + 1 double-peak); expected background b = 0.48 (+0.16/−0.15); background-only rejected at 4.0σ; sigma_CC = 4.0 (+2.0/−1.6 stat, +0.8/−0.7 sys) e-41 cm²; ratio to Bhattacharya et al. 2009 prediction = 2.4 (+1.3/−1.0).

## Definitions (locked)
- D1 Counting model ASSUMED: N ~ Poisson(b) under background-only. p = P(N ≥ 6 | b). Z = one-sided Gaussian quantile of p.
- D2 Background uncertainty ASSUMED Gaussian truncated at 0, sigma_b = 0.155 (half-width mean), marginalised by numeric integration (Cousins–Highland style).
- D3 Tension with theory: z_th = (R − 1)/sigma_low with R = 2.4, sigma_low = 1.0 (lower error, since the prediction sits below).

## Predictions (pass/fail locked)
- P1: Z from D1 at b = 0.48 is within 4.0 ± 0.3. Report also b = 0.33 and 0.64 (bounds).
- P2: Z from D2 (marginalised) is within 4.0 ± 0.3.
- P3: z_th < 2 (the cross-section excess over theory is NOT yet a significant tension). If z_th ≥ 2, it is a flagged anomaly.

No PRR-specific prediction is tested here.
