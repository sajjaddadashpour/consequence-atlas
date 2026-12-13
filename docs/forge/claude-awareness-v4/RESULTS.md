# RESULTS - awareness v4 (PRR angle on a fixed scale, AI models on the whole cache)

Lock dbdde96 (pushed before any v4 code existed). Code in this directory: `measures.py`, `run_brain.py`,
`run_ai.py`, `analyze.py`; outputs `v4_brain_by_seed.csv`, `v4_ai_models.csv`, `v4_verdicts.json`
(every ledger value is read from it). Unlike v1-v3, the code is committed. Part B reruns exactly
(`python3 run_brain.py`, ~1 min; the Physicist and the Biologist both reproduced all 60 rows to ~1e-12).
Part A (`python3 run_ai.py`, ~10 min on 2 CPUs, torch 2.15) reruns exactly only on the same corpus: the
corpus is the docstrings of the host's Python 3.13 standard library, and on another build (0.36% shorter)
the untrained rows matched but the trained rows moved and W7 changed sign. Round 2 pins the corpus:
run_ai.py now stops unless the corpus is 1,438,816 characters with sha256 5112b9c1...a4db294 (Debian/Ubuntu
python3.13 3.13.18, `/usr/lib/python3.13`; this hash was taken in round 2 on a host that reproduces the
committed length, since the original run did not record one). Then `python3 analyze.py`.
No parameter was changed after the first measure run; nothing crashed; no raw KL was negative.
Label: CONJECTURE throughout; toy models; the experimenter is an AI model.

## Part B - brain-like toy rate model (seeds 40-49, fixed estimator, my reimplementation of the v1 model)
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
was not computed, so nothing confirms that the sleep/anaesthesia condition enters up/down states rather
than plain global synchrony (a high mean correlation fits both). W3's "nearest 45 deg is sleep" leans on
that condition. The conditions are caricatures, built by construction: coma is low gain (gain 0.2), which
gives decorrelated noise, not the slow, synchronous or burst-suppressed activity of clinical coma and deep
anaesthesia; "cerebellum" is 8 feed-forward chains, the integrated-information thought-experiment control,
not cerebellar anatomy. The model lumps NREM sleep with anaesthesia, which hides the real dissociation
(ketamine and REM keep high perturbational complexity; propofol, xenon and NREM lose it: Casali et al.
2013, doi:10.1126/scitranslmed.3006294; Sarasso et al. 2015, doi:10.1016/j.cub.2015.10.014). P (kick,
binarise, LZ76, normalise) is close to the published perturbational complexity index, which has an
empirically validated cutoff (Casarotto et al. 2016, doi:10.1002/ana.24779); this toy's P is not
calibrated to it.

- W1 SURVIVED, 10/10: awake has the highest A in every seed. Feedforward is still the nearest rival
  (27% of awake, v3 58%).
- W2 SURVIVED, 10/10.
  Both replicate v3 on new seeds, with a reimplemented model and the fixed estimator. They are not blind:
  v3 used the same conditions. They also partly follow from the design (awake is the only modular
  recurrent network near criticality; coma is defined by low gain), so they replicate the toy's
  construction and are not evidence about brains.
- W3 KILLED, as the lock expected: on the unit scale the condition nearest 45 deg is sleep/anaesthesia
  (48.5), not awake (75.8).
- W4 KILLED: awake is nearest 45 deg only for r between 35 and 71 nats/step, 0.35 decade of the
  5-decade grid (lock: at least 1.0). Below that window feedforward or sleep is nearest; above it,
  cerebellum.

What the angle part says: once the scale is fixed before the data, PRR's "45 deg is the optimal
crossing" does not pick out the awake condition under this mapping (P2 on one axis, I/(16 ln 2) on the
other) in this model, and no single scale makes it do so robustly. The scale is "from units" only in part:
the 16 is the estimator's k, a method choice, and I is a rate per step with no natural unit against a
bounded P2; W4 is the test of how much the answer depends on that choice. The unit scale was also seen
against v3 numbers before it was locked (the lock quotes them); only seeds 40-49 are fresh, and that
bias runs against the claim. What survives is the product A = P2 x I, which does not depend on the scale, and the
qualitative split v3 noticed: the unconscious states fall on both sides (sleep, seizure, coma at low
angle, intent-poor; cerebellum and feedforward at high angle, repertoire-poor). That split is a
statement about the product, not about 45 deg, and how the unconscious conditions split is a property
of how those conditions were built, not a biological finding. A fair angle claim needs the two axes in
one shared unit, which neither PRR nor this test supplies.

## Part A - AI models, fixed estimator (pinned corpus 1,438,816 characters; training loss ~1.7 nats/char; one training run per architecture)
| model (year) | untrained A | trained A | trained P2 | trained I | trained theta |
|---|---|---|---|---|---|
| MLP window (2003, Bengio et al., JMLR 3:1137) | 0.467 | 3.13 | 0.159 | 19.7 | 84.9 |
| Elman RNN (1990, Elman, Cognitive Science 14:179) | 34.5 | 11.7 | 0.464 | 25.2 | 78.5 |
| LSTM (1997, Hochreiter and Schmidhuber, Neural Computation 9:1735) | 0.042 | 5.57 | 0.326 | 17.1 | 78.0 |
| Transformer, whole cache (2017, Vaswani et al., NeurIPS) | 10.0 | 705 | 0.335 | 2107 | 89.9 |
| Transformer, newest position (v3 stream) | 0.0093 | 2.36 | 0.441 | 5.34 | - |

- W5 SURVIVED, 3 of 4: training raises A for MLP, LSTM and the transformer (cache). The Elman RNN is the
  exception: untrained, its random recurrent weights already give a large directed I (82.7). Random
  recurrent networks near the edge of chaos produce directed dynamics with no learning at all, which cuts
  against reading I as anything intent-like. Review flag: W5 is not blind (v3 had shown the direction for
  MLP, RNN and LSTM before the lock; only the transformer cache was new).
- W6 (primary) SURVIVED as locked; UNINFORMATIVE after review flags (Physicist, Philosopher). The
  literal inequality holds: the trained cache I (2107) exceeds 2 x the newest-position I (5.34) and the
  untrained cache I (53.8). Its meaning does not. The untrained cache was locked as the control for the
  shift artefact, and it fails as one: in the Physicist's exploratory rerun, a 32-slot delay line built
  from a source with no arrow of time at all (a time-reversible AR(1), or white noise) scores 12 to 20
  times the trained cache under the same measure, so these magnitudes are set by the conditioning of the
  stacked-pair covariance, not by direction in time. And each model was driven in closed loop by its own
  generated text, so the ordering may come from the token stream (English-like versus near-random)
  moving along the cache, not from anything the network learned to store. The first clause (8192
  shifting units against 64 that do not shift) was close to guaranteed, and the conveyor blow-up was
  known from claude-intent-origins-v1, so the flags also set kind to known-answer. The "cache" is not a
  pure one-slot shift either: keys and values are recomputed each step from absolute learned positions.
  So W6 does not locate the transformer's Gaussian-KL irreversibility in learned cache content, and says
  nothing about where its "time" lives. A test that could, for a later pass: the untrained transformer
  teacher-forced on the trained model's generated text, a position-shuffled cache, and a shift-matched
  delay-line null with no arrow, all locked before the run.
- W7 KILLED in the committed run: the RNN (25.2) beats the MLP (19.7) but the LSTM (17.1) does not.
  This rests on one training run per architecture and is not robust: on the Physicist's rerun with a
  0.36% shorter corpus, W7 is true (RNN 23.0, LSTM 17.4, MLP 16.0). Read it as "v3's survivor is not
  shown", not as a replicated failure.
- W8 KILLED: Spearman rho between trained A and year is 0.2 (v3: -1.0; the Physicist's rerun also gives
  0.2). The transformer is first, but MLP and RNN are out of era order, and the transformer's rank comes
  from the cache magnitude that W6 shows is uninformative. One training run per architecture. Review
  flag: not blind (three of four ranks were seen in v3).
- W9 (report only): trained thetas on the unit scale are 78-90 deg for every model: on this scale all
  four are intent-heavy, like the brain model's cerebellum condition.

## What changed from v3
v3's AI table was INVALID (old estimator). With the fixed estimator: training still raises A in most
architectures, the recurrent-over-MLP intent result fails, chronology fails again, and measuring the
transformer on its cache instead of its newest position changes its standing from last to first,
through the shift structure of the cache, which a delay line with no arrow reproduces and exceeds. Where a quantity is measured decides the answer; that is the
most robust finding here.

## Limits
Toy models (64 units; one training run per architecture, so W7 and W8 rest on one run each; one
generation seed). The brain model is my
reimplementation; v1/v3 code was never committed, so differences from v3 numbers are not evidence. The
Gaussian pair KL is ASSUMED, not shown, to bound the true entropy production here: the Markov pair-KL
identity does not apply to a 16-PC projection of a non-Markov process, and the measure blows up for
near-deterministic maps. "Arrow of time" in this file means this Gaussian-KL irreversibility, nothing more. No
ground truth for awareness in AI models. Conflict of interest: the experimenter is an AI model.
