# RESULTS — awareness v1 (Intent x Potential)

Run in Claude Science (cells recorded there); numbers in measures_by_seed.csv and verdicts.json.
Lock a59392f; addendum (kick size, seizure regime tries) 754c17d before measures.

| Prediction | Verdict | Numbers |
|---|---|---|
| H1 P alone puts awake on top (>=9/10) | KILLED | 0/10. Mean P: coma 0.566 > seizure 0.427 ~ awake 0.426 |
| H2 I alone over-attributes to feedforward/cerebellum (>=9/10) | KILLED (7/10) | I: cerebellum 1.001, coma 1.001, awake 0.987 |
| H3 A = P x I puts awake on top | KILLED | 0/10; coma tops A |
| H4 A margin beats P margin | KILLED | -0.357 vs -0.329 |
| H5 variance and correlation misrank | SURVIVED | both put seizure, then sleep, on top |

Calibration that worked: I drops in slow-wave sleep (0.027) and seizure (0.012) vs awake (0.987),
as in published recordings (irreversibility falls in sleep and anaesthesia).

Diagnosis (what the failures teach):
1. P rewarded sparse, scattered responses (coma): differentiation without integration.
2. I's ratio of two tiny numbers is ~1 for pure noise: weakly coupled systems look "directed".
Both are normalisation artefacts, fixed (as a new, non-blind hypothesis) in v2.
Label: CONJECTURE, toy model, ANALOGY-ONLY to brains.
