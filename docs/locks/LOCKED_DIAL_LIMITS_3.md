# LOCKED: three dial limits go live (atlas engine revision atlas@locked-2026-12-15a)
Locked 2026-12-15 (America/Regina), before any engine code change. Drafted by Claude (first draft, 2026-12-15; field owner to check).
Authorised by Sajjad in the project thread ("Great im in , do it"), answering Claude's recommendation to make the three
best-sourced proposed limits live first and keep the other three as proposals.

## What changes
Three of the six draft links in docs/proposals/links-dials-2026-12-15/ move to atlas/links and into the engine.
Each adds one dial to the engine (OURS, DIAL_DEFS, normalizeDials) and one link row to linksOf / links_of.

| link id | from → to | label | PASS | FAIL | source |
|---|---|---|---|---|---|
| l.s05.weak-scale-nuclei | s04.stable-atoms → s05.hydrogen-table | IMPORTED | weak_scale < 5 | weak_scale ≥ 5 | agrawal1998 sec. 3 |
| l.s08.theta-hoyle | s07.stars → s08.fusion-hoyle | IMPORTED | strong_cp_angle < 0.19 | strong_cp_angle ≥ 0.19 | ubaldi2010 sec. 3.2 |
| l.s07.q-cooling | s07g.galaxies → s07.stars | IMPORTED | fluctuation_amplitude > 0.05 | fluctuation_amplitude ≤ 0.05 | tegmark-rees1998, tarw2006 |

No WEAK, CONTESTED or OPEN band is added: the sources give one cut each, and the tighter or looser cuts they mention are
recorded in the link notes, not used.

New engine dials (ids use underscores, like cosmological_constant; the dial files use hyphens):

| engine id | dial file | ours | range | scale |
|---|---|---|---|---|
| weak_scale | dials/weak-scale.yaml | 1 | [0.1, 10] | log |
| strong_cp_angle | dials/strong-cp-angle.yaml | 0 | [0, 3.14159] | linear |
| fluctuation_amplitude | dials/fluctuation-amplitude.yaml | 1 | [0.01, 100] | log |

Unchanged: every existing link, threshold and constant; the stage graph and the propagation rule; the parity grid spec
(run_atlas_parity.build_grid), which holds the new dials at ours. The other three proposals (l.s09.q-encounters,
l.s07g.baryon-silk, l.s07.baryon-fragmentation) stay in docs/proposals until someone checks their sources.

## Files
atlas/links/ (3 files moved from docs/proposals); site/engine/atlas.js (OURS, DIAL_DEFS, normalizeDials, linksOf,
isOursOthers, windowsAt thresholds); site/engine/parity/eval_ref.py (OURS, links_of, LINK_TO); site/models/atlas.js (version);
site/engine/LOCKED_SITE_ENGINE.md (mapping table rows); dials/*.yaml notes; verify/tests (counts and fixed points).

## Predictions (written before running)
D1. At ours, all three new links PASS and every stage keeps its current status.
D2. On the existing parity grid, no existing link, stage, table or box value changes, and Python vs JS parity shows 0 mismatches.
D3. weak_scale = 6 (others ours): l.s05.weak-scale-nuclei FAIL; s05 FAIL; s06, s11, s12, s13 BLOCKED; s07, s08, s09 unchanged (PASS).
D4. strong_cp_angle = 0.3: l.s08.theta-hoyle FAIL; s08 FAIL; s11, s12, s13 BLOCKED; s05, s07, s09 unchanged.
D5. fluctuation_amplitude = 0.01: l.s07.q-cooling FAIL; s07 FAIL; s08, s09, s11, s12, s13 BLOCKED; s07g stays PASS.
D6. Python and JS agree on D3 to D5 and on the boundary points (weak_scale 4.99 / 5, angle 0.189 / 0.19, ripples 0.05 / 0.051).
D7. `python3 -m verify` valid; graph counts edges 25 → 28; full pytest passes; site builds.

## Results
(filled in after the run)
