# LOCK — 2026-12-28-0100-gaia-dr4-dormant-bh
Locked 2026-12-28 ~01:25 America/Regina, BEFORE any code.

## Item
El-Badry, Rix, Whitebook, Shariat, Lam, Simon, Betancourt, Burdge, Gull, Lu, Mahy, Mazeh et al. (2026),
"Twelve long-period black hole binaries from Gaia DR4 and archival astrometry", arXiv:2612.41239 (astro-ph.SR, listing of Fri 25 Dec 2026).
Source of numbers: arXiv HTML v1, Tables 2 and 3 + abstract (saved paper.html / paper.txt in this folder).
Mon 28 Dec arXiv RSS: 0 new entries in all 9 categories (holiday freeze); picked from the Fri 25 Dec listing, not shortlisted before.

## Definitions (locked)
- a0 = photocentre angular semi-major axis (mas); varpi = parallax (mas); a1 = a0/varpi (au)  [IMPORTED: definition of parallax / au]
- f_m = a1^3 / P_yr^2 (Msun) = M2^3/(M1+M2)^2 for a dark companion  [IMPORTED: Kepler III in solar units; DERIVED for dark companion]
- K1 = 2*pi*a1*sin(i) / (P_yr*sqrt(1-e^2)) * 4.74047 km/s  [IMPORTED: RV semi-amplitude of the luminous star]
- Max neutron-star mass M_NS,max ~ 2.3 Msun (TOV bound, IMPORTED); threshold used: 2.5 Msun.
- Only table MEDIANS are used. Medians of nonlinear functions != function of medians, hence the tolerances.

## Predictions (falsifiable, numeric tolerance)
P1  a0/varpi reproduces Table 2 a1 within 10% for all 12 BHs.
P2  a1^3/P_yr^2 (table medians) reproduces Table 2 f_m within 15% for >=10 of 12.
P3  Solving M2^3/(M1+M2)^2 = f_m with table medians (f_m, M1) reproduces Table 2 M2 median within 5% for all 12.
P4  K1 formula reproduces Table 2 K1 within 20% for >=10 of 12.
P5  Every Table 2 3-sigma lower limit on M2 exceeds 2.5 Msun (cannot be neutron stars); abstract range "3.2-18.9" equals table min/max exactly.
P6  Abstract bookkeeping vs tables, all exact: (a) Gaia-only 3sigma limit >3 Msun for exactly 6 systems (Table 3); (b) 10 of 12 periods exceed 5.5 yr, span 4.5-26 yr; (c) the four highest M2 medians lie in 32-41 Msun (rounded); (d) the two WD+BH systems at 167 and 418 pc have joint 3sigma limits 5.1 and 4.8 and Gaia-only 3sigma limits < 1 Msun.
P7  (NOT-TESTABLE-YET, recorded for the future) Table 3 predicted |dv_RV| between 2027-01-01 and 2029-01-01 for each luminous star; follow-up RVs falling outside the stated central 68% for most systems would count against the orbits.

## Verdict rules
All P1-P6 pass -> REDUCES-TO-KNOWN (Newtonian Kepler + parallax; no new physics claimed by the paper).
Any of P1-P4 failing -> KILLED for that claim as locked, report as is, no post-hoc retuning of tolerances.
PRR relevance (CONJECTURE, not scored): none distinctive; this is atlas census growth (end states of massive stars, halo / low-metallicity BH masses vs the ~35 Msun GW peak).
