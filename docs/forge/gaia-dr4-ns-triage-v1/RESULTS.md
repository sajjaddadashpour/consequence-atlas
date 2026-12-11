# RESULTS — Gaia DR4 astrometric-orbit triage: neutron-star harvest and mass gap (arXiv:2612.15890)

LOCK 7d29057 committed 2026-12-11 01:10:39 CST, before test.py.
Not blind: counts and the gap arithmetic were read and explored before the lock (disclosed in LOCK.md).

## Real output (output.txt)

Quote presence in paper text: all eight quoted strings found (cut-7 3644; low-mass 3162; high-mass 482; Fig. 4 "3161 sources"; RV 1498; 1194; 304; "38 have a DR4 result").

| Check | Output | Locked tolerance | Score |
|---|---|---|---|
| P1 | 3162 + 482 = 3644 | exact | SURVIVED |
| P2 | Fig. 2 caption "3644 class-III sources" | exact | SURVIVED |
| P3 | Fig. 4 (a) prints 3161; table/Section 4 print 3162; difference 1 | exact | KILLED (bookkeeping, off by one) |
| P4 | 1194 + 304 = 1498 | exact | SURVIVED |
| P5 | 21 + 26 = 47; 38 have a DR4 result | 38 <= 47 | SURVIVED |
| P6 | 3644 > 3600; \|3162-3200\|/3200 = 0.0119; \|482-500\|/500 = 0.0360 | < 0.02 and < 0.05 | SURVIVED |
| P7 | 300/21 = 14.29 | [5, 20] | SURVIVED |
| P8 | log-flat expected = 9.283135; Poisson P(0) = 9.30e-5 | expected [8.5, 10.0]; P(0) < 1e-3 | arithmetic SURVIVED; wording split below |
| P9 | linear-in-mass expected = 3.60; Poisson P(0) = 0.0273 | [3.0, 4.2] and [0.015, 0.05] | SURVIVED (alternative, not the paper's stated assumption) |

## P8 wording, read carefully
The paper says: "If black holes were equally common, per unit log M2, at lower masses, we would expect a few such sources in the gap. We find none. The probability of this is at most a few percent."

- DERIVED, log-flat: expected 9.28. Locked reading of "a few" is <= 5. 9.28 > 5, so "expect a few" is KILLED as worded under the paper's stated log-flat assumption.
- The probability sentence is an upper bound ("at most a few percent"). Poisson P(0) = 9.3e-5 is far below 5%, so that upper bound SURVIVES. The test script's combined line "P8 wording verdict: KILLED as worded" required both clauses; that combined line over-kills the probability clause. Corrected here: expected-count clause KILLED as worded; probability upper-bound clause SURVIVED.
- DERIVED, linear-in-mass (ASSUMED alternative, not stated by the paper): expected 3.6 ("a few") and P(0) = 2.7% ("a few percent"). So the qualitative wording matches a linear-in-mass extrapolation, not the log-flat one the sentence names.

The empty gap itself (no source with orbit significance > 6 between 2.5 and 7.0 Msun, within 2 kpc) is a quoted catalog statement. We did not download the GAMS catalog, so the emptiness is not independently recounted. NOT-TESTABLE-YET for the catalog itself.

## Verdict
Overall: **REDUCES-TO-KNOWN**. The census arithmetic in Table D.1 is internally consistent (P1, P2, P4, P5, P6). One figure-label mismatch (P3, 3161 vs 3162). The mass-gap "expect a few" phrase does not follow from the log-flat extrapolation the same sentence states (expected 9.28). No PRR-specific prediction.

Labels for the atlas: the ~300 objects at 1.2–2.5 Msun are neutron-star candidates, not confirmed neutron stars. The paper itself notes that about 40% of the DR3 astrometric NS candidates were not confirmed by spectroscopic follow-up, and that massive white dwarfs occupy the same mass range. The mass-gap reading is "suggestive evidence", preliminary, submitted to A&A, not refereed. CONJECTURE / preliminary candidate level, not ESTABLISHED.
