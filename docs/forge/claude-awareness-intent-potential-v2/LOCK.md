# LOCK — Awareness v2: integrated potential x absolute intent (claude-awareness-intent-potential-v2)

Locked 2026-12-11 ~20:55 CST, after v1's result (so these definitions are informed by v1's failure:
hypothesis-generating, not blind) but before any v2 number. Model, conditions and parameters are
v1's exactly (seizure c 4, b 3). NEW seeds 10..19, so v1's seeds are not reused.

Diagnosis from v1: (a) P rewarded sparse scattered responses (coma); (b) I's ratio is ~1 for pure noise.
- P2 = P x S, where S = fraction of the 64 units with at least one significant response entry
  (the response must SPREAD: integration).
- I2 = ||C - C^T||_F / (N * sigma^2), C = lag-1 covariance (absolute arrow of time, noise units).
- A2 = P2 x I2.

Predictions (10 seeds):
J1 A2 ranks awake above every unconscious condition in >= 9/10 seeds.
J2 P2 alone ranks awake top in >= 9/10 seeds.
J3 I2 alone ranks awake top in >= 9/10 seeds.
J4 (the risky one) feedforward is the hardest case: of all unconscious conditions, feedforward has the
   highest mean A2.
