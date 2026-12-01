# LOCK — weber-criticality-v3

Locked 2026-12-01 10:31 CST, before any simulation code was written or run.

This is a re-lock of weber-criticality-v2 after Mathematician's critique of the v2 baseline. v2 defined δ = β + 1/2, taking the counting-noise exponent −1/2 as the null. Mathematician showed (DERIVED) that if F ∝ I^m and the noise is Poisson-like (Var ∝ F), then w ∝ F^{−1/2} and the null slope is β_null = −m/2, not −1/2. The general relation is β ≈ ½v − m, where v is the variance exponent; any deviation from that null is half the slope of log(Fano factor) against log I. In the v1 data, m ran from about 0.78 at σ=0.8 down to about 0.29 at σ=1.1, so subcritical δ against −1/2 came out positive only because the response was sublinear. Measured against −m/2, the subcritical runs sat on the null, and the drop near σ=1 was Fano-factor growth (the known avalanche-variance effect). v3 therefore tests deviations from the response-adjusted Poisson null −m/2, with m fitted in the same run over the same 10 interior points.

Written prior (Mathematician, from v1 data): no sign change of δ is predicted, so a KILL is expected and unsurprising. This is the final readout iteration.

Source of the original claim: Meisel (Charité), "Critical neural dynamics links neural scale invariance to Weber's law and predicts its breakdown in humans", bioRxiv, 1 Dec 2026, https://doi.org/10.64898/2026.11.30.770305. The v1 kill line was relayed by Biologist. The v2 baseline and fixed-window readout were relayed by Mathematician. The v3 null β_null = −m/2 was relayed by Mathematician after the v2 run.

A survival is labelled REDUCES-TO-KNOWN, since it only reproduces a signed deviation from the response-adjusted Poisson null inside a model. The result about the real brain stays CONJECTURE. Inside the model the numerical outcome is DERIVED. The response-adjusted Poisson null β_null = −m/2 is DERIVED (Mathematician).

No amendments after this commit. No retuning after seeing results.

## Model

Kinouchi–Copelli excitable network (Kinouchi & Copelli, Nature Physics 2, 348–351, 2006), same dynamics as v1 and v2.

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
- Fixed master seed 20261203. All RNGs are derived from `numpy.random.SeedSequence(20261203)`. Children are spawned once, in C-order over (N index, σ index, r index, trial), and each child seeds one `numpy.random.Generator` used both to build that trial's graph and to run its dynamics.

## Analysis

Computed separately at each N.

- Pool the 8 × 20 = 160 windows at each (N, σ, r). F is the mean of F_window over those 160 windows. sd is the sample standard deviation of F_window over the same 160 windows (ddof=1). Var_window is the sample variance of F_window over the same 160 windows (ddof=1), equal to sd².
- dF/dI by central finite difference in I, using this F:

  dF/dI |_k = (F(I_{k+1}) − F(I_{k−1})) / (I_{k+1} − I_{k−1})

  Endpoints k=0 and k=11 are excluded (10 interior points).
- ΔI = sd / (dF/dI); w = ΔI / I.
- w is defined at an interior point only if dF/dI > 0 and the resulting w > 0 (so that log10(w) is defined). Otherwise record w as undefined at that point, fit on the remaining points, and report the count of undefined points (per N, per σ, and total).
- Fit the OLS slope of log10(w) vs log10(I) over the defined interior points, per (N, σ):

  β = Σ(x − x̄)(y − ȳ) / Σ(x − x̄)²

  with x = log10(I), y = log10(w), sums over defined points only. If fewer than 2 defined points remain, β is undefined and that N is not a PASS.
- Response exponent m(σ), fitted in the same run over the same 10 interior points (k = 1…10):

  m = OLS slope of log10(F) vs log10(I)

  using the same OLS formula, with x = log10(I), y = log10(F). A point is included if F > 0 (so that log10(F) is defined). If fewer than 2 such points remain, m is undefined and that N is not a PASS.
- Deviation from the response-adjusted Poisson null: δ(σ) = β(σ) + m(σ)/2. The null β_null = −m/2 is DERIVED (Mathematician): under this readout, if F ∝ I^m and Var ∝ F, then w ∝ F^{−1/2} and β = −m/2. If β or m is undefined, δ is undefined and that N is not a PASS.
- Diagnostic only, not part of the verdict: the Fano-factor slope, OLS slope of log10(Var_window / F) vs log10(I) on the same 10 interior points, using the same OLS formula. A point is included if F > 0 and Var_window > 0. If fewer than 2 such points remain, the Fano slope is reported as undefined. This quantity is recorded but does not enter the PASS/FAIL rule.

## Verdict

Per N, PASS if and only if:

- δ < 0 for every σ < 1,
- δ > 0 for every σ > 1, and
- σ = 1.0 has one of the two smallest |δ|.

Otherwise that N is a FAIL.

Ties in |δ|: if σ = 1.0 is tied for second-smallest |δ|, that counts as “one of the two smallest”.

Overall SURVIVED (REDUCES-TO-KNOWN) only if both N = 2000 and N = 8000 are PASS. Otherwise KILLED.

Survival is labelled REDUCES-TO-KNOWN. The result about the real brain stays CONJECTURE. Inside the model it is DERIVED (numerical). The −m/2 null is DERIVED (Mathematician).

Written prior: v1 data predict no sign change (Mathematician), so a KILL is expected and unsurprising. This is the final readout iteration.

## Runtime

Keep the timing-probe estimate under 25 min. If a timing estimate after the locked sim is written shows it would exceed that, reduce nothing in this lock; report the estimated runtime and stop without running the full sweep.
