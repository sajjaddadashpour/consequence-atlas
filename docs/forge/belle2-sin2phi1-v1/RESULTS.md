# RESULTS — Belle II sin 2φ1 (arXiv:2612.04684v1) — forge 2026-12-05-0100

LOCK commit dffd18c (before any code). Code: test.py → output.txt; post-hoc (not locked): posthoc.py → posthoc_output.txt.
All numbers below are copied from those outputs.

## Per prediction
| P | What | Output | Verdict |
|---|------|--------|---------|
| P1 | IV of Table II modes (stat) / total err | 0.7339 ± 0.0229; total 0.0255 (paper 0.735 ± 0.023) | SURVIVED (consistency; hand-estimated before lock) |
| P2 | Belle II vs PDG 2024 WA 0.709 ± 0.011 | 0.936σ | SURVIVED |
| P3 | Belle II vs Belle 2012 0.667 | +0.068, 1.870σ | SURVIVED |
| P4 | Belle ⊕ Belle II | 0.7016 ± 0.0182; ratio to LHCb Run1&2 σ 0.014 = 1.299 | SURVIVED ("comparable" is fair: 30% larger) |
| P5 | naive WA {BaBar, Belle, Belle II new, LHCb R1&2} | 0.7123 ± 0.0104; with old Belle II 0.7092 ± 0.0109 (PDG 0.709, +0.0002) | SURVIVED |
| P6 | CKM-fit sin2β from PDG ρ̄, η̄ | 0.7128 (β = 22.73°); Belle II 0.79σ away | SURVIVED (error 0.0116 is uncorrelated propagation, an overestimate; even with zero fit error the gap is 0.86σ) |
| P7 | J, exact standard parametrization | 3.1157e-5 (PDG 3.12e-5); δ = 65.73°, unitarity error 7e-18 | SURVIVED |
| P8 | Jarlskog–Shaposhnikov δ_CP at T = 100 GeV | 1.195e-19; η_B/δ_CP = 5.11e9 (T = 160 GeV: 4.2e-22, 1.4e12; mt(mt) variant 9.4e-20) | SURVIVED |
| P9 | stat scaling 0.035 × √(362/493) | 0.0300 vs observed 0.028 | SURVIVED (extra modes + KS→π0π0 beat pure luminosity scaling by ~7%) |
| P10 | |C|/σ_C | 0.200 | SURVIVED (no direct CPV, as SM expects) |

## Post-hoc (not locked, labelled)
- Mode consistency inside the paper: χ² = 5.42/2 dof stat-only (p = 0.067); 4.23/2 with syst (p = 0.12). J/ψKS (0.755) vs J/ψKL (0.643):
  1.79σ. Not significant, but the CP-even KL mode sits low; worth watching with more data.
- Four-experiment naive WA χ² = 5.23/3 (p = 0.16); a PDG-style scale factor S = 1.32 would widen ±0.0104 → ±0.0138. The Belle(0.667)–Belle II(0.735)
  step is the main contributor. Not a sign of new physics: all values are within ~2σ of each other and of the CKM fit.

## Labels
- IMPORTED: all measurements (paper Table II/III, abstracts of 1201.4643, 0902.1708, 2309.09728, 2402.17260), PDG 2024 CKM fit and WA,
  η_B, quark masses, the δ_CP formula (Jarlskog 1985; Shaposhnikov 1987; Gavela et al. 1994).
- ASSUMED: independence of experiments, quadrature errors, IV weighting (HFLAV correlates systematics; we don't). CMS 2026 PAS omitted (not public to me).
- DERIVED: every number in the table above.
- CONJECTURE: none used. No PRR element enters; this is Standard Model flavour physics.

## Verdict: REDUCES-TO-KNOWN
10/10 locked predictions SURVIVED. The new Belle II value 0.735 ± 0.025 agrees with the PDG world average (0.94σ) and with the CKM unitarity fit (0.79σ).
The Kobayashi–Maskawa picture of quark CP violation holds again. Atlas consequence (P8): the CKM phase is the *only* established CP violation, and its
dimensionless strength at the electroweak scale is ~1e-19, about 5e9 times too small for the observed matter excess (η_B = 6.1e-10). This quantifies
the "too little CP" clause that a.prog.ewbg asserts without a number, and it is a gap in the atlas: there was no card for quark-sector CP violation.
Caveat: δ_CP is a parametric, order-of-magnitude estimate (it assumes the T¹² normalization; better treatments still find ≪ 1e-10).
