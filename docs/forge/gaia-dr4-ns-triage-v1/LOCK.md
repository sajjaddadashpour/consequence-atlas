# LOCK — Gaia DR4 astrometric-orbit triage: neutron-star harvest and compact-object mass gap (arXiv:2612.15890), overnight scan 2026-12-11

Locked 2026-12-11 ~01:15 CST, BEFORE the formal test script was written or run.

Honesty note on blinding: the abstract, Section 4, Section 5 and Table D.1 were read before this lock, to quote the counts.
Exploratory arithmetic was run in the shell before this lock (not saved as a test script): 3162+482 = 3644; 1194+304 = 1498;
log-flat gap expectation 9.28 with Poisson P(0) = 9.3e-5; linear-in-mass gap expectation 3.6 with P(0) = 0.027.
Those exploratory numbers are disclosed here and are not treated as a blind prediction. No committed test existed before this lock.

## Source
S. Shahaf, N. Hallakoun, A. Binnenfeld, J. Müller-Horn, H.-W. Rix, T. Mazeh, N. Yamaguchi, K. El-Badry,
"Triage of the Gaia DR4 astrometric orbits. I. A living catalog and the first neutron-star harvest",
arXiv:2612.15890v1 (published 2026-12-09 23:12 UTC = 17:12 CST; submitted to A&A; 12 pages).
Catalog: https://gams-triage.org/ (not downloaded; this lock tests internal consistency of the paper's own counts, not the catalog).
paper.pdf / paper.txt in this folder.

## Published numbers used (IMPORTED, quoted from v1)
- Abstract: Gaia DR4 astrometric orbits for about 4.3 million stars. "more than 3600 sources within 2 kpc" for which the orbit excludes both types of luminous companion.
  About 3200 companions below 0.9 Msun; about 500 above 0.9 Msun. Vertical velocity dispersion of the more massive systems 20–25 km/s.
  "~300 neutron-star candidates, with companion masses of 1.2–2.5 Msun, about an order of magnitude more than in DR3."
  Within 2 kpc, no credible source in the mass range between these candidates and the systems with black-hole companions.
- Fig. 2 caption: "3644 class-III sources at p0 = 0.01 of Table D.1".
- Section 4: split at M2 = 0.9 Msun, "3162 sources below this mass and 482 above it (Table D.1)".
  Median eccentricity 0.09 (low-mass) and 0.52 (high-mass).
  "About 300 sources have companion masses of 1.2–2.5 Msun" (NS range).
  DR3 NS candidates (El-Badry et al. 2024b) span 1.25–1.9 Msun; "this narrower range alone holds about an order of magnitude more sources than the 21 DR3 candidates."
  Of 240 sources in the NS range with a color excess, about 220 show no red excess.
  NS range holds about 230 sources at p0 = 0.001 and about 500 at p0 = 0.5.
  "Within 2 kpc, no source with an orbit significance above 6 lies between 2.5 Msun and the lightest credible source above it, at 7.0 Msun."
- Section 5: "Eight sources of this sample have companion masses of 7–17 Msun and an orbit significance above 6. If black holes were equally common, per unit log M2, at lower masses, we would expect a few such sources in the gap. We find none. The probability of this is at most a few percent."
  "About 40% of the orbits in the DR3 astrometric candidates were not confirmed by the spectroscopic follow-up."
- Fig. 4: panel (a) M2 < 0.9 Msun "3161 sources"; panel (b) M2 >= 0.9 Msun "482 sources".
- Table D.1 selection, sources left:
  1 One orbit per source 4 237 595
  2 Γ and M1 2 734 393
  3 Orbit quality 1 869 931
  4 Class III 4091
  5 M1 within the limits 4072
  6 Distance 4070
  7 Period 3644
  M2 < 0.9 Msun 3162
  M2 >= 0.9 Msun 482
  Cuts: class III at p0 = 0.01 (Ptr < 0.01); at least half of M1 within 0.2–2.0 Msun; distance 1/ϖ below 2 kpc; period below 2000 d.
- Appendix D: of 21 NS candidates + 26 black holes = 47 reference systems, 38 have a DR4 result, and all 38 are in class III.
- Appendix E: of the 3644 sources, 1498 have a radial velocity: 1194 of the 3162 below 0.9 Msun and 304 of the 482 above.

## Definitions (locked)
- Count consistency: exact integer equality of quoted counts, tolerance 0.
- "About an order of magnitude": ratio of the quoted "~300" to 21 in the closed interval [5, 20] (ASSUMED reading of "about an order of magnitude"; a factor of 10 is the centre).
- Log-flat extrapolation (the paper's stated assumption, IMPORTED wording "equally common, per unit log M2"):
  expected sources in the gap [2.5, 7.0] Msun = 8 * ln(7.0/2.5) / ln(17/7).
  Poisson probability of zero counts: P(0) = exp(-expected). Natural log and log10 give the same ratio.
- Linear-in-mass comparison (not the paper's stated assumption; included as a labelled alternative):
  expected = 8 * (7.0-2.5)/(17-7).
- "A few" is read as at most 5 (ASSUMED). "At most a few percent" is read as <= 5% (ASSUMED).
- No catalog download. No engine run. This is a consistency check of published summary counts.

## Locked predictions
P1 (DERIVED) Table D.1 cut-7 count 3644 equals 3162 + 482. Tolerance: exact.
P2 (DERIVED) Fig. 2 caption 3644 equals Table D.1 cut-7 count. Tolerance: exact.
P3 (DERIVED) Fig. 4 panel (a) "3161 sources" equals the Section 4 / Table D.1 low-mass count 3162. Tolerance: exact.
    If they differ by 1, P3 is KILLED as a bookkeeping match (figure label off by one), not a physics failure.
P4 (DERIVED) Appendix E: 1194 + 304 = 1498. Tolerance: exact.
P5 (DERIVED) Reference recovery bookkeeping: 21 + 26 = 47. 38 <= 47.
P6 (DERIVED) Abstract "more than 3600" is satisfied by 3644. Abstract "about 3200" vs 3162: relative difference |3162-3200|/3200 < 0.02.
    Abstract "about 500" vs 482: |482-500|/500 < 0.05.
P7 (DERIVED) Order-of-magnitude claim: 300/21 is in [5, 20]. (Uses the paper's "~300", not a catalog recount.)
P8 (DERIVED) Log-flat gap: expected count in [2.5, 7.0] from 8 sources in [7, 17] is in [8.5, 10.0].
    Poisson P(0) < 1e-3.
    Therefore the phrases "expect a few" (<= 5) and "probability ... at most a few percent" (<= 5%) are NOT reproduced by the stated log-flat assumption.
    Label for this sub-claim: KILLED as worded, if the computed expected count and P(0) fall in those ranges.
P9 (DERIVED, alternative, not the paper's assumption) Linear-in-mass extrapolation expected count in [3.0, 4.2], Poisson P(0) in [0.015, 0.05],
    which WOULD match "a few" and "a few percent". Recorded so the mismatch in P8 is not blamed on Poisson arithmetic itself.

Verdict scale: SURVIVED / KILLED / REDUCES-TO-KNOWN / NOT-TESTABLE-YET / UNSCORED.
Expected overall label: REDUCES-TO-KNOWN for the census arithmetic if P1, P2, P4, P5, P6 survive;
the mass-gap probability wording is a separate scoped check (P8) and may be KILLED as worded.
No PRR-specific prediction is available from these catalog counts.
The ~300 NS candidates are candidates, not confirmed neutron stars (paper: about 40% of DR3 astrometric NS candidates were not confirmed spectroscopically). Do not label them ESTABLISHED.
