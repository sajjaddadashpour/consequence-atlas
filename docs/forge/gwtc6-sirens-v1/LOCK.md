# LOCK — GWTC-6 standard-siren H0 and GW-friction (arXiv:2612.23218)
Locked: 2026-12-16 ~01:20 CST, before any code was run.
Paper: LVK Collaboration, "GWTC-6: Constraints on the Cosmic Expansion Rate and Modified Gravitational-Wave Propagation", arXiv:2612.23218v1 (posted Tue 15 Dec 2026 list), not refereed.
Disclosure: NOT BLIND. I read the abstract, Eq.2-7 and parts of Table 4/5 before locking, and did rough mental arithmetic on P2 (suspected mismatch) before writing this file.

## Inputs (IMPORTED, quoted from the paper unless marked)
- Baseline dark+bright (DES r-band, FullPop-4.0): H0 = 71.9 +8.8 −6.3 (68.3% ET CI); 90%: +14.9 −9.8. 303 events.
- Spectral sirens FullPop-4.0 baseline (Default spin? see text): 68.7 +12.2 −12.1.
- Spectral, Default Gaussian spin: 70.7 +13.0 −11.4. Spectral, Transition Gaussian spin: 65.0 +9.6 −8.8.
- Text claims: Transition gives "24.7% reduction in uncertainty compared to the default spin model" and "27.6% improvement with respect to our baseline spectral sirens".
- Dark-only (abstract-quoted text): 71.0 +11.6 −11.0. Spectral+Bright: 71.0 +9.3 −6.4.
- 8.5% improvement vs GWTC-5.0; O4c adds 61 events to a total of 303 (so 242 before).
- Xi0 = 1.1 +0.4 −0.3; c_M = 0.7 +1.4 −1.3 (GR: Xi0 = 1, c_M = 0).
- IMPORTED external: Planck 2018 H0 = 67.4 ± 0.5; SH0ES (Riess+2022) 73.04 ± 1.04; GW170817 bright siren alone 70.0 +12.0 −8.0 (Abbott+2017 Nature 551, 85).

## Definitions (ASSUMED)
- "Uncertainty" = full 68.3% interval width (upper+lower). Reduction = 1 − W_new/W_old.
- Tension = |ΔH0| / sqrt(σ_side² + σ_ext²), σ_side = the paper's half-width on the side facing the external value.
- Split-normal approximation for asymmetric posteriors when multiplying.

## Predictions (falsifiable, numeric tolerance)
- P1: 24.7% (Transition vs Default) reproduced from 68.3% widths within ±0.5 percentage points.
- P2: 27.6% (Transition vs baseline spectral 68.7 +12.2 −12.1) reproduced from 68.3% widths within ±0.5 pp. (Expected to FAIL from mental arithmetic; locked anyway as a bookkeeping check; alternative definitions (90% widths, fractional widths) will be reported but cannot rescue the prediction.)
- P3: Baseline vs Planck < 1.0σ and vs SH0ES < 1.0σ (paper: "compatible with both").
- P4: GR values lie inside the 68.3% CIs of Xi0 and c_M (trivial bookkeeping).
- P5: Observed 8.5% improvement is ≤ the pure counting-statistics expectation 1 − sqrt(242/303) (+1 pp slack), i.e. GW170817 + mass-spectrum systematics dominate and new BBHs add less than sqrt(N). DERIVED expectation computed in code.
- P6: Product of split-normal(GW170817 alone 70.0 +12.0 −8.0) and split-normal(dark-only 71.0 +11.6 −11.0) reproduces baseline median within ±2.0 and 68.3% width within ±3.0 of 15.1. (ASSUMES the two are independent; they are not strictly, since the dark analysis shares the population model.)
- P7 (CONJECTURE / forecast, NOT-TESTABLE-YET): under 1/sqrt(N) scaling from the baseline, number of comparable sirens to separate Planck from SH0ES at 3σ. Reported, not scored.
