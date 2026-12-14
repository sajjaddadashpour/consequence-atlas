# RESULTS — where does intent begin? (chemistry, quantum measurement)

Cells recorded in Claude Science. Lock f13298b; estimator-fix addendum 21d1894 before the rerun.

## Chemistry (first run, as locked)
C1 calibration SURVIVED: equilibrium tissue I = 0.0017 nats/sample; driven dmu = 8: 0.052 (~30x).
C2 KILLED: dmu = 1 fell below the noise floor (0.0097 raw vs floor 0.0129); otherwise rising.
C3, C4 KILLED: Brusselator b = 3.0 gave raw I = -50, impossible for a KL. Diagnosis: the forward
joint covariance was assembled from two separate estimates and was not positive semi-definite
for a near-deterministic oscillation. ESTIMATOR BUG.

## Chemistry rerun with the fixed estimator (same data; predictions locked first)
| system | I (nats/sample) | P2 | A |
|---|---|---|---|
| cycle dmu 0 (equilibrium) | 0.0017 | 1.05 | 0.0018 |
| cycle dmu 2 / 4 / 8 | 0.009 / 0.024 / 0.052 | ~1.1 | 0.010 / 0.027 / 0.053 |
| Brusselator b 1.5 (fixed point) | 0.048 | 0.64 | 0.031 |
| Brusselator b 2.5 / 3.0 (limit cycle) | 292 / 631 | 0.20 / 0.24 | 60 / 155 |
F1 no negative KL: SURVIVED. F2 (C3, C4): SURVIVED. F3 calibration: SURVIVED. C2 still KILLED.
Reading: intent jumps by ~4 orders of magnitude at the onset of self-sustained oscillation (Hopf),
while potential falls (0.64 to ~0.2): the chemical clock is directed but rigid, the same profile as
the cerebellum-like circuit in the brain tests. Caveat: for near-deterministic cycles the Gaussian KL
grows without bound (the reverse step is nearly impossible), so magnitudes are not comparable
across system types; only orderings are.

## Quantum measurement: all three KILLED, and inconclusive
Raw intent of the measured records stayed below the shuffled noise floor at every gamma; the
records are dominated by measurement white noise at this length and bin size. Potential was
measurable only at weak measurement (gamma 0.05: P2 0.85). This is a sensitivity limit of the
estimator on noisy records, not a statement about nature. v2 idea: compute intent on the observer's
filtered state (the quantum filter), not the raw record, and use far longer records.

## Consequence for earlier results
The v3 brain and AI results used the buggy estimator. They were not near-deterministic, so the
error is probably small, but they must be rerun with the fix before anyone relies on them.

Prediction ids (index for the ledger, added 2026-12-12; results unchanged): Z1, Z2, Z3 are the three quantum predictions reported above as "all three KILLED".
