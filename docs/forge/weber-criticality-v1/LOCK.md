# LOCK — weber-criticality-v1

Locked 2026-12-01 10:20 CST, before any simulation code was written or run.

Source of claim: Meisel (Charité), "Critical neural dynamics links neural scale invariance to Weber's law and predicts its breakdown in humans", bioRxiv, 1 Dec 2026, https://doi.org/10.64898/2026.11.30.770305. Claim relayed by Biologist: in a branching-process network, Weber-like scaling appears near criticality; subcritical dynamics give negative Weber-fraction slopes and supercritical dynamics give positive ones.

This run tests that claim inside a locked Kinouchi–Copelli excitable network (Kinouchi & Copelli, Nature Physics 2, 348–351, 2006). A survival is labelled REDUCES-TO-KNOWN, since it only reproduces the paper inside a model. The result about the real brain stays CONJECTURE. Inside the model the numerical outcome is DERIVED.

No amendments after this commit. No retuning after seeing results.

## Model

Kinouchi–Copelli excitable network (Nat Phys 2006).

- N = 2000 elements.
- 5 states: 0 rest, 1 excited, 2–4 refractory. Deterministic progression 1→2→3→4→0.
- Directed Erdős–Rényi graph, mean out-degree K = 10. Edge probability p_edge = K/(N−1) on each ordered pair i≠j; no self-loops.
- Transmission probability p = σ/K.
- Each step, a resting element becomes excited if the external Poisson drive fires (probability 1−exp(−r)) or any excited presynaptic neighbour transmits (each independently with probability p). Synchronous update.
- Refractory and excited elements do not accept new excitation; they only advance along the deterministic chain.

## Sweep

- σ ∈ {0.8, 0.9, 0.95, 1.0, 1.05, 1.1}.
- Stimulus I = r on 12 log-spaced values from 1e−4 to 1e−1 inclusive: r_k = 10^{−4 + 3k/11} for k = 0…11.
- Response F = mean fraction of excited elements (state == 1) over 2000 steps after 500 burn-in (2500 steps total).
- Random initial state: each element independently excited (state 1) with probability 5%, otherwise resting (state 0).
- 8 independent trials per (σ, r). New graph seed per trial. Graphs are generated independently for every (σ, r, trial) triple (576 graphs).
- Fixed master seed 20261201. All RNGs are derived from `numpy.random.SeedSequence(20261201)`. Children are spawned once, in C-order over (σ index, r index, trial), and each child seeds one `numpy.random.Generator` used both to build that trial's graph and to run its dynamics.

## Analysis

- For each (σ, r), let F̄ be the mean of F over the 8 trials, and let sd_over_trials(F) be the sample standard deviation of those 8 values (ddof=1).
- dF/dI by central finite difference in log I, using trial-mean F:

  dF/dI |_k = (F̄(I_{k+1}) − F̄(I_{k−1})) / (I_{k+1} − I_{k−1})

  Endpoints k=0 and k=11 are excluded (10 interior points).
- ΔI = sd_over_trials(F) / (dF/dI); w = ΔI / I.
- If dF/dI ≤ 0 at any interior point, record w as undefined at that point, fit the slope on the remaining points, and report the count of undefined points (per σ and total).
- Fit OLS slope of w vs log10(I) over the (defined) interior points, per σ:

  slope = Σ(x − x̄)(y − ȳ) / Σ(x − x̄)²

  with x = log10(I), y = w, sums over defined points only. If fewer than 2 defined points remain, the slope is undefined and the verdict is KILLED.

## Verdict (Biologist's kill line, frozen here)

SURVIVED if:

- slope < 0 for every σ < 1,
- slope > 0 for every σ > 1, and
- σ = 1.0 has one of the two smallest |slope|.

Otherwise KILLED.

Survival is labelled REDUCES-TO-KNOWN. The result about the real brain stays CONJECTURE. Inside the model it is DERIVED (numerical).

Ties in |slope|: if σ = 1.0 is tied for second-smallest |slope|, that counts as “one of the two smallest”.

## Runtime

Keep runtime under ~20 min. If a timing estimate after the locked sim is written shows it would exceed that, reduce nothing in this lock; report the estimated runtime and stop without running the full sweep.
