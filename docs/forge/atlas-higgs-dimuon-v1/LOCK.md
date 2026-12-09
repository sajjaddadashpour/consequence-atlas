# LOCK — ATLAS H→μμ (arXiv:2612.11444): internal-consistency and SM-translation checks, overnight scan 2026-12-09

Locked 2026-12-09 ~01:20 CST, BEFORE any test code was written or run.
Honesty note on blinding: the paper body (results section, Fig. 4, Table 4, conclusions) was read before this lock, to quote its numbers.
The predictions below are therefore NOT blind. They are fixed before computation and are consistency/translation checks of published
summary numbers, not a re-analysis of the likelihood (no ATLAS likelihood or spectra are public in machine-readable form tonight).

## Source
ATLAS Collaboration, "Measurement of the H → μ⁺μ⁻ decay in pp collisions with the ATLAS detector", arXiv:2612.11444v1
(submitted 2026-12-07 16:40 UTC = 10:40 CST; hep-ex; comment: submitted to ROPP). Announced on the Tuesday 8 Dec arXiv list, which the
incomplete 2026-12-08 overnight run did not scan. CERN/ATLAS news release 8 Dec 2026:
https://atlas.cern/Updates/News/Higgs-dimuon-Run3 . paper.txt / paper.pdf / paper.html in this folder.

## Published numbers used (IMPORTED, quoted from paper v1)
- Run 3: 307 fb⁻¹ at √s = 13.6 TeV (2022–2026); Run 2: 140 fb⁻¹ at √s = 13 TeV.
- Run 3 alone: μ = 1.57 +0.45 −0.43; observed (expected) significance 3.8σ (2.5σ); agreement with SM p-value 18%.
- Run 3 Table 3 uncertainty breakdown: stat −0.39 +0.40; syst −0.17 +0.22 (spurious signal −0.11 +0.11, theory −0.07 +0.10,
  muon −0.07 +0.09, jets/flavour −0.06 +0.07, luminosity −0.03 +0.06, other −0.06 +0.08); total −0.43 +0.45.
- Fig. 4: Run 2 combined μ = 1.21 +0.63 −0.61 (stat +0.60 −0.60, syst +0.17 −0.12); Run 3 combined 1.57 +0.45 −0.43 (stat +0.40 −0.39, syst +0.22 −0.17);
  Run 2+3 combined 1.45 +0.37 −0.35 (stat +0.33 −0.33, syst +0.15 −0.12).
  Run 3 production-mode groups: ttH 2.34 +2.27 −2.02; VH 4.51 +2.39 −2.27; VBF 0.60 +0.70 −0.66; ggF 1.85 +0.56 −0.54.
- Combination text: μ = 1.45 ± 0.33 (stat) +0.15 −0.12 (syst); observed (expected) 4.3σ (3.0σ);
  "The observed significance corresponds to a probability for the background-only hypothesis of 1.8 × 10⁻⁵"; SM p-value 20%.
- B(H→μμ) = (0.031 ± 0.008)% (combined, assuming SM production cross-sections); SM prediction B(H→μμ) = (0.0217 ± 0.0004)% (also intro: (2.17 ± 0.04) × 10⁻⁴).
- Earlier results quoted by the paper: CMS Run 2 μ = 1.19 +0.43 −0.41, 3.0σ (2.5σ); ATLAS Run 2 + partial Run 3 μ = 1.4 ± 0.4, 3.4σ (2.5σ);
  "39% improvement in sensitivity" over the earlier partial-Run-3 analysis.

## Definitions (locked)
- Signal strength μ = measured σ(pp→H→μμ) / SM prediction (paper's definition, IMPORTED).
- One-sided Gaussian tail p1(Z) = 1 − Φ(Z); two-sided p2(Z) = 2(1 − Φ(Z)) (standard). HEP discovery significance is one-sided by convention (ASSUMED convention).
- Symmetric error for combining: σ = (σ₊ + σ₋)/2 (ASSUMED; ignores skew).
- Inverse-variance (IV) combination of two independent Gaussian measurements (ASSUMED independent; the paper says Higgs-mass and most signal-modelling
  systematics are correlated between Run 2 and Run 3, so a small shift is possible).
- Yukawa coupling modifier κ_μ: with SM production and negligible change of the total width (B(H→μμ) ≈ 2×10⁻⁴), μ ≈ κ_μ² (ASSUMED).
- Branching-ratio translation: B_obs = μ × B_SM, assuming SM production cross-sections (paper's stated assumption, IMPORTED).

## Locked predictions (tolerances fixed now)
P1 (DERIVED) Background-only probability: the one-sided tail at 4.3σ is 8.5×10⁻⁶, half the quoted 1.8×10⁻⁵; the two-sided tail is 1.71×10⁻⁵.
    Prediction: the quoted 1.8×10⁻⁵ matches the TWO-sided tail within ±10% relative, and does NOT match the one-sided tail (ratio > 1.8).
    If instead the one-sided tail matches, P1 is KILLED as written.
P2 (DERIVED) Branching-ratio translation: 1.45 × 0.0217% = 0.0315%, within ±0.0015 (abs, percentage points) of the quoted 0.031%.
P3 (DERIVED+ASSUMED) IV combination Run 2 (1.21 ± 0.62) ⊕ Run 3 (1.57 ± 0.44): combined μ within ±0.05 of 1.45; combined σ within ±0.04 of 0.36.
P4 (DERIVED) Quadrature of stat and syst for the combination: sqrt(0.33² + 0.15²) within ±0.02 of +0.37; sqrt(0.33² + 0.12²) within ±0.02 of −0.35.
    Run 3 Table 3: sqrt(0.40² + 0.22²) within ±0.02 of +0.45; sqrt(0.39² + 0.17²) within ±0.02 of −0.43.
P5 (DERIVED) SM compatibility: two-sided p for (1.45 − 1)/0.36 within ±0.03 (abs) of 20%; for Run 3 (1.57 − 1)/0.44 within ±0.03 of 18%.
P6 (DERIVED+ASSUMED) Significance bookkeeping: observed significance ≈ μ̂/σ₋ (σ at the null is smaller than at the best fit when errors are asymmetric upward):
    combined 1.45/0.35 and Run 3 1.57/0.43 each within ±0.3 of 4.3 and 3.8. Expected significance ≈ 1/σ (SM μ = 1): combined 1/0.36 vs 3.0σ and
    Run 3 1/0.44 vs 2.5σ, each within ±0.4.
P7 (DERIVED+ASSUMED) Coupling modifier: κ_μ = sqrt(1.45) = 1.204, with error 0.36/(2·1.204) ≈ 0.15; |κ_μ − 1|/σ_κ < 2 (consistent with SM within 2σ).
    Exploratory, no paper number to compare: reported as DERIVED under the ASSUMED mapping, not a test of the paper.
P8 (DERIVED, exploratory) Luminosity scaling: sqrt(307/140) = 1.481; ratio of symmetrised total errors Run 2 / Run 3 = 0.62/0.44 = 1.41.
    Prediction: the error ratio is within 15% of the luminosity ratio (stat-dominated, similar analysis), i.e. in [1.26, 1.70].

Verdict scale: SURVIVED / KILLED / REDUCES-TO-KNOWN / NOT-TESTABLE-YET / UNSCORED. Expected overall label: REDUCES-TO-KNOWN
(Standard-Model Higgs Yukawa coupling to a second-generation lepton; no PRR-distinctive prediction is available from these summary numbers).
