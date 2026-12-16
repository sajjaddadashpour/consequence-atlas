# LOCK — 2026-12-13-0100-bound-g-two-loop

Item: arXiv:2612.15584v1 [hep-ph], A. Czarnecki & M. Puchalski, "Two-loop corrections to the bound-electron g factor" (v1, 2 Dec 2026 stamp, on Friday 11 Dec list; not refereed).
Why: precision bound-state QED is how the electron mass (CODATA) is fixed; the atlas has no precision bound-state QED card (gap flagged 2026-12-12).
Blindness: NOT blind. The paper (2 pages) was read in full before this LOCK, and a rough order-of-magnitude mental estimate of the Si shift (~ -7e-10) was made. Disclosed.

## Definitions (locked)
- IMPORTED: alpha = 1/137.035999177 (CODATA 2022). L = ln[(Z alpha)^-2].
- IMPORTED (paper Eq.1, Table I): g(2) = (alpha/pi)^2 [ (Z a)^5 (b51 L + b50) + (Z a)^6 (b63 L^3 + b62 L^2 + ...) ].
  b63 = -32/27; b62 = 151/45 - (64/9) ln2; b62_SESE = 65/27 - (64/9) ln2; b51(new) = 56 pi/135; b50_EH = -0.769918.
- IMPORTED (arXiv:2008.07550 abstract, Ref.[5]): old Delta g = -(a/pi)^2 (Z a)^5 (56 pi/135) ln(Z a)  =>  old b51 = 28 pi/135 (DERIVED, since ln Za = -L/2).
- ASSUMED: the paper's shift to the theory value = (a/pi)^2 [ (Z a)^6 (b63 L^3 + b62_SESE L^2) + (Z a)^5 ((b51new - b51old) L + b50_EH) ], per their Sec. III text ("add only b62_SESE together with b63 ... replace the earlier light-by-light logarithm ... include its constant term"), and the expansion sign convention is that of |g| (g = +2 + ...).
- ASSUMED: inferred-experiment shift for Si equals (g_Si/g_C) x (theory shift for C, Z=6), because the electron mass comes from the carbon ratio; g_Si/g_C ~ 0.99887 IMPORTED-ish from |g| values (C12 5+ |g| = 2.001 041 590 18 CODATA-era value).

## Predictions (locked, numeric tolerances)
- P1 (bookkeeping): 1e10(|g|exp - |g|th) recomputed from Table II rows = -6.7 (earlier) and +2.0 (this work) after rounding to 0.1; combined uncertainty sqrt(39^2+101^2)e-12 rounds to 1.1e-10.
- P2 (core physics recompute): Si (Z=14) theory shift from the locked formula = Table II difference (957.411 - 958.291)e-12 = -8.80e-10, within +/-5%.
- P3 (carbon propagation): inferred-experiment shift (957.614 - 957.626)e-12 = -1.2e-11 equals the Z=6 theory shift times g_Si/g_C within +/-0.4e-11 (Table II rounds to 1e-12, so this also tests the propagation story).
- P4 (significance): new residual 2.0(1.1) is below 2 sigma; old residual -6.7(1.1) above 5 sigma.
- P5 (split): b62 - b62_SESE = 128/135 (VP part of the quadratic log) - exact rational arithmetic.
Verdict rules: all of P1-P3 within tolerance => REDUCES-TO-KNOWN (it is a known-physics QED calculation; we are checking its bookkeeping, not doing an independent loop calculation). Any of P2/P3 outside tolerance => KILLED for that prediction (report, do not tune).
