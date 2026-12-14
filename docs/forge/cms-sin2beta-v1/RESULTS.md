# RESULTS — CMS sin 2β in B0(s) → J/ψ K0S (arXiv:2612.15107), overnight scan 2026-12-10

LOCK commit 41beb61 (2026-12-10 01:17:07 CST), sha256 of LOCK.md f83807e4ba03a65913eadd8c433467ea74733dde4d5d98daae8346d51b53b57a.
Test: python3 test.py → output.txt (below). Not blind: paper results section read before locking (see LOCK honesty note).

## Real output (output.txt)
~~~
P1: S_B0 total 0.01581 (lock 0.0158); C_B0 total 0.01253 (lock 0.0125) -> SURVIVED
P2: Table 4 syst quadrature 0.00938; with <1e-3 entries = 0.001: 0.00954 (quoted total 0.009) -> SURVIVED
P3: sigma CMS 0.0158 vs UTfit 0.029, CKMfitter sym 0.0195; ratio to LHCb 0.014 = 1.129 -> SURVIVED
P4: CMS vs HFLAV 0.712+-0.011: 0.052 sigma; vs PDG2024 WA 0.709+-0.011: 0.104 sigma -> SURVIVED
P5: CMS vs LHCb 0.726+-0.014: 0.710 sigma; CMS vs Belle II 2026 0.735+-0.0255: 0.800 sigma -> SURVIVED
P6: CMS vs UTfit 0.768+-0.029: 1.726 sigma; vs CKMfitter 0.757 (+0.012 -0.027, lower used): 1.470 sigma; CMS below both: True -> SURVIVED
P7: B0s S: previous 0.41 / CMS total 0.1903 = 2.155 -> SURVIVED
P8: C_B0 vs 0: 0.878 sigma; S_B0s -0.06 vs tree SM -0.04: 0.105 sigma -> SURVIVED
P9: IV without CMS 0.7123 +- 0.0104 (chi2 5.23/3); with CMS 0.7119 +- 0.0087 (chi2 5.23/4) -> SURVIVED
P10: updated average vs UTfit: 1.853 sigma; vs CKMfitter sym: 2.112 sigma -> SURVIVED
~~~

## Scoring
| # | check | label | verdict |
|---|---|---|---|
| P1 | total errors in quadrature | DERIVED | SURVIVED |
| P2 | Table 4 systematic sum | DERIVED | SURVIVED (0.00938 vs 0.009; the three "<10⁻³" rows add little) |
| P3 | precision vs fits and LHCb | DERIVED | SURVIVED (1.13× LHCb error: comparable) |
| P4 | vs HFLAV 0.712 and PDG 2024 0.709 | DERIVED | SURVIVED (0.05σ, 0.10σ) |
| P5 | vs LHCb 0.726 and Belle II 2026 0.735 | DERIVED | SURVIVED (0.71σ, 0.80σ) |
| P6 | vs SM-based CKM fits 0.768 / 0.757 | DERIVED+ASSUMED (side-facing error for CKMfitter) | SURVIVED (1.73σ, 1.47σ; below both) |
| P7 | B0s "factor of two" | DERIVED | SURVIVED (2.155) |
| P8 | C vs 0; S_B0s vs tree SM | DERIVED | SURVIVED (0.88σ; 0.11σ) |
| P9 | naive IV average adding CMS | DERIVED+ASSUMED (no correlations) | SURVIVED (0.7119 ± 0.0087) |
| P10 | updated average vs SM fits | DERIVED | SURVIVED (1.85σ, 2.11σ) |

10/10 SURVIVED. Overall verdict: **REDUCES-TO-KNOWN**. Standard-Model quark-sector CP violation (one CKM phase). Nothing here is
PRR-specific, and no PRR prediction is available from these summary numbers.

## Notes
- The naive average moves from 0.7123 ± 0.0104 (four experiments, Dec 5) to 0.7119 ± 0.0087 with CMS; the spread among experiments
  is unchanged (χ² 5.23). The "measured sin 2β below the CKM-fit value" pattern persists at about 2σ, driven by the fits' higher
  central values (0.757–0.768); CMS itself sits on the world average.
- Caveat: the naive IV average ignores correlations between experiments and penguin pollution of order 0.01 in S_B0 (paper, intro).
