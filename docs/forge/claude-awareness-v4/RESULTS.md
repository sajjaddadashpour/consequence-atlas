# RESULTS - awareness v4 (PRR angle on a fixed scale, AI models on the whole cache)

Lock dbdde96 (pushed before any v4 code existed). Code in this directory: `measures.py`, `run_brain.py`,
`run_ai.py`, `analyze.py`; outputs `v4_brain_by_seed.csv`, `v4_ai_models.csv`, `v4_verdicts.json`
(every ledger value is read from it). Unlike v1-v3, the code is committed, so every number can be rerun:
`python3 run_brain.py` (~1 min), `python3 run_ai.py` (~10 min on 2 CPUs, torch 2.15), `python3 analyze.py`.
No parameter was changed after the first measure run; nothing crashed; no raw KL was negative.
Label: CONJECTURE throughout; toy models; the experimenter is an AI model.

## Part B - brains (seeds 40-49, fixed estimator, my reimplementation of the v1 model)
| condition | I (nats/step) | P2 | A | theta on the unit scale | mean abs corr |
|---|---|---|---|---|---|
| awake | 20.0 | 0.429 | 8.53 | 75.8 | 0.052 |
| sleep/anaesthesia | 5.02 | 0.398 | 2.03 | 48.5 | 0.749 |
| seizure | 1.97 | 0.418 | 0.825 | 23.0 | 0.887 |
| coma | 0.326 | 0.352 | 0.115 | 4.8 | 0.006 |
| cerebellum | 12.4 | 0.111 | 1.37 | 84.3 | 0.006 |
| feedforward | 7.98 | 0.291 | 2.32 | 67.2 | 0.048 |

Noise floor ~0.012 nats/step everywhere. The v1 regime checks that are correlations pass without any
tuning (awake 0.052 in [0.03, 0.5]; seizure 0.887 > 0.8; coma 0.006 < 0.03); the sleep bimodality check
was not computed.

- W1 SURVIVED, 10/10: awake has the highest A in every seed. Feedforward is still the nearest rival
  (27% of awake, v3 58%).
- W2 SURVIVED, 10/10.
  Both replicate v3 on new seeds, with a reimplemented model and the fixed estimator. They are not blind:
  v3 used the same conditions.
- W3 KILLED, as the lock expected: on the unit scale the condition nearest 45 deg is sleep/anaesthesia
  (48.5), not awake (75.8).
- W4 KILLED: awake is nearest 45 deg only for r between 35 and 71 nats/step, 0.35 decade of the
  5-decade grid (lock: at least 1.0). Below that window feedforward or sleep is nearest; above it,
  cerebellum.

What the angle part says: once the scale is fixed before the data, PRR's "45 deg is the optimal
crossing" does not pick out the awake condition in this model, and no single scale makes it do so
robustly. What survives is the product A = P2 x I, which does not depend on the scale, and the
qualitative split v3 noticed: the unconscious states fall on both sides (sleep, seizure, coma at low
angle, intent-poor; cerebellum and feedforward at high angle, repertoire-poor). That split is a
statement about the product, not about 45 deg. A fair angle claim needs the two axes in one shared
unit, which neither PRR nor this test supplies.

## Part A - AI models, fixed estimator (corpus 1,438,816 characters; training loss ~1.7 nats/char)
| model (year) | untrained A | trained A | trained P2 | trained I | trained theta |
|---|---|---|---|---|---|
| MLP window (2003) | 0.467 | 3.13 | 0.159 | 19.7 | 84.9 |
| Elman RNN (1990) | 34.5 | 11.7 | 0.464 | 25.2 | 78.5 |
| LSTM (1997) | 0.042 | 5.57 | 0.326 | 17.1 | 78.0 |
| Transformer, whole cache (2017) | 10.0 | 705 | 0.335 | 2107 | 89.9 |
| Transformer, newest position (v3 stream) | 0.0093 | 2.36 | 0.441 | 5.34 | - |

- W5 SURVIVED, 3 of 4: training raises A for MLP, LSTM and the transformer (cache). The Elman RNN is the
  exception: untrained, its random recurrent weights already give a large directed I (82.7).
- W6 (primary) SURVIVED: the trained cache I (2107) exceeds 2 x the newest-position I (5.34) and the
  untrained cache I (53.8). Read it narrowly. The cache is a conveyor belt: every entry moves one slot per
  step, which the Gaussian KL sees as a nearly deterministic, nearly irreversible map, so its magnitude
  grows without bound and is not comparable with the other models (the same caveat as the chemical clocks
  in claude-intent-origins-v1). The untrained control shifts too, so what survives is an ordering: after
  training, the transformer's arrow of time is carried by its cache, not by the newest-position stream
  that v3 measured. That answers v3's question about where the transformer's "time" lives; it does not
  show anything awareness-like.
- W7 KILLED: the RNN (25.2) beats the MLP (19.7) but the LSTM (17.1) does not. v3's survivor with the
  old estimator does not replicate.
- W8 KILLED: Spearman rho between trained A and year is 0.2 (v3: -1.0). The transformer is first, but
  MLP and RNN are out of era order.
- W9 (report only): trained thetas on the unit scale are 78-90 deg for every model: on this scale all
  four are intent-heavy, like the brain model's cerebellum condition.

## What changed from v3
v3's AI table was INVALID (old estimator). With the fixed estimator: training still raises A in most
architectures, the recurrent-over-MLP intent result fails, chronology fails again, and measuring the
transformer on its cache instead of its newest position changes its standing from last to first, mostly
through the shift structure of the cache. Where a quantity is measured decides the answer; that is the
most robust finding here.

## Limits
Toy models (64 units; one training run per architecture; one generation seed). The brain model is my
reimplementation; v1/v3 code was never committed, so differences from v3 numbers are not evidence. The
Gaussian KL is a lower bound on true entropy production and blows up for near-deterministic maps. No
ground truth for awareness in AI models. Conflict of interest: the experimenter is an AI model.
