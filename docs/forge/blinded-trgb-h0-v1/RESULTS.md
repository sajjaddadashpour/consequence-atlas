# RESULTS — 2026-12-04 forge: blinded TRGB-calibrated SN Ia H0 (arXiv:2612.05932v1)

Paper: Dhawan, Müller-Bravo, Galbany, Goobar, Freedman, Jang, Townsend, Johansson, Madore, Popovic, Rigault, Grayling,
"How Uncertain is H0?" (arXiv v1, 3 Dec 2026; draft dated 4 Dec 2026). LOCK commit fe9b332 before any code. test.py → output.txt;
posthoc.py → posthoc_output.txt (written after seeing Table 9 caption and Sect. 8.5; labelled post-hoc).

## What the paper claims (IMPORTED, quoted)
- 27 SNe Ia in 23 hosts with blinded TRGB distances (Jang et al. 2026) calibrate 153 Hubble-flow SNe (z < 0.06 Foundation / 0.03 others).
- Fiducial (SALT2): H0 = 68.65 ± 0.98 (stat) ± 1.21 (sys, SN) ± 1.2 (sys, TRGB) km/s/Mpc; "0.6σ agreement" with Planck ΛCDM.
- Fitter swaps span 66.99 (SNooPy) to 69.10 (BayeSN); low-c vs high-c split ΔH0 1.89 (SALT2) / 2.99 (Dovekie).
- Matching SH0ES samples moves H0 up: 70.37 (16 SH0ES calibrators), 70.86 (both rungs), 71.45 (Cepheid distance centres),
  72.05 (Pantheon+ standardized mags + covariance). SH0ES-only hosts (no TRGB): 74.33 ± 1.23 from released data.
- Sect. 8.5: fixing (q0, j0) = (−0.283, −0.45) from DESI+DES+CMB lowers H0 by 0.3 to 68.35.

## Scored predictions (locked)
- P1 SURVIVED (DERIVED): sqrt(0.98²+1.21²+1.2²) = 1.9658 → 1.97 (Table 9: 1.97).
- P2 SURVIVED: tension vs Planck 0.6162σ (Table 9: 0.61).
- P3 SURVIVED: tension vs SH0ES 1.9739σ, inside [1.8, 2.1] (Table 9 "σ from SH0ES": 1.97).
- P4 SURVIVED: inverse-variance average of 68.65 ± 1.97 and 74.33 ± 1.23 = 72.737 ± 1.043 (locked 72.7 ± 0.2, σ 1.05 ± 0.05), so the
  paper's "simple combination 72.59 ± 2.7" is not an IV average (the paper itself says it avoids IV). Post-hoc: neither a plain mean
  (71.49) nor IV with 1.2 TRGB-like sys added to the SH0ES subset (71.88 ± 1.30) reproduces 72.59 ± 2.7 either. UNSCORED: how 72.59 ± 2.7
  was formed is not stated; the paper calls it "an illustration only".
- P4b SURVIVED: 72.59 ± 2.7 is 1.89σ from Planck ("1.9σ") and 0.16σ from SH0ES ("0.2σ").
- P5 SURVIVED (DERIVED): switching (−0.55, 1) → Planck-ΛCDM q0 = −0.5275, j0 = 1 shifts H0 by at most −0.046 km/s/Mpc for one SN at z ≤ 0.06
  (< 0.10 locked). Truncation of Eq. 12 vs exact flat-ΛCDM dL at z = 0.06: −0.0004% (< 0.3% locked). Their fixed q0 = −0.55 differs from
  exact ΛCDM dL by +0.067% at z = 0.06.
- P6 SURVIVED as a consequence: on this ladder the Planck–local gap is 0.6σ, not ~5σ. The tension is calibrator/sample-dependent at the
  ladder level, which the atlas card does not say.

## Post-hoc checks (after lock)
- All 10 Table 9 Nσ entries reproduce with the Nσ definition to ±0.01 (worst: Pantheon+ row vs Planck 2.367 vs table 2.36).
- Bookkeeping slip: the Table 9 caption says each H0 error includes "the local SN systematic of 1.21 in quadrature". stat ⊕ SN-sys is
  1.557. The tabulated 1.97 needs the 1.2 TRGB systematic too (1.966). The numbers are right and the caption understates what is included.
- Sect. 8.5 reproduced in sign and size: (q0, j0) = (−0.283, −0.45) gives ΔH0 = −0.20 (z 0.023), −0.26 (0.03), −0.34 (0.04), −0.49 (0.06).
  The paper's −0.3 matches a sample-weighted z of about 0.035. I don't have their per-SN redshifts, so I can't do the weighting exactly (UNSCORED).

## Verdict
REDUCES-TO-KNOWN. The paper's arithmetic and cosmography hold up wherever I could check them. Physically, a careful blinded TRGB
ladder lands at 68.65 ± 1.97, consistent with Planck (0.6σ) and 2.0σ from SH0ES. Most of the gap from 68.65 to 72.05 opens step by step as
the sample, the distance centres and the SN standardization are swapped toward SH0ES's choices. This is one new preprint (v1) from the
CCHP-linked TRGB group, and SH0ES disputes TRGB-based lows. So the atlas should treat "the Hubble tension is real at 5σ" as CONTESTED, and
should not count this paper as settling it. Nothing here bears on PRR: the result is a measurement-systematics story with no
new-physics dial.
