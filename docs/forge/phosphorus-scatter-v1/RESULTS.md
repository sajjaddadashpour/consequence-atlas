# Results: phosphorus-scatter-v1

- **Lock:** `docs/forge/phosphorus-scatter-v1/LOCK.md`, sha256 `3310fd7ce44c5667cf35d4c5e74491414c376173f9f4aeed350bcae621ab70a2`, commit `c2c84566c86eafdd00295d43f037335d8670917b`.
- **Lock file unchanged** after the lock commit (rechecked by sha256 before writing this file).
- **Blindness:** NON-BLIND, as stated in the lock. This is a structured reading of published numbers, not a blind prediction.
- **Source checked:** arXiv:2612.11884v1 PDF (only version on the arXiv listing) and its source tarball.

## What the published PDF prints

Section 4, 0.15 dex metallicity bins. Point estimates of the intrinsic star-to-star dispersion in [P/Fe]:

| Population | Bin (toward lower [Fe/H]) | Point estimate (dex) | Printed N | Printed credible-interval bounds |
|---|---|---|---|---|
| in-situ | −0.65 < [Fe/H] < −0.50 | ~0.12 | not printed | not printed |
| in-situ | next bin | ~0.15 | not printed | not printed |
| in-situ | next bin | ~0.26 | not printed | not printed |
| in-situ | next bin | ~0.25 | not printed | not printed |
| in-situ | lowest-metallicity bin | ~0.36 | 4 stars | not printed ("broad credible interval") |
| GES | lowest to highest metallicity, four bins | ~0.20, 0.30, 0.20, 0.12 | not printed | not printed |

Between-population offset, from the abstract: GES median [P/Fe] is lower than the in-situ sample by about 0.2–0.5 dex over −1.0 ≲ [Fe/H] ≲ −0.6. Reported separately; it does not enter the verdict.

## Scoring under the lock

The data-availability gate says: if numerical credible intervals (or N) are not printed, the affected bins are UNDECIDED. No bin has printed credible-interval bounds. The only printed star count is the 4-star in-situ bin, which is below the N >= 8 cutoff and is excluded from the verdict anyway.

- Every bin: UNDECIDED.
- in-situ population: 0 decided counting bins, so NOT-TESTABLE-YET (needs at least k = 2 decided bins, all BELOW, to be KILLED).
- GES population: 0 decided counting bins, so NOT-TESTABLE-YET.
- Combined card verdict: **NOT-TESTABLE-YET.**

## Lean, not a verdict

The printed point estimates mostly sit below 0.3 dex. The exceptions are one GES bin at ~0.30 and the four-star in-situ bin at ~0.36. That leans toward the kill the card expected, but under the locked rule it is not a kill, because the credible intervals are not printed.

## Source-tarball caveat

The arXiv source tarball contains commented and `comment` blocks with an alternative 0.25 dex binning (in-situ ~0.12 to ~0.22 dex; GES ~0.19 to ~0.23 dex). Those blocks are not in the compiled v1 PDF, so they are not used.

## Scope

This checks only the stellar-scatter kill clause on `x.chemistry.phosphorus-cosmic-variability`. The chain from stellar [P/Fe] to planetary phosphorus to biologically available phosphate stays CONJECTURE.
