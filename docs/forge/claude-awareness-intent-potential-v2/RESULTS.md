# RESULTS — awareness v2 (integrated potential x absolute intent)

New seeds 10-19. Numbers in v2_measures_by_seed.csv and v2_verdicts.json.

| Prediction | Verdict | Numbers |
|---|---|---|
| J1 A2 puts awake on top (>=9/10) | KILLED (8/10) | mean A2: awake 0.152, sleep 0.116, feedforward 0.116, seizure 0.089, cerebellum 0.022, coma 0.015 |
| J2 P2 alone | KILLED (4/10) | |
| J3 I2 alone | KILLED (6/10) | |
| J4 feedforward is the hardest case | KILLED | hardest was slow-wave sleep (0.1163 vs feedforward 0.1158, a tie in practice) |

The clue: the PRODUCT beats each factor alone (8 vs 4 and 6 seeds). Spread fixed coma (S 0.73) and
cerebellum (S 0.22). But in absolute units the sleep drop in intent nearly vanished (0.30 vs 0.36),
because sleep's large shared fluctuations inflate the antisymmetric part too. v1's ratio caught sleep
but not noise; v2's absolute measure catches noise but not sleep.
Next (v3, to be locked): intent per unit of SHARED (non-noise) covariance, e.g.
||C - C^T|| / ||C_shared||, with C_shared = C minus the diagonal noise part, plus a sharper
feedforward discriminator (reentry: response that returns to the kicked module).
