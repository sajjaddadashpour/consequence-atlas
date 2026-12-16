# RESULTS — 2026-12-13-0100-bound-g-two-loop

Item: arXiv:2612.15584v1, Czarnecki & Puchalski, "Two-loop corrections to the bound-electron g factor". LOCK 55bbf6f (01:11:10 CST) committed before code. Not blind (paper read first; rough mental estimate made; disclosed in LOCK).
Code: check.py (python3, standard library). Raw output: output.txt. All numbers below are copied from that output.

| # | Prediction (locked) | Real output | Verdict |
|---|---|---|---|
| P1 | Table II residuals round to -6.7 / +2.0, sigma to 1.1 (x1e-10) | -6.650000550 / +2.030000612; sigma 1.0827 | SURVIVED |
| P2 | Si theory shift from Table I formula = -8.80e-10 within 5% | computed -8.8020e-10 vs table -8.8000e-10; ratio 1.00023 | SURVIVED |
| P3 | carbon-propagated exp shift = -1.2e-11 within 0.4e-11 | computed -1.1884e-11 vs table -1.2000e-11; diff 1.2e-13 | SURVIVED |
| P4 | new residual < 2 sigma, old > 5 sigma | 1.88 sigma (new), 6.16 sigma (old) | SURVIVED |
| P5 | b62 - b62_SESE = 128/135 | 128/135 (exact) | SURVIVED |

Breakdown for Si (Z = 14, L = 4.56237), DERIVED from the locked formula: cubic log (b63) -6.905e-10; quadratic self-energy log -3.220e-10; light-by-light log change +1.785e-10; light-by-light constant -4.62e-11. Total -8.802e-10. The new cubic log dominates.
Carbon (Z = 6): -1.192e-11 total, i.e. ~74x smaller than silicon (the (Z alpha)^6 L^3 scaling), which is why carbon is the better electron-mass anchor.

What this shows (DERIVED): the paper's Table II is exactly reproduced from its own Table I coefficients plus the earlier light-by-light coefficient of Czarnecki, Piclum & Szafron 2020 (28 pi/135 in our L convention, i.e. the new paper doubles it). Our reading of which terms were added (ASSUMED in LOCK) is therefore confirmed by a 0.02% match. It also confirms that the carbon-based electron-mass inference moves the "experimental" silicon value by about the carbon shift.
What this does NOT show: we did not re-derive any loop coefficient (b63, b62, b51, b50 are IMPORTED). The remaining single-log and constant two-loop terms at (Z alpha)^6 are uncalculated and not in the error budget (paper's own statement); the 1.9 sigma residual could move once they are known. Single v1 preprint, not refereed.

PRR angle: none claimed. This is QED, and it reduces to known physics. Value for the atlas: it is the precision test that fixes the electron mass (CODATA 2022 uses 12C5+ and 28Si13+), an anchor every 'stable atoms' stage card silently leans on.

**Verdict: REDUCES-TO-KNOWN** (5/5 locked checks SURVIVED; not blind).

## Review note (2026-12-13, after Philosopher's comment in the TOE room)
Wording: where this record says "confirmed" or "confirms" above, read "reproduced". The 5 checks rebuild the paper's arithmetic from its own coefficients; they are not an independent test of the physics (loop coefficients IMPORTED, test not blind). The text above is left as committed in 57738b3.
Selection caution (CONJECTURE about risk, not a charge against the paper): the silicon 6-sigma gap was known (Sturm et al. 2011, Phys. Rev. Lett. 107, 023002 and later analyses) before these terms were computed, and corrections that close a known gap tend to be sought harder and accepted faster (cf. Collins, Changing Order, 1985). Recheck when an independent group recomputes b63 and the light-by-light log.
