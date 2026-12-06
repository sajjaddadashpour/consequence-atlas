# LOCK — Gaia BH27 (arXiv:2612.05617), overnight scan 2026-12-06

Locked 2026-12-06 ~01:25 CST, BEFORE reading the paper body/tables and before any code. Inputs are taken ONLY from the abstract.

## Source
El-Badry et al.? (authorship to be confirmed from paper) "A magnetic white dwarf merger product orbiting the nearest known black hole", arXiv:2612.05617 (astro-ph.SR, listed Fri 4 Dec 2026).
Abstract numbers (IMPORTED): P_orb = 16.3 yr; M_BH = 8.9 ± 0.3 Msun; e = 0.13; M_WD = 1.1 Msun; d = 129 pc; WD spin 21.7 min;
companion < 3% of light; light-travel-time orbit size "agrees with the astrometry within a few percent"; Gaia DR4 alone insufficient; nearest known BH.

## Definitions (ASSUMED/IMPORTED)
- Kepler's third law in solar units: a[AU]^3 = (M_BH+M_WD)[Msun] * P[yr]^2 (IMPORTED, Newtonian; GR corrections ~GM/(ac^2) ~1e-8, negligible).
- WD barycentric semi-major axis a_WD = a * M_BH/(M_BH+M_WD) (DERIVED from centre of mass).
- Light-travel-time (Roemer) semi-amplitude K_LTT = a_WD sin i / c, 1 AU/c = 499.005 s (IMPORTED).
- Photocentre angular semi-major axis alpha = a_WD[AU] / d[pc] in arcsec (dark companion; companion light <3% shifts photocentre by <3%) (DERIVED).
- Parallax varpi = 1000/d mas (DERIVED).
- Gaia DR4 baseline = 66 months (IMPORTED from DR4 release statements).

## Locked predictions (tolerances fixed now)
P1. Total semi-major axis a = (10.0 * 16.3^2)^(1/3) AU computed here must match the paper's reported a (or a_tot) within 3%.
P2. a_WD = a*8.9/10.0 must match the paper's a_WD / a_1 (if reported, physical units) within 3%; and the paper's photocentre angular semi-major axis must match a_WD/d within 5%.
P3. Using the paper's inclination i, a_WD sin i / c must match the paper's reported light-travel-time semi-amplitude within 5%.
P4. "Nearest known BH": 129 pc must be smaller than every DR4 dormant BH distance in our 2026-12-03 forge recomputation (min there: BH21 at 199.2 pc) and than Gaia BH1 (~480 pc, IMPORTED). KILLED if any known dormant BH in our records is closer.
P5. Gaia DR4 baseline covers 5.5/16.3 = 0.34 of an orbit (< 0.5): supports "too long for Gaia alone". SURVIVED if fraction < 0.5.
P6. Mass function consistency: using paper's K_LTT-derived or astrometric a_WD and i, the dynamical BH mass from f = (M_BH sin i)^3/(M_tot)^2 = (a_WD sin i)^3/P^2 must reproduce 8.9 Msun within 1σ (0.3) when M_WD = 1.1.

Verdict scale: SURVIVED / KILLED / REDUCES-TO-KNOWN / NOT-TESTABLE-YET / UNSCORED. Expected overall physics label: REDUCES-TO-KNOWN (Newtonian binary dynamics); no PRR element is tested.
