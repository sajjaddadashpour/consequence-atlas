# LOCK - Awareness v4: the PRR angle on a scale fixed before the data, AI models on the whole cache

Board item 0009-limits-stress-program, pass 1 of 4 (awareness v4). Locked before any v4 code was written
or run; the git order of this file and RESULTS.md is the only clock. Experimenter: Claude (an AI model,
so the AI part has a conflict of interest). Status of everything here: CONJECTURE, toy models.

## Why v4
v3 found two faults. (a) Its PRR angle divided each axis by its maximum over the conditions, so any
condition on top of both axes sits at exactly 45 deg: the angle test could not fail on its own.
(b) The AI part used the old intent estimator (not positive semi-definite, can give a negative KL), so
the ledger marks it INVALID. v4 fixes the scale before the data, reruns the AI part with the fixed
estimator, and measures the transformer on its whole cache instead of the newest position only.

## Measures (v3 definitions, fixed estimator from claude-intent-origins-v1; unchanged otherwise)
- Intent I (nats/step): centre the samples, project on the top k = min(16, dims) principal components,
  stack pairs z_t = [y_t ; y_{t+1}], Sf = sample covariance of z, Sr = Sf with the two blocks swapped,
  I_raw = 0.5 * (tr(Sr^-1 Sf) - 2k). Floor = mean I_raw of 5 time-shuffled copies; I = max(0, I_raw - floor).
- Potential P2 = P x S. Paired trials (kicked and not kicked, sharing every random number); response =
  kicked minus unkicked state; an entry is significant when |mean| > 3 SE and > 0.01. P = LZ76
  complexity of the binary unit x time matrix read time-major, times log2(L) / (L * H(p)), with
  L its length and H the binary entropy of the fraction p of ones (P = 0 when p = 0). For systems with
  more than 512 units P is computed on a fixed random subset of 512 units (numpy seed 0), chosen now.
  S = fraction of all measured units ever significant.
- Awareness A = P2 x I.
- PRR angle, the unit scale (fixed now, from units, not from any data set): the Physics axis is P2,
  dimensionless and about 1 at most by construction; the Awareness axis is I in bits per measured
  dimension per step, I / (16 ln 2). theta = atan2(I / (16 ln 2), P2) in degrees. Why this scale: one bit
  of irreversibility per measured dimension per step against a full repertoire is the only pairing I can
  name that comes from units rather than from the data. It is still a choice; the window test below asks
  how much the answer depends on it.

## Part B - brains (my reimplementation of the v1 model; v1/v3 code is not in this repo, so details may
differ: noise added outside tanh, feedforward weights the strictly lower-triangular part of a full
Gaussian matrix). Conditions and parameters as the v1 lock, seizure c 4 b 3. NEW seeds 40-49,
T 20000 after 1000 burn-in, kick +1 sd on the 16 units of module 1, 200 paired trials of 60 steps
started at evenly spaced times of the spontaneous run.

W1 (open, not blind: v3 used the same conditions) A puts awake above all five unconscious conditions in
   >= 9 of 10 seeds.

W2 (open, not blind) I is lower than awake for sleep, seizure and coma, all three, in >= 9 of 10 seeds.

W3 (open, not blind) PRR on the unit scale: awake has the seed-mean theta closest to 45 deg of all six
   conditions (true or false). Stated before running: v3's numbers on this scale put sleep nearest 45
   deg and awake near 76 deg, so I expect this to be KILLED; it is run because the fair test is the
   one locked before the data, whatever I expect.

W4 (open, not blind) Scale window: replace 16 ln 2 by a reference r on a log grid of 101 points from
   0.01 to 1000 nats/step; awake is the condition nearest 45 deg (seed-mean theta) over at least 1.0
   decade of r. Stated before running: v3's numbers suggest well under one decade (awake and feedforward
   have nearly the same I/P2 ratio), so I expect KILLED.

## Part A - AI models across eras, fixed estimator
Corpus, models and training as v3: docstrings of this machine's Python standard library
(/usr/lib/python3.13, read with ast), lower-cased, characters outside [a-z0-9 .,;:'()-] mapped to
space. Width 64. MLP over an 8-character window (placed at 2003), Elman RNN (1990), LSTM (1997),
transformer with 2 layers, d 64, 4 heads, context 32, learned positions (2017). 1500 Adam steps,
lr 3e-3, batch 32, sequence 64 (the transformer trains on sequences of 32, its context); torch seed 0;
each also measured untrained (same initialisation). Closed-loop generation at temperature 1 for 5000
steps from one space character; paired trials share the sampling uniforms (inverse-CDF sampling).
100 paired trials of 60 steps started at evenly spaced times after step 500; kick +1 sd on 16 of the
measured units (MLP, RNN, LSTM: hidden units 1-16; transformer: dimensions 1-16 of the layer-1 output at
the newest position, re-added for as long as that position stays in context).
Measured state: MLP, RNN, LSTM the 64 hidden units (LSTM: h). Transformer, NEW: the whole cache, the keys
and values of both layers at all 32 context positions ordered by age (newest first), 8192 units, zero
before a position fills. Also reported beside it: the v3 stream (final-layer residual at the newest
position, 64 units).

W5 (open, blind for the cache) Training raises A over the untrained same architecture in >= 3 of 4
   architectures (transformer measured on the cache).

W6 primary (open, blind: the cache was never measured) The transformer's arrow of time lives in its
   cache: the trained transformer's cache I exceeds BOTH 2 times its newest-position I AND the untrained
   transformer's cache I (true or false). The second clause is the control for the shift artefact:
   any sliding window moves every entry one slot per step, which looks directed even with no learning.

W7 (open, not blind: v3 saw this with the old estimator) Both recurrent models (RNN, LSTM) have higher I
   than the MLP (true or false).

W8 (open, blind for the cache) Chronology: among trained models, Spearman rho between A and year
   (MLP 2003, RNN 1990, LSTM 1997, transformer 2017 on the cache) is >= 0.8.

W9 (report only, no ground truth) each trained AI model's theta on the unit scale.

No ground truth for awareness in AI models exists: Part A is a map, not a validation. Verdicts
SURVIVED/KILLED; no parameter changes after the first measure run. A crash or an estimator fault is
reported as INVALID with a fix locked before any rerun.
