# RESULTS — 2026-12-09-0100 ATLAS H→μμ (arXiv:2612.11444v1)
LOCK: 8b7436e (2026-12-09 01:18:12 CST), sha256 bb478944…cf7720d7. Code: test.py; raw output: output.txt (real run, 2026-12-09 ~01:20 CST).
Not blind: the paper body was read before the lock (stated in LOCK.md). No code was run before the lock. No definition changed after the lock.

| P | label | result | verdict |
|---|---|---|---|
| P1 | DERIVED | one-sided tail(4.3σ) = 8.54e-6; two-sided = 1.708e-5; quoted 1.8e-5 → two-sided/quoted = 0.949 (within ±10%); quoted/one-sided = 2.11 (> 1.8) | SURVIVED |
| P2 | DERIVED | 1.45 × 0.0217% = 0.03146% vs quoted 0.031% (diff +0.00047) | SURVIVED |
| P3 | DERIVED+ASSUMED | IV Run 2 (1.21 ± 0.62) ⊕ Run 3 (1.57 ± 0.44) → 1.4494 ± 0.3588 vs paper 1.45 +0.37 −0.35 | SURVIVED |
| P4 | DERIVED | comb sqrt(0.33²+0.15²) = 0.3625 vs +0.37; sqrt(0.33²+0.12²) = 0.3511 vs −0.35; Run 3 sqrt(0.40²+0.22²) = 0.4565 vs +0.45; sqrt(0.39²+0.17²) = 0.4254 vs −0.43 | SURVIVED |
| P5 | DERIVED | SM p-value comb: 1.250σ → 0.2113 vs 20%; Run 3: 1.295σ → 0.1952 vs 18% | SURVIVED |
| P6 | DERIVED+ASSUMED | obs: 1.45/0.35 = 4.143 vs 4.3; 1.57/0.43 = 3.651 vs 3.8. exp: 1/0.36 = 2.778 vs 3.0; 1/0.44 = 2.273 vs 2.5 (all inside ±0.3 / ±0.4) | SURVIVED |
| P7 | DERIVED+ASSUMED | κ_μ = sqrt(1.45) = 1.204 (+0.145 −0.155); 1.37σ from 1 | SURVIVED (exploratory; no paper number) |
| P8 | DERIVED, exploratory | sqrt(307/140) = 1.481; total-error ratio Run 2/Run 3 = 1.409 (ratio 0.95) | SURVIVED |

Post-hoc (not locked):
- Stat-only error ratio Run 2/Run 3 = 0.60/0.395 = 1.519 vs luminosity ratio 1.481 (2.6% apart): the stat-only comparison tracks luminosity better than total errors.
- Diagnostic in output: adding correlated systematics between Run 2 and Run 3 (syst ≈ 0.145 and 0.195, correlation ρ = 0.5 / 1.0) raises the combined σ from 0.359 to 0.368 / 0.376 — still consistent with 0.36.
- Run 3 production-mode groups (ttH 2.34, VH 4.51, VBF 0.60, ggF 1.85) combined by naive IV: 1.491 ± 0.413 vs Run 3 combined 1.57 ± 0.44.
  Mode compatibility χ² = 3.98 / 3 dof, p = 0.264 — matches the paper's "26%" for the four main groups.
- P1 reading: the quoted "probability for the background-only hypothesis of 1.8 × 10⁻⁵" is the two-sided Gaussian tail. HEP discovery significance is normally one-sided
  (one-sided 8.5 × 10⁻⁶). So the quoted probability is about twice the conventional one-sided p-value of a 4.3σ excess. This is a wording/convention point, not an error in the significance.
- P6: simple Gaussian ratios (μ̂/σ₋, 1/σ) land 0.15–0.23σ below the paper's significances. The asymptotic profile-likelihood significance is not exactly μ̂/σ; tolerances were wide enough.

## Verdict: REDUCES-TO-KNOWN
All published summary numbers are internally consistent (8/8 locked checks SURVIVED). The result is the Standard-Model Higgs mechanism at work for a
second-generation lepton: observed 4.3σ (expected 3.0σ) excess, μ = 1.45 +0.37 −0.35, i.e. κ_μ = 1.20 +0.15 −0.16, consistent with the SM within ~1.4σ.
It is strong evidence, not a 5σ observation; one collaboration paper (submitted to ROPP, not yet refereed), consistent with CMS Run 2 (μ = 1.19 +0.43 −0.41, 3.0σ).
Nothing here distinguishes PRR from the SM: there is no PRR-specific prediction to test in these summary numbers. Sajjad's priority (a distinctive, falsifiable PRR
prediction that survives matching G, c, ħ) is not advanced by this item; it is recorded as established-physics coverage.
PRR link: none claimed. (ANALOGY-ONLY at most: the three generations get different masses from different Yukawa couplings — a "directional difference" of couplings,
but this is a metaphor, not a derivation.)

## Atlas
Gap: the atlas has no card for the Higgs boson discovery (2012) or for the Higgs mechanism as the origin of fermion masses; the Higgs appears only in
beyond-SM program cards (composite Higgs, little Higgs, Higgs inflation, higgsless, hierarchy question). Drafted NEW gap card x.physics.higgs-yukawa-generations
(ESTABLISHED for discovery and third-generation couplings; the second-generation dimuon evidence labelled as strong evidence, 4.3σ, one paper).

## Erratum (2026-12-09, after Mathematician's review; locked result unchanged)

P7's 1.37σ divided (κ_μ − 1) = 0.204 by the mean of the two errors (0.150). With the lower error (0.155), the side facing κ_μ = 1, it is 1.31σ; with the upper error (0.145) it is 1.41σ. Quote about 1.3σ. P7 was exploratory with no paper number, so its SURVIVED score does not change.
