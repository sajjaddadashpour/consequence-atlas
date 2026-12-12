# RESULTS — system-level awareness v3 (brains, AI eras, PRR angle)

Cells run and recorded in Claude Science. Lock 830271c; PRR addendum a85554f (before seeds 30-39).

## Part 1 — brains (new seeds 20-29): both SURVIVED, 10/10
Mean A: awake 8.58 > feedforward 4.95 > sleep/anaesthesia 2.68 > seizure 0.99 > cerebellum 0.80 > coma 0.12.
Intent (entropy production, nats/step): awake 19.9, feedforward 14.8, cerebellum 11.7, sleep 6.1,
seizure 2.3, coma 0.27 (noise floor ~0.012). Caveat: third definition tried on these conditions;
seeds were new, but the definition was informed by v1/v2 failures.
Hardest boundary remains feedforward (A at ~58% of awake).

## Part 2 — AI models across eras (no ground truth; a map)
| model (year) | untrained A | trained A | P2 | I (nats/step) |
|---|---|---|---|---|
| RNN (1990) | 12.36 | 25.52 | 0.52 | 49.5 |
| LSTM (1997) | 0.67 | 17.89 | 0.59 | 30.4 |
| MLP window (2003) | 1.75 | 7.44 | 0.33 | 22.7 |
| Transformer (2017) | 0.03 | 1.37 | 0.38 | 3.6 |
K1 training raises A in all 4: SURVIVED. K2 recurrent > MLP intent: SURVIVED. K3 transformer spread
(0.80) >= MLP (0.39): SURVIVED. K4 A rises with era: KILLED (rho = -1.0, exactly reversed).
Reading: in a transformer the measured stream (newest-position residual) is recomputed from tokens
each step, so its own dynamics carry little arrow of time; its "time" lives in the token stream and
cache. Small models (64 units, 1500 steps): scale may change this.

## PRR angle (theta = atan2(I/Imax, P/Pmax))
Brains, seeds 30-39: Q1 awake closest to 45 deg in 9/10 seeds: SURVIVED. Q2: SURVIVED.
Seed-mean theta: awake 47.7, feedforward 41.8, sleep 15.0, seizure 6.8, coma 0.9, cerebellum 74.0.
AI trained: RNN 48.8, MLP 39.4, LSTM 31.6, Transformer 6.4.
IMPORTANT caveat found after running: dividing each axis by its maximum puts any condition that is
top on BOTH axes at exactly 45 deg (seed 30: awake 45.0). So Q1 is mostly implied by awake leading
both axes, not independent support for PRR's 45 deg. A fair angle test needs a scale fixed outside
the data (v4). What is informative: the unconscious states fall on the two sides PRR names:
sleep, seizure and coma near 0 deg (physics without intent), cerebellum near 74 deg (intent-heavy,
little integrated repertoire).
Label: CONJECTURE; toy models; AI part has no ground truth; experimenter is an AI (conflict of interest).

## Rerun with the fixed estimator (claude-intent-origins-v1 addendum)
Same seeds 20-29, same data. L1 10/10, L2 10/10: unchanged. Means agree with the original to 3
decimals (awake A 8.579, feedforward 4.946, sleep 2.676, seizure 0.988, cerebellum 0.797, coma 0.120).
The bug mattered only for near-deterministic oscillations. The AI results still need the same rerun.
