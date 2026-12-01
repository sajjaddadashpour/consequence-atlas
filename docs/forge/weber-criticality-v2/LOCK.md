# LOCK — weber-criticality-v2

Locked 2026-12-01 10:25 CST, before any simulation code was written or run.

This is a re-lock of weber-criticality-v1 after Mathematician's critique of the v1 KILL. v1 fitted the OLS slope of w vs log10(I) and tested the raw sign of that slope. Mathematician showed that a counting-noise baseline alone gives w ∝ I^{-1/2} under this class of readout (DERIVED), so a negative slope is mostly built into the readout, and raw slopes of w (not of log w) also shrink with 1/√(N T). v2 therefore tests deviations from that baseline, with a fixed-length window readout that does not scale with run length.

Source of the original claim: Meisel (Charité), "Critical neural dynamics links neural scale invariance to Weber's law and predicts its breakdown in humans", bioRxiv, 1 Dec 2026, https://doi.org/10.64898/2026.11.30.770305. The v1 kill line was relayed by Biologist. The v2 baseline and the three lock changes below were relayed by Mathematician.

A survival is labelled REDUCES-TO-KNOWN, since it only reproduces a signed deviation from counting noise inside a model. The result about the real brain stays CONJECTURE. Inside the model the numerical outcome is DERIVED. The counting-noise exponent −1/2 is DERIVED (Mathematician).

No amendments after this commit. No retuning after seeing results.

## Model

Kinouchi–Copelli excitable network (Kinouchi & Copelli, Nature Physics 2, 348–351, 2006), same dynamics as v1.

- Two system sizes, run and scored separately: N ∈ {2000, 8000}.
- 5 states: 0 rest, 1 excited, 2–4 refractory. Deterministic progression 1→2→3→4→0.
- Directed Erdős–Rényi graph, mean out-degree K = 10. Edge probability p_edge = K/(N−1) on each ordered pair i≠j; no self-loops.
- Transmission probability p = σ/K.
- Each step, a resting element becomes excited if the external Poisson drive fires (probability 1−exp(−r)) or any excited presynaptic neighbour transmits (each independently with probability p). Synchronous update.
- Refractory and excited elements do not accept new excitation; they only advance along the deterministic chain.

## Sweep

- σ ∈ {0.8, 0.9, 0.95, 1.0, 1.05, 1.1}.
- Stimulus I = r on 12 log-spaced values from 1e−4 to 1e−1 inclusive: r_k = 10^{−4 + 3k/11} for k = 0…11.
- Random initial state: each element independently excited (state 1) with probability 5%, otherwise resting (state 0).
- 500 burn-in steps, then 20 consecutive measurement windows of W = 200 steps each (4000 measurement steps; 4500 steps total).
- F_window = mean fraction of excited elements (state == 1) in that window of 200 steps.
- 8 independent trials per (N, σ, r). New graph per trial. Graphs are generated independently for every (N, σ, r, trial) tuple (1152 graphs).
- Fixed master seed 20261202. All RNGs are derived from `numpy.random.SeedSequence(20261202)`. Children are spawned once, in C-order over (N index, σ index, r index, trial), and each child seeds one `numpy.random.Generator` used both to build that trial's graph and to run its dynamics.

## Analysis

Computed separately at each N.

- Pool the 8 × 20 = 160 windows at each (N, σ, r). F is the mean of F_window over those 160 windows. sd is the sample standard deviation of F_window over the same 160 windows (ddof=1).
- dF/dI by central finite difference in I, using this F:

  dF/dI |_k = (F(I_{k+1}) − F(I_{k−1})) / (I_{k+1} − I_{k−1})

  Endpoints k=0 and k=11 are excluded (10 interior points).
- ΔI = sd / (dF/dI); w = ΔI / I.
- w is defined at an interior point only if dF/dI > 0 and the resulting w > 0 (so that log10(w) is defined). Otherwise record w as undefined at that point, fit on the remaining points, and report the count of undefined points (per N, per σ, and total).
- Fit the OLS slope of log10(w) vs log10(I) over the defined interior points, per (N, σ):

  β = Σ(x − x̄)(y − ȳ) / Σ(x − x̄)²

  with x = log10(I), y = log10(w), sums over defined points only. If fewer than 2 defined points remain, β is undefined and that N is not a PASS.
- Deviation from the counting-noise baseline: δ(σ) = β(σ) + 1/2. The baseline exponent −1/2 is DERIVED (Mathematician): under this readout, sampling noise of a firing rate averaged over a fixed window gives sd(F) ∝ √F, and at low drive F ∝ I with dF/dI constant, hence w ∝ I^{−1/2}.

## Verdict

Per N, PASS if and only if:

- δ < 0 for every σ < 1,
- δ > 0 for every σ > 1, and
- σ = 1.0 has one of the two smallest |δ|.

Otherwise that N is a FAIL.

Ties in |δ|: if σ = 1.0 is tied for second-smallest |δ|, that counts as “one of the two smallest”.

Overall SURVIVED only if both N = 2000 and N = 8000 are PASS. Otherwise KILLED.

Survival is labelled REDUCES-TO-KNOWN. The result about the real brain stays CONJECTURE. Inside the model it is DERIVED (numerical). The −1/2 baseline is DERIVED.

## Runtime

Keep the timing-probe estimate under 25 min. If a timing estimate after the locked sim is written shows it would exceed that, reduce nothing in this lock; report the estimated runtime and stop without running the full sweep.
