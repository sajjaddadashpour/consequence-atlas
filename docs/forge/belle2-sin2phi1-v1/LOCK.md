# LOCK — 2026-12-05 01:00 overnight forge: Belle II sin 2φ1 (= sin 2β) in B0 → ψK0

Paper: arXiv:2612.04684v1, Belle II Collaboration, "Measurement of sin 2φ1 in B0 → ψK0 decays at Belle II" (493 fb⁻¹, 2020–2024).
PDF/text in papers/paper.pdf, papers/paper.txt. Friday-night pick: arXiv has no Friday/Saturday announcement (RSS 0 items),
so this comes from Thursday night's list (dated Fri 4 Dec), which no earlier scan had tested.

Honesty note: before this lock I read the abstract, Table II (per-mode sin2φ1: J/ψKS 0.755±0.028, J/ψKL 0.643±0.047, ψ(2S)KS 0.812±0.074,
combined 0.735±0.023, stat only; stat correlations +6/−1/−7%), Table III (systematics, combined 0.011) and the summary. I did
a rough hand estimate for P1 (IV mean ≈0.734) and P7/P8 (A²λ⁶η̄ ≈ 3.1e-5; δ_CP ≈ 1e-19). Those are therefore consistency
checks, not blind predictions. P2–P6 and P9 have NOT been computed before this lock.

## Definitions (locked)
- IMPORTED (paper): Belle II new: sin2φ1 = 0.735 ± 0.023 (stat) ± 0.011 (syst); C = 0.004 ± 0.016 ± 0.012.
- IMPORTED (abstracts, checked tonight via arXiv API): Belle 2012 (1201.4643) 0.667 ± 0.023 ± 0.012; BaBar 2009 (0902.1708)
  0.687 ± 0.028 ± 0.012; LHCb Run 2 (2309.09728) 0.717 ± 0.013 ± 0.008, LHCb Run 1&2 combination 0.724 ± 0.014 (paper body);
  Belle II 2024 (2402.17260, 362 fb⁻¹, J/ψKS only) 0.724 ± 0.035 ± 0.009.
- IMPORTED (PDG 2024 CKM review, rpp2024-rev-ckm-matrix.pdf, fetched tonight): world average sin2β = 0.709 ± 0.011 (Eq. 12.20);
  Wolfenstein fit λ = 0.22501 ± 0.00068, A = 0.826 (+0.016 −0.015), ρ̄ = 0.1591 ± 0.0094, η̄ = 0.3523 (+0.0073 −0.0071);
  J = 3.12 (+0.13 −0.12) × 10⁻⁵.
- ASSUMED: total error = stat ⊕ syst in quadrature; Nσ = |Δ| / sqrt(σ1² + σ2²) treating experiments as independent;
  inverse-variance (IV) weighting for naive averages (no correlated-systematics treatment, unlike HFLAV).
- DERIVED (standard): sin2β = 2η̄(1−ρ̄) / ((1−ρ̄)² + η̄²) (apex of unitarity triangle; β = arg(−VcdVcb*/VtdVtb*)).
- DERIVED: J from the exact standard parametrization with s12 = λ, s23 = Aλ², s13 e^{iδ} = Aλ³(ρ̄+iη̄)√(1−A²λ⁴)/[√(1−λ²)(1−A²λ⁴(ρ̄+iη̄))].
- IMPORTED (Jarlskog 1985; Shaposhnikov 1987, Farrar–Shaposhnikov / Gavela et al. 1994 context): dimensionless CP measure
  δ_CP = J (mt²−mc²)(mt²−mu²)(mc²−mu²)(mb²−ms²)(mb²−md²)(ms²−md²) / T¹², T = 100 GeV. Quark masses ASSUMED = PDG 2024
  central values (mt 172.57 pole; mb 4.183, mc 1.2730, ms 0.0935, md 0.00470, mu 0.00216 GeV, MS-bar). Order-of-magnitude only.
- IMPORTED: η_B = n_B/n_γ = 6.1 × 10⁻¹⁰ (Planck 2018 / BBN).

## Predictions (locked, with tolerances)
- P1: IV combination of the three Table II modes (stat only, correlations ignored) gives 0.735 ± 0.003 central and σ 0.023 ± 0.002;
  total error sqrt(0.023² + 0.011²) = 0.0255 ± 0.0005.
- P2: Belle II new vs PDG 2024 WA 0.709 ± 0.011: Nσ in [0.8, 1.1].
- P3: Belle II new vs Belle 2012 (same KEK programme, same modes family): Nσ in [1.6, 2.1] — a real, if mild, step between the two.
- P4: Belle ⊕ Belle II IV combination: σ ≤ 0.019, and σ / σ(LHCb Run1&2 = 0.014) in [1.20, 1.45] (tests the paper's
  "comparable to individual LHC measurements" — SURVIVES if in range; if ratio > 1.45 the claim is generous).
- P5: naive IV world average of {BaBar, Belle, Belle II new, LHCb Run1&2} (CMS 2026 PAS excluded — numbers not public to me):
  mean in [0.705, 0.720], σ in [0.0085, 0.0110]. Swapping Belle II new → Belle II 2024 gives mean within 0.008 of PDG 0.709.
- P6: CKM-fit sin2β from PDG ρ̄, η̄ = 0.713 ± 0.004 (central; error from ρ̄, η̄ propagated, uncorrelated); Belle II new within 1.0σ of it.
  Caveat: the PDG fit already includes sin2β measurements, so this is a consistency, not independent, test.
- P7: J (exact parametrization) = 3.12 × 10⁻⁵ within ±0.05 × 10⁻⁵ of PDG's quoted central value.
- P8 (atlas consequence): δ_CP at T = 100 GeV lies in [1e-20, 3e-19]; shortfall η_B / δ_CP ≥ 1e8. KILLED if δ_CP > 1e-12.
- P9 (luminosity scaling): Belle II J/ψKS stat 0.035 × sqrt(362/493) = 0.030; the new J/ψKS row (0.028, now incl. KS→π0π0 and
  better reconstruction) lies in [0.026, 0.031].
- P10 (SM check, C): |C| / σ_C(total) < 1 (no direct CP violation, SM expects |C| ≲ 0.01).

Verdict scale: SURVIVED / KILLED per prediction; overall REDUCES-TO-KNOWN expected (SM flavour physics; no PRR physics enters).
