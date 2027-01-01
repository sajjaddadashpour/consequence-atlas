# LOCK — Koide-texture neutrino mass sum rules (arXiv:2612.51154)

Locked 2027-01-01 ~01:30 America/Regina, BEFORE any code was run. Not blind: I read the paper's Tables 1–2 and Sec. 7 before writing this.

## Source
Alikhanov (2026), "Neutrino Mass Sum Rules from Koide-Constrained Lepton Textures", arXiv:2612.51154 [hep-ph], 31 Dec 2026. A single unrefereed preprint. It builds on the Strumia and Saad textures (refs [38],[39] in the paper).

## Definitions (locked)
- D1 IMPORTED (paper Eq. 2.1, from Saad's full-rank NO texture): (m1,m2,m3) = (2, 3√2−2, 3√2+2)·m0, m0>0.
- D2 Δ+ = √Δm²21 + √Δm²31 ; Δ− = √Δm²31 − √Δm²21 ; R = Δm²31/Δm²21 ; R_th = (1+√2)^4.
- D3 Paper formulas: m1 = Δ+/√12 (3.1), Δ−/√6 (3.2), √(2/3)(Δm²21 Δm²31)^{1/4} (3.5). Σ = 3m1+2m2 = [(3√2+1)/(2√3)]Δ+. mβ² = Σ|Uei|² mi². mββ = |Σ Uei² mi e^{iαi}|, with α1=0 and α2,α3 ∈ {0,π} benchmarks.
- D4 Data inputs:
  - T1 (paper Table 1, labelled there as JUNO 207.2 live days + Daya Bay): Δm²21=7.388(7.310–7.466)e-5, Δm²31=2.509(2.484–2.536)e-3, s12²=0.3036, s13²=0.02175. IMPORTED; I could not find a public JUNO 207.2-day release tonight, so it is flagged UNVERIFIED-SOURCE.
  - N1 NuFIT 6.0 NO, IC24 with SK-atm (arXiv:2410.05380 table, p.5): Δm²21 = 7.49 ± 0.19 e-5; Δm²31 = 2.513 +0.021/−0.019 e-3; s12²=0.308; s13²=0.02215.
  - N2 NuFIT 6.0 NO, IC19 without SK: Δm²21 = 7.49 ± 0.19 e-5; Δm²31 = 2.534 +0.025/−0.023 e-3; s12²=0.307; s13²=0.02195.
  - J1 JUNO first result (arXiv:2511.14593, 59.1 days): Δm²21 = 7.50 ± 0.12 e-5, s12²=0.3092±0.0087; combined with the N1 value of Δm²31.
  - Cosmology (IMPORTED, DESI DR2 arXiv:2503.14738 abstract): Σmν < 0.064 eV (95%, DESI+CMB, ΛCDM); < 0.16 eV (w0wa).
  - Lab (IMPORTED, from memory; I'll mark it that way in RESULTS): KATRIN mβ < 0.45 eV (90% CL, 2025). KamLAND-Zen mββ < 28–122 meV (90% CL, 2024).
- Errors: when I propagate errors I use symmetric Gaussian errors, averaging any asymmetric ± by half-width. Δm²21 and Δm²31 are treated as uncorrelated (ASSUMED).

## Predictions (locked, with tolerances)
- P1 DERIVED (exact algebra, sympy): given D1, (a) R = (1+√2)^4 exactly; (b) the three m1 formulas (3.1),(3.2),(3.5) each equal 2m0; (c) 2m1+m2−m3=0; (d) (m1²+m2²+m3²)/(m2+m3)² = 2/3; (e) ‖m‖ = Δ+; (f) Σ = [(3√2+1)/(2√3)]Δ+. PASS only if ALL simplify to exactly 0.
- P2 Reproduction of the paper's Table 2 from its Table 1: m1 from all three formulas within ±0.02 meV of 16.94, and the three forms agreeing within 0.02 meV of each other. m2 19.00, m3 52.88, Σ 88.82, mβ 19.06 each within ±0.03 meV. mββ 4.75 / 7.05 / 18.34 each within ±0.05 meV. Ratio 33.960 (±0.002) and R_th 33.971 (±0.001). PASS only if all are within tolerance.
- P3 Data consistency of the "silver-ratio" relation: for each of N1, N2 and J1, the pull |R_obs − R_th|/σ_R < 2. PASS only if all three are below 2. (My expectation: it passes. NuFIT gives R ≈ 33.5–33.8, with σ_R ≈ 0.9.)
- P4 Cosmology: with each input set, m1 is taken from (3.1) and Σ from D3. Locked prediction: Σ_pred lies in [85, 92] meV for all of T1, N1, N2 and J1, and Σ_pred > 64 meV (the DESI DR2+CMB ΛCDM 95% bound) by > 20%. If both hold, the texture is DISFAVOURED (>95% CL) under ΛCDM+DESI DR2+CMB and allowed under w0wa (<160 meV). In that case I also record that the paper's "current bounds ≲120 meV" is out of date. The verdict on this item is TENSION, not a kill, because the bound depends on the cosmological model.
- P5 Lab bounds: mβ_pred < 450 meV and mββ_max < 28 meV for every input set. PASS = consistent, which is expected and uninformative.
- P6 Forecast (NOT-TESTABLE-YET): IMPORTED JUNO 6-year projected precisions are Δm²21 0.3% and Δm²31 0.2% (JUNO 2022 sub-percent paper, from memory). With those precisions, σ_R/R ≈ 0.36%. I lock that, if today's NuFIT N1 central values persist, the pull from R_th would exceed 3σ. So JUNO alone decides the relation within its programme.

## Labels
The texture itself is CONJECTURE (model-building). Oscillation data and cosmology bounds are IMPORTED. The algebra is DERIVED. There is no PRR-specific prediction here. Any PRR reading ("a discrete ratio fixing the absolute scale") would be ANALOGY-ONLY.
