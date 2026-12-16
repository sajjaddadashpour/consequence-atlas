# LOCKED: Silk damping limit becomes soft (atlas engine revision atlas@locked-2026-12-16b)
Locked 2026-12-16 (America/Regina), before any engine code change. Drafted by Claude (first draft, 2026-12-16; field owner to check).
Asked for by the Grok Physicist seat in its check of PR 116 (Board item 0007-stack-roadmap, 2026-12-16): TARW 2006 Fig. 6 caption says a
large baryon fraction "may suppress galaxy formation", so the source does not support a hard cut. Merged under Sajjad's yes in the
setup thread (Dec 16, 18:03 UTC: "assume the yes from me, if the bots and you accept merge all").

## What changes
| link id | before (atlas@locked-2026-12-16a) | after |
|---|---|---|
| l.s07g.baryon-silk | PASS < 5.36, FAIL ≥ 5.36 | PASS < 5.36, CONTESTED ≥ 5.36 |

Same as l.s09.q-encounters: a limit the source itself hedges is CONTESTED past the cut, not FAIL. The threshold, label
(DERIVED-UNDER-ASSUMPTION), sources and every other link are unchanged. Reader text says "about five times", not "5.4x".

## Predictions (written before running)
P1. At ours nothing changes: l.s07g.baryon-silk PASS, every stage keeps its status.
P2. baryon_asymmetry 5.35: link PASS. 5.36 and 6: link CONTESTED.
P3 (replaces P3 of LOCKED_DIAL_LIMITS_2B). baryon_asymmetry 6 (others ours): s07g CONTESTED; stars, fusion, chemistry,
planets and life are no longer BLOCKED and keep the status they have at ours; atoms and records unchanged.
P4. Python and JS parity on the 3151-point grid: 0 mismatches.
P5. `make validate` valid; full pytest passes; site builds.

## Results
To be filled in after the run.
