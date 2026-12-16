# LOCKED: two more dial limits go live (atlas engine revision atlas@locked-2026-12-16a)
Locked 2026-12-16 (America/Regina), before any engine code change. Drafted by Claude (first draft, 2026-12-16; field owner to check).
Authorised by Sajjad in the project thread (Dec 16: work through the review list in order, item 4 being "check the sources
for the three draft dial limits and make them live if they hold up").

## Source check (done before this lock)
The three drafts left in docs/proposals/links-dials-2026-12-15/ were re-read against their papers (arXiv PDF text).

| draft | what the source says | holds? |
|---|---|---|
| l.s07g.baryon-silk (baryon_asymmetry < 5.36) | TARW 2006 (astro-ph/0511774) Table 4, "Avoid severe Silk damping": f_b ≲ 1/2, i.e. ξ/ξ_b ≳ 2, so ξ_b below ξ_c. Sec. III F: a baryon fraction of order unity strongly suppresses clustering on galactic scales. With Planck 2018 ξ_b/ξ_c = 0.0224/0.120 = 0.187 the cut is 5.36 dial units. | **Yes**: direction and number match. |
| l.s09.q-encounters (fluctuation_amplitude < 5) | Tegmark & Rees 1998 (astro-ph/9709058) sec. 4.1, eq. 19: encounters that disrupt planetary orbits are frequent for Q ≳ 1e-4; the authors call this limit "more uncertain than the lower limit from cooling". The paper takes our Q as of order 1e-5; the atlas dial uses Q_ours = 2.0e-5, so the cut is 5 (it would be 10 with Q_ours = 1e-5). | **Yes, as a soft limit**: the number is right, the authors flag it as uncertain. |
| l.s07.baryon-fragmentation (baryon_asymmetry > 0.0536) | Table 4, "Need disk instability": ξ_c/ξ_b ≲ 10². But the text of sec. III B 2 gives ξ_c ≲ 300 ξ_b (eq. 39 with T_vir/T_min ~ 500) and ξ/ξ_b ≲ 12 when T_vir ~ T_min for the first galaxies; sec. III F and the Fig. 6 caption say 300. The source gives three different thresholds (dial cuts about 0.018, 0.054 and 0.49). | **No**: stays a draft until the threshold is settled. |

## What changes
Two links move from docs/proposals to atlas/links and into the engine. One dial (baryon_asymmetry) is added to the engine;
fluctuation_amplitude is already there.

| link id | from → to | label | PASS | other | source |
|---|---|---|---|---|---|
| l.s07g.baryon-silk | s03.orbits-atoms-gravity → s07g.galaxies | DERIVED-UNDER-ASSUMPTION | baryon_asymmetry < 5.36 | FAIL ≥ 5.36 | tarw2006, planck2018 |
| l.s09.q-encounters | s07.stars → s09.planets | CONJECTURE | fluctuation_amplitude < 5 | CONTESTED ≥ 5 (not FAIL, because the authors call the limit uncertain) | tegmark-rees1998 |

New engine dial: `baryon_asymmetry` ↔ dials/baryon-asymmetry.yaml, ours 1, range [0.01, 100], log.

Unchanged: every existing link, threshold and constant; the propagation rule; the parity grid spec, which holds the new dial at ours.

## Predictions (written before running)
P1. At ours, both new links PASS and every stage keeps its current status.
P2. On the parity grid no existing link, stage, table or box value changes; Python vs JS parity 0 mismatches.
P3. baryon_asymmetry = 6 (others ours): l.s07g.baryon-silk FAIL; s07g FAIL; s07 and everything that needs stars (fusion, heavy elements, chemistry, planets, black holes, life, minds, carers) BLOCKED; records and atoms unchanged.
P4. fluctuation_amplitude = 6: l.s09.q-encounters CONTESTED; l.s07.q-cooling still PASS; s09 CONTESTED; life, minds, carers not PASS; stars unchanged.
P5. Python and JS agree on P3 and P4 and at the cut points (5.35 / 5.36, 4.99 / 5).
P6. `python3 -m verify` valid; full pytest passes; site builds.

## Results (run 2026-12-16 after the lock commit)
- P1 HELD: at ours both links PASS; every stage keeps its status.
- P2 HELD: run_atlas_parity on 3151 grid points: Python vs JS 0 mismatches (stages, verdicts, links, tables, box); the report is unchanged because the grid holds the new dial at ours.
- P3 HELD: baryon_asymmetry 6 gives s07g FAIL and stars, fusion, chemistry, planets, life BLOCKED; atoms and records PASS.
- P4 HELD, with one note: fluctuation_amplitude 6 gives l.s09.q-encounters CONTESTED, q-cooling PASS, s09 CONTESTED, stars PASS. Life stays OPEN as at ours: a CONTESTED step does not block later steps under the propagation rule, so "not PASS" holds only because life is OPEN anyway.
- P5 HELD: Python and JS agree at 5.35 / 5.36 / 6 and 4.99 / 5 / 6.
- P6 HELD: `python3 -m verify` valid (1712 files, 79 warnings); full pytest 404 passed, 34 skipped; check-models and check-builder pass; graph edges 44.
