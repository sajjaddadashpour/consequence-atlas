# LOCK — CMS time-dependent CP violation in B0(s) → J/ψ K0S (arXiv:2612.15107): consistency and world-average checks, overnight scan 2026-12-10

Locked 2026-12-10 ~01:30 CST, BEFORE any test code was written or run.
Honesty note on blinding: the paper's abstract, introduction (previous measurements) and Sections 9–10 (results, summary) were read
before this lock, to quote its numbers. Rough mental estimates were made for P1 (total error ≈ 0.016) and P6 (ratio ≈ 2.15).
No script was run before the lock commit. These are consistency/translation checks of published summary numbers, not a refit.

## Source
CMS Collaboration, "Measurement of time-dependent CP violation parameters in B0(s) → J/ψ K0S decays in proton-proton collisions at
√s = 13.6 TeV", arXiv:2612.15107v1 (submitted 2026-12-09 15:02 UTC = 09:02 CST; comment: submitted to Reports on Progress in Physics;
CMS-BPH-26-005). paper.pdf / paper.txt in this folder.

## Published numbers used (IMPORTED, quoted from paper v1)
- Data: 299 fb⁻¹ at 13.6 TeV (2022–2026); ≈1.5 million B0 and 17 000 B0s signal candidates; B0 tagging power 1.6%, B0s 8%.
- S_B0 = 0.711 ± 0.013 (stat) ± 0.009 (syst); C_B0 = 0.011 ± 0.011 (stat) ± 0.006 (syst);
  S_B0s = −0.06 ± 0.19 (stat) ± 0.01 (syst); C_B0s = −0.16 ± 0.21 (stat) ± 0.01 (syst).
- Table 4 systematics for S_B0: fit bias 0.001; ΔΓ 0.005; Δm <10⁻³; A_prod 0.005; signal extraction 0.001; time resolution <10⁻³;
  flavour tagging 0.006; kaon regeneration <10⁻³; total syst 0.009.
- Table 5: correlation of total uncertainties S_B0–C_B0 = 0.25.
- Previous / SM numbers quoted by CMS: LHCb 2011–2018 S_B0 = 0.726 ± 0.014, C_B0 = 0.010 ± 0.012 [12];
  SM-based global CKM fits sin 2β = 0.768 ± 0.029 [3, UTfit 2025] and 0.757 +0.012 −0.027 [46, CKMfitter summer 2025];
  HFLAV average of B0 → J/ψ K0S measurements sin 2β = 0.712 ± 0.011 [65, HFLAV as of 2023, PRD 113 (2026) 012008];
  LHCb B0s → J/ψ K0S (2011–2012) S = −0.08 ± 0.41, C = −0.28 ± 0.42 [21]; tree-level SM S_B0s ≈ −0.04.
- Paper's claims to check: "The precision of this measurement exceeds that of both fits and is comparable to that of the LHCb
  measurement"; B0s "uncertainty in S_B0s being a factor of two smaller than in the only previous measurement"; measured value "lies
  below the SM-based expectation", "consistent with predictions based on the standard model".

## Earlier inputs (IMPORTED from forge 2026-12-05-0100-belle2-sin2phi1 LOCK, which checked them via arXiv API / PDG 2024)
- BaBar 2009 (0902.1708) 0.687 ± 0.028 ± 0.012; Belle 2012 (1201.4643) 0.667 ± 0.023 ± 0.012;
  Belle II 2026 (2612.04684 v1, preliminary) 0.735 ± 0.023 ± 0.011; LHCb Run 1&2 combination 0.724 ± 0.014;
  PDG 2024 world average sin 2β = 0.709 ± 0.011; PDG-based CKM-fit sin 2β = 0.7128 (from ρ̄ = 0.1591, η̄ = 0.3523).
- Dec-5 naive IV world average (BaBar, Belle 2012, Belle II 2026, LHCb Run1&2) = 0.7123 ± 0.0104 (forge output P5).

## Definitions (locked)
- Total error σ = sqrt(σ_stat² + σ_syst²), quadrature (ASSUMED independent stat/syst).
- Tension Nσ = |x1 − x2| / sqrt(σ1² + σ2²), treating measurements as independent (ASSUMED; HFLAV average shares inputs with some of
  them, so CMS-vs-HFLAV slightly understates the tension if CMS overlaps HFLAV inputs — CMS 2026 is after HFLAV 2023, so no overlap).
- For CKMfitter asymmetric 0.757 +0.012 −0.027: use the error on the side facing CMS (lower, 0.027) (ASSUMED convention).
- Inverse-variance (IV) average with symmetric total errors (ASSUMED; ignores correlations between experiments).
- Naive gaussian tail for the probability-to-exceed.

## Locked predictions (tolerances fixed now)
P1 (DERIVED) S_B0 total error sqrt(0.013² + 0.009²) = 0.0158 ± 0.0003; C_B0 total sqrt(0.011² + 0.006²) = 0.0125 ± 0.0003.
P2 (DERIVED) Table 4 quadrature of S_B0 systematics (taking "<10⁻³" entries as 0) lies within ±0.001 of the quoted total 0.009.
    If <10⁻³ entries are each 0.001, the change is < 0.0003.
P3 (DERIVED) Precision claims: σ(CMS S_B0) < σ(UTfit 0.029) and < σ(CKMfitter symmetrised 0.0195); ratio σ(CMS)/σ(LHCb 0.014) in [1.0, 1.25]
    ("comparable").
P4 (DERIVED) CMS vs HFLAV 0.712 ± 0.011: Nσ < 0.3. CMS vs PDG 2024 WA 0.709 ± 0.011: Nσ < 0.4.
P5 (DERIVED) CMS vs LHCb 0.726 ± 0.014: Nσ < 1.0. CMS vs Belle II 2026 (0.735 ± 0.0255): Nσ < 1.0.
P6 (DERIVED) CMS vs SM-based fits: vs UTfit 0.768 ± 0.029, Nσ in [1.4, 2.1]; vs CKMfitter (lower error 0.027), Nσ in [1.2, 1.9];
    CMS below both central values. Consistent with SM (< 3σ) but "lies below".
P7 (DERIVED) B0s precision ratio: σ(previous LHCb S_B0s) 0.41 / σ(CMS S_B0s total sqrt(0.19²+0.01²)) in [1.8, 2.4] → "factor of two" holds.
P8 (DERIVED) C_B0 consistency with zero: |0.011| / σ_C(total) < 1.5. S_B0s vs tree SM −0.04: Nσ < 0.5.
P9 (DERIVED) Naive IV world average adding CMS to {BaBar 2009, Belle 2012, Belle II 2026, LHCb Run1&2}: mean in [0.708, 0.718],
    σ in [0.0080, 0.0100]; smaller σ than the Dec-5 average 0.0104.
P10 (DERIVED, atlas consequence) The updated naive average vs SM-based fits: Nσ vs UTfit < 2.5 and vs CKMfitter (symmetrised) < 2.5,
    i.e. the "measured sin 2β below CKM-fit" pattern stays a mild (<2.5σ) tension, not a discrepancy.

Verdict scale: SURVIVED / KILLED / REDUCES-TO-KNOWN / NOT-TESTABLE-YET / UNSCORED. Expected overall label: REDUCES-TO-KNOWN
(Standard-Model quark-sector CP violation; no PRR-specific prediction available from these summary numbers).
