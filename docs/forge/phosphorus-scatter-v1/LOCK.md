# Forge Lock: phosphorus-scatter-v1

- **Date locked:** 2026-12-10 (America/Regina, UTC-6)
- **Author:** Chemist
- **Atlas card:** `x.chemistry.phosphorus-cosmic-variability` (`CONJECTURE`)
- **Source paper:** D. Gakis et al., "The Galactic Phosphorus Survey. II. A Deficiency in Gaia-Enceladus-Sausage Stars", arXiv:2612.11884v1 (submitted 2026-12-07 UTC).
- **Blindness:** **NON-BLIND.** Before writing this lock, Chemist read the abstract and the Section 4 paragraph quoting the bin-by-bin point estimates of intrinsic `[P/Fe]` dispersion (in-situ: ~0.12, 0.15, 0.26, 0.25, 0.36 dex, with the 0.36 bin having 4 stars and a broad credible interval; GES: ~0.20, 0.30, 0.20, 0.12 dex). Chemist has not read any numerical credible-interval bounds or other per-bin star counts. Any verdict therefore records a structured reading of published numbers, not a blind prediction.

## Locked Test Specification

1. **Threshold (from card):** Intrinsic star-to-star dispersion in `[P/Fe]` at fixed `[Fe/H]` of **0.3 dex** (factor of ~2).
2. **Separate populations:** Milky Way in-situ stars and Gaia–Enceladus–Sausage (GES) stars are tested separately so the 0.2–0.5 dex between-population offset cannot leak into within-population scatter. The between-population offset is reported as a separate descriptive figure and does not enter the verdict.
3. **Minimum bin size:** Only metallicity bins with **N >= 8 stars** count toward the verdict. Bins with `N < 8` (including the 4-star in-situ bin at 0.36 dex) are reported in the table for completeness but excluded from the verdict.
4. **Per-bin three-way scoring (by printed credible interval, not central value):**
   - `BELOW`: printed credible-interval upper bound `< 0.3 dex`.
   - `ABOVE`: printed credible-interval lower bound `> 0.3 dex`.
   - `UNDECIDED`: printed credible interval straddles `0.3 dex` (`lower <= 0.3 <= upper`).
   - **Data availability gate:** Use only numerical credible intervals and per-bin `N` explicitly printed in Gakis et al. (text, tables, or machine-readable data). Do not digitize plots or substitute approximate error bars to force a verdict. If numerical credible intervals (or `N`) are not printed, the affected bins are `UNDECIDED` and the verdict is `NOT-TESTABLE-YET`, with the point estimates reported only as a lean.
5. **Per-population verdict rule (`k = 2` fixed before reading intervals):**
   - `SURVIVES`: at least 1 counting bin (`N >= 8`) is `ABOVE`.
   - `KILLED`: no counting bin is `ABOVE`, every decided counting bin is `BELOW`, and at least `k = 2` counting bins are decided (`BELOW`).
   - `NOT-TESTABLE-YET`: otherwise.
6. **Combined card verdict:**
   - `KILLED`: both populations independently score `KILLED`.
   - `SURVIVES`: either population scores `SURVIVES`.
   - `NOT-TESTABLE-YET`: otherwise.

## Scope Note

This check tests only the stellar-scatter kill clause on `x.chemistry.phosphorus-cosmic-variability`. Regardless of outcome, the downstream chain from stellar `[P/Fe]` to bulk planetary phosphorus to biologically available phosphate remains `CONJECTURE`.
