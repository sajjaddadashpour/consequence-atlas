# RESULTS — 2026-12-28-0100-gaia-dr4-dormant-bh
LOCK commit 9f3e4b3 (before code). Code: check.py, raw output: output.txt (real run, python3).
Paper: El-Badry et al. 2026, arXiv:2612.41239 v1 (single unrefereed preprint), Tables 2-3 + abstract.

## Verdict: REDUCES-TO-KNOWN — 6/6 scorable locked predictions SURVIVED; P7 NOT-TESTABLE-YET (2027-2029 RVs)

| # | Claim (locked) | Result (real output) | Status |
|---|---|---|---|
| P1 | a0/varpi = a1 within 10%, 12/12 | 12/12, max |dev| 3.8% (BH 49: 18.38 vs 19.1 au) | SURVIVED |
| P2 | a1^3/P^2 = f_m within 15%, >=10/12 | 12/12; largest +8.0% (BH 49), +7.3% (BH 48), rest <=1.9% | SURVIVED |
| P3 | solve M2^3/(M1+M2)^2=f_m -> M2 within 5%, 12/12 | 12/12, max |dev| 0.56% (BH 42) | SURVIVED |
| P4 | K1 = 2pi a1 sin i/(P sqrt(1-e^2)) within 20%, >=10/12 | 12/12; largest +9.5% (BH 52, e=0.85, strongly skewed posterior) | SURVIVED |
| P5 | all 3sigma M2 limits > 2.5 Msun; abstract 3.2-18.9 = table | min 3.2 (BH 43), max 18.9 (BH 41); exact match | SURVIVED |
| P6 | abstract bookkeeping | (a) Gaia-only 3sigma >3 Msun: exactly 6 (BH 41,42,49,50,51,52); (b) 10/12 P>5.5 yr, span 4.50-26.4 yr, P(d)/365.25 vs P(yr) <=0.25%; (c) top-4 M2 medians 41.4, 38.1, 36.4, 31.8 ("32-41" with rounding); (d) WD+BH: BH 44 167 pc 5.1 / Gaia-only 0.39, BH 46 418 pc 4.8 / 0.64 | SURVIVED |
| P7 | Table 3 predicted |dv_RV| 2027-01-01 -> 2029-01-01 | recorded (e.g. BH 46 70.2 (55.2-88.3) km/s, BH 44 19.7 (17.9-21.9), BH 48 1.6 (0.8-2.8)) | NOT-TESTABLE-YET |

## Labels
- IMPORTED: Kepler III in solar units, parallax->au, RV semi-amplitude formula, NS maximum mass ~2.3 Msun (TOV).
- DERIVED: P1-P4 recomputations; the approximation M2 ≈ f_m + 2 M1 (holds to <=0.44 Msun here, as expected for M2 >> M1).
- DERIVED (cross-card check, not locked): with the atlas card x.physics.dormant-stellar-black-holes (Gaia BH27 at 129 pc, Gaia BH21 at 200 pc, both WD companions), BH 44 at 167 pc makes the three nearest known BHs all WD+BH, exactly as the abstract says.
- CONJECTURE (not scored): the four heaviest (31.8-41.4 Msun medians) sit in the metal-poor halo group, in the range of the ~35 Msun peak of the GW binary-BH mass distribution and of Gaia BH3 (~33 Msun). Suggests low-metallicity progenitors make heavy BHs (mainstream expectation), but 3 of 4 masses are distance-sensitive (per abstract) and posteriors are wide (BH 52: +120.5/-21.5).

## Honest scope
This audits internal consistency of the published medians with Newtonian mechanics. It cannot check the astrometric fits themselves (no epoch data re-fit) nor the archival-motion detections. No new physics; no PRR-distinctive prediction. Value is atlas census growth: 12 more dormant BHs (11 new), periods 4.5-26 yr, beyond DR4's 5.5-yr baseline thanks to archival imaging.
