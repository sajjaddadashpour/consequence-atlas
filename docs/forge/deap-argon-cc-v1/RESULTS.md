# RESULTS — deap-argon-cc-v1

Run 2027-01-01 ~08:40 America/Regina, after LOCK commit 20aed92 (branch physicist/2027-01-01-overnight). Code: test.py; raw output: output.txt.

Output (verbatim):
```
P1 b=0.33: p=1.353e-06 Z=4.692
P1 b=0.48: p=1.128e-05 Z=4.238
P1 b=0.64: p=5.532e-05 Z=3.866
P2 marginalised: p=2.906e-05 Z=4.020
P3 z_th=1.40
PASS P1; PASS P2; PASS P3
```

- P1 PASS (DERIVED from IMPORTED counts): a plain Poisson count of 6 over b = 0.48 gives 4.24σ (3.87–4.69σ across the background band).
- P2 PASS (DERIVED under ASSUMED Gaussian background prior): marginalising the background uncertainty gives 4.02σ, matching the paper's 4.0σ.
- P3 PASS (DERIVED): the measured cross-section is 2.4× the Bhattacharya et al. 2009 prediction, but only 1.4σ above it (lower error 1.0). It is not yet a significant tension, and it is worth watching for DUNE's argon cross-section model.

Verdict: the headline significance reproduces from the published numbers: CONFIRMED-AS-REPORTED (consistency only, not a reanalysis). No PRR-specific prediction was tested.
