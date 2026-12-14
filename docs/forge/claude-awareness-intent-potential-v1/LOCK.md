# LOCK — Awareness as Intent x Potential (claude-awareness-intent-potential-v1)

Locked 2026-12-11 ~20:45 CST by Claude, before any measure was computed.
Origin: Sajjad once tried to quantize awareness with an *intent* variable and a *potential* variable.
This test turns that into definite measures and scores them against facts about when brains are and
are not conscious. Status of everything here: CONJECTURE, tested in a toy model (ANALOGY-ONLY to brains).

## Definitions (my formalisation; Sajjad's own definitions may differ and would be a v2)
- Potential P = how many distinguishable things the system can do in response to a push:
  a PCI-like score. Kick module 1, run paired (kicked / not kicked, same noise) trials, average the
  difference, binarize significant entries (|mean| > 3 SE and > 0.01), and compute Lempel-Ziv (LZ76)
  complexity of the binary node x time matrix, normalised by L*H(p)/log2(L) (Casali et al. 2013 style).
- Intent I = how strongly the system's dynamics have a direction in time (arrow of time, non-equilibrium):
  from spontaneous activity, lag-1 covariance C; I = ||C - C^T||_F / ||C + C^T||_F.
  (IMPORTED motivation: irreversibility drops in deep sleep and anaesthesia; de la Fuente et al. 2023,
  Deco et al. 2022.)
- Awareness candidate A = P x I.
- Baselines: activity variance V, mean absolute pairwise correlation R (integration proxy).

## Model (same for all conditions unless stated)
64 rate units; x_{t+1} = tanh(g * W x_t + c * mean(x_t) - b * u_t) + sigma * noise;
u_{t+1} = u_t + (x_t - u_t) / tau_u (adaptation). W: 4 modules of 16, within-module p = 0.3,
between p = 0.05, Gaussian weights, spectral radius scaled to 1. sigma = 0.3, tau_u = 25.
Conditions (ground truth IMPORTED from human/animal data, by analogy):
1. awake (CONSCIOUS): g = 0.95, c = 0, b = 0.
2. nrem_anaesthesia (unconscious; slow-wave bistability): g = 0.95, c = 2.0, b = 2.0.
3. seizure (unconscious; hypersynchrony): g = 0.95, c = 6.0, b = 0.
4. coma (unconscious; weak coupling): g = 0.2, c = 0, b = 0.
5. cerebellum (unconscious despite many neurons; parallel feedforward): 8 independent chains of 8
   units, each unit drives the next, weights 0.95, g = 1.
6. feedforward (unconscious per IIT-style arguments; no recurrence): W = strictly lower-triangular
   part of a random matrix, rescaled so the row-norm mean equals awake's, g = 0.95.

## Regime checks (measure-blind manipulation checks)
Parameters above may be adjusted ONLY to pass these, without computing P, I, A, V or R, and every
adjustment is disclosed in RESULTS.md:
- awake: mean |pairwise corr| of spontaneous activity in [0.03, 0.5]; fraction |x| > 0.95 below 0.1.
- nrem_anaesthesia: bimodality coefficient of the global mean signal > 0.555.
- seizure: mean pairwise corr > 0.8.
- coma: mean |pairwise corr| < 0.03.
- cerebellum and feedforward: structure by construction.

## Locked predictions (10 seeds; T = 20000 spontaneous steps after 1000 burn-in; 200 kick trials, 60 steps)
H1 P alone ranks awake above every unconscious condition in >= 9/10 seeds.
H2 I alone FAILS: I(feedforward) >= I(awake) or I(cerebellum) >= I(awake) in >= 9/10 seeds
   (feedforward systems are maximally "directed", so intent alone over-attributes awareness).
H3 A = P x I ranks awake above every unconscious condition in >= 9/10 seeds.
H4 (the new claim) A's margin, (A_awake - max_unconscious A) / A_awake, mean over seeds, exceeds P's
   corresponding margin.
H5 Baselines V and R each misrank at least one condition (in >= 9/10 seeds).
Verdicts SURVIVED/KILLED. No change after the first measure run.

## Addendum (disclosed before the measure run): kick size and regime adjustment
- Kick size was not stated above; fixed at +1.0 on the 16 units of module 1 before the measure run.
- Seizure failed its regime check (mean corr 0.0: stuck at saturation). Tried, measure-blind:
  (c,b) = (6,1) fail, (6,3) fail, (4,3) PASS (corr 0.891), (8,4) fail. Locked seizure = c 4, b 3.
