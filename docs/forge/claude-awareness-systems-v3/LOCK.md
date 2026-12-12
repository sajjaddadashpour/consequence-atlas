# LOCK — System-level awareness v3: one definition for brains, AI models, and physics

Locked 2026-12-11 ~21:05 CST before any v3 number. Informed by v1/v2 failures (not blind on brains).
Requests: "open the awareness umbrella to other species, plants and AI models from early to now",
"see if intent and potential can be more fundamental, even subatomic", "define it at system level".

## System-level definition (substrate-independent)
A system = a state vector x_t observed over time that can be perturbed.
- Intent I = entropy production of its own dynamics: KL divergence (nats/step) between the forward
  and time-reversed joint distribution of (x_t, x_{t+1}), Gaussian estimate on the top 16 principal
  components: I = 0.5 * (tr(Sr^-1 Sf) - 32), Sf = [[C0,C1],[C1^T,C0]], Sr = [[C0,C1^T],[C1,C0]].
  Noise floor: the same estimator on 5 time-shuffled copies (reversible by construction), mean
  subtracted; floored at 0.
- Potential P = integrated differentiation of the response to a kick: LZ76-normalised complexity of the
  significant paired response x spread (fraction of units ever significantly affected). Kick +1 sd on
  16 units; 100-200 paired trials; 40-60 steps.
- Awareness A = P x I.
Consequences that follow from the definition (DERIVED-UNDER-ASSUMPTION, not tested here):
  any closed time-reversible (Hamiltonian / unitary) system has I = 0, so A = 0; equilibrium systems
  have I = 0; systems with no spreading response have P = 0. A > 0 only in open, driven,
  far-from-equilibrium systems that also spread perturbations ("dissipative scramblers").

## Part 1 — brains again (v1 model and parameters, seizure c 4 b 3; NEW seeds 20-29; T 20000)
L1 A puts awake above all five unconscious conditions in >= 9/10 seeds.
L2 I is lower than awake for sleep, seizure AND coma (all three) in >= 9/10 seeds.

## Part 2 — AI models across eras (character-level language models, same corpus and budget)
Corpus: docstrings from the local Python standard library, lower-cased, characters outside
[a-z0-9 .,;:'()-] mapped to space. Models, hidden width 64 (the 64 measured units):
M1 MLP over an 8-character window (2003-style); M2 Elman RNN (1990); M3 LSTM (1997);
M4 Transformer, 2 layers, d 64, 4 heads, context 32 (2017). Each trained 1500 Adam steps
(lr 3e-3, batch 32, sequence 64) and also measured UNTRAINED (same init) as a control.
Operation: closed-loop generation (temperature 1), 5000 steps; x_t = the 64-unit hidden state
(transformer: final-layer residual at the newest position). Kicks: MLP and RNNs at the hidden state;
transformer at its layer-1 output at the kicked position, kept for as long as that position stays in
context (the cache). Paired runs share the sampling random numbers.
K1 Training raises A over the untrained same architecture in >= 3 of 4 architectures.
K2 Both recurrent models (RNN, LSTM) have higher I than the MLP.
K3 The transformer's spread S is at least the MLP's (memory through the cache, not only via tokens).
K4 Chronology: among trained models, A rises with era (MLP 2003 placed by its era, RNN 1990,
   LSTM 1997, Transformer 2017): Spearman rho between A and year >= 0.8.
Ground truth note: there is NO accepted ground truth for awareness in AI models. Part 2 is a map, not
a validation. Conflict of interest: the experimenter is itself an AI model.

## Addendum: PRR angle test (locked 21:15 CST, before the AI results finished and before seeds 30-39)
Source: Sajjad's essay "Philosophical Implications of Prismatic Reflective Relativity" (X, May 2026):
two sovereign axes (Physics: matter, motion; Awareness: information, intent); experience = the
crossing angle theta; 0 deg and 90 deg flatten life; 45 deg is the optimal crossing.
Mapping (my choice): Physics axis = P (integrated response repertoire), Awareness axis = I (intent).
With P = r cos(theta), I = r sin(theta): A = P*I = (r^2/2) sin(2 theta), zero at 0/90, maximal at 45.
Scaling (my choice): each axis divided by its maximum over the conditions of that data set;
theta = atan2(I/I_max, P/P_max) in degrees.
Q1 (brains, NEW seeds 30-39): awake has the theta closest to 45 deg of all six conditions in >= 8/10 seeds.
Q2 (brains): every unconscious condition is farther from 45 deg than awake, on the seed-mean theta.
Q3 (AI, trained models): exploratory only (no ground truth): report each model's theta.
Caveat: theta depends on how the axes are scaled; a different scaling is a different test.
