# LOCK — 2026-12-02 01:40 CST — Gaia DR3 quasar proper-motion bound on the nHz GW background

Paper: C. R. Contaldi & G. Mentasti, "A bound on the nanohertz gravitational-wave background from Gaia DR3
quasar proper motions, and a forecast for DR4", arXiv:2612.00258v1 [gr-qc] (listed Wed 2 Dec 2026).
Local copy: papers/2612.00258.pdf (text: papers/p258r.txt). Pipeline: github.com/contaldi/GAIA-Analysis (not used).

Locked before any code. Pre-lock disclosure: while reading I did rough head-arithmetic on Eq. 9/B3/B7
(face value, h_c conversions, the (Cobs−N)/q05 formula, chi-square q05) — so P3/P4 tolerances are not "blind";
they are fixed here anyway and will be scored as written. P1 (simulation) and P5 (I(n) table) were not pre-computed.

## Definitions (IMPORTED from the paper unless marked)
- Deflection (Eq. 1, IMPORTED, standard Book & Flanagan 2011 form):
  δn_i = (n_i+p_i)/(2(1+p·n)) h_jk n^j n^k − ½ h_ij n^j ; proper motion μ = ∂t δn.
- E/B split with orthonormal VSH Y^E = ∇Y/√(ℓ(ℓ+1)), Y^B = n×∇Y/√(ℓ(ℓ+1)); C_ℓ = Σ_m |a_ℓm|²/(2ℓ+1).
- Polarisation tensors e^A_ij e^A'ij = 2δ; ⟨h_ij h^ij⟩ = 2∫dlnf h_c².
- Ω_GW(f) = 2π² f² h_c² / (3 H0²) (Eq. B3); H0 = 70 km/s/Mpc (h70=1).
- Fit response R(fT) = 3 j1(πfT)/(πfT) (Eq. B6). Ω_eff = 3(C2E+C2B)/(2π H0²) (Eq. B7).
- Paper inputs: C2E = 24.2, C2B = 7.0 µas² yr⁻² (Eq. 26); N2E = 1.07, N2B = 1.06; q05 = 0.375, ν_eff = 8.7;
  T = 34 months (DR3), 66 months (DR4); Ω_lim = 0.178; fmin = 1 pHz.

## Predictions (falsifiable, with tolerance)
P1 (DERIVED by my own simulation, independent of the paper's code). For a single plane wave (+ and ×, unit
   amplitude, h_ij h^ij = 2) projected onto VSH by quadrature on ≥20 000 near-uniform points:
   (a) sky-mean |δn|² = (1/12) h_ij h^ij = 1/6 (polarisation-averaged) within 1%;
   (b) C_ℓ^E = C_ℓ^B for ℓ = 2..6 within 2% each (isotropic average);
   (c) C_1 (E and B) < 1e-3 × C_2;
   (d) C_ℓ/C_2 = 144/[(ℓ−1)ℓ²(ℓ+1)²(ℓ+2)] for ℓ = 3..6 within 3%;
   (e) fraction of Σ(2ℓ+1)(C^E+C^B) in ℓ=2 equals 5/6 within 0.5% (series summed analytically to ℓ=2000 and
       from simulation to ℓ=8).
   KILL if any sub-item fails.
P2 (DERIVED, numeric). R(fT) from an explicit least-squares slope fit of a0 sin(2πft+φ) on |t|≤T/2
   (dense uniform sampling, random φ) equals 3 j1(u)/u, u=πfT, within 1e-3 abs at fT = 0.25, 0.5, 1;
   and R(0.5) = 0.77 ± 0.01, R(1) = 0.30 ± 0.01, |1−R| ≤ 0.06 for fT ≤ 1/4 (paper's statements).
P3 (arithmetic chain, IMPORTED inputs).
   (a) H0 = 14.76 ± 0.02 µas/yr and 2.268e-18 s⁻¹ ± 0.1%;
   (b) face value Ω = 3(31.2)/(2π H0²) = 0.068 ± 0.001; h_c(fc) = 2.0e-11 ± 0.05e-11; rms quadrupole 3.5 ± 0.05 µas/yr;
   (c) fc = 1/T: 11.35 ± 0.02 nHz (DR3) and 5.85 ± 0.02 nHz (DR4) for SOME stated month convention — I predict
       30-day months reproduce both, Julian months (30.4375 d) do not (would give ~11.18 nHz);
   (d) h_c bound 3.3e-11 ± 0.1e-11 from Ω < 0.18 (or 0.178);
   (e) narrow-band: h_c(1 nHz) = 3.8e-10 ± 0.1e-10, h_c(1 pHz) = 3.7e-7 ± 0.1e-7, at fc Ω < 1.9 ± 0.1 (R(1)⁻² ≈ 11);
   (f) Eq. 32: h_c(0.4 nHz) = 9.3e-10 ± 0.1e-10, h0 = 1.5e-9 ± 0.05e-9; floor h0(0.4 nHz) = 1.7e-10 ± 0.1e-10;
   (g) floor ratios: 0.068/0.0024 = 28 ± 1; 0.178/0.0024 = 74 ± 1; strain floor 3.8e-12 ± 0.1e-12;
   (h) literature rms quadrupole speeds for Ω = 0.087, 0.024, 0.023: 3.97, 2.09, 2.04 µas/yr (± 0.02);
       (5 C2B)^½ = 5.9, (5 C2E)^½ = 11.0 µas/yr (± 0.05).
P4 (stat check, IMPORTED+ASSUMED). (a) The "negligible-noise" 95% formula (Cobs − N)/q05 with N = N2E+N2B
   reproduces Ω_lim = 0.178 within 3% (else: the full-simulation limit differs from the stated limit form — KILL of the
   stated shortcut as a reproduction, not of the bound). (b) ASSUMED scaled-χ² model: q05 = χ²_{0.05}(ν_eff)/ν_eff with
   ν_eff = 8.7 equals 0.375 ± 0.015. (c) "63% cosmic variance of C2": I predict √(2/ν) with ν = 8.7 gives 0.48, so the 63%
   corresponds to √(2/5) (E-only full-sky), not to the paper's own ν_eff — scored as SURVIVED if √(2/8.7) is within 0.03 of
   0.63, KILLED otherwise (a labelling inconsistency, not a physics error).
   (d) "quadrupole alone gives the same floor to 1.0%": inverse-variance Fisher sum with response shape and N_ℓ = 0.92
   (ℓ≥3), N_2 = 1.065, gives σ(ℓ=2 only)/σ(2..20) − 1 = 1.0% ± 0.3%.
P5 (DERIVED, numeric). Table II: I(n) = ∫_{1 pHz}^{∞} dlnf (f/fc)^n R²(fT), fc = 1/T, for n = 0, 2/3, 1, 1.8, 2.4, 3
   matches 8.67, 1.032, 0.600, 0.263, 0.182, 0.152 within 2% each; share from f > 1/T matches 0.1, 1.4, 2.7, 8.0, 15.8,
   30.0 % within 0.5 percentage points (or 10% relative, whichever larger); Ωc = 0.178/I(n) matches column within 3%.
P6 (physics context, IMPORTED NANOGrav 15-yr A = 2.4e-15 at 1/yr, γ = 13/3). The PTA-implied Ω_GW at fc = 11.35 nHz
   is < 1e-8, i.e. the Gaia DR3 bound (0.18) sits ≥ 1e7 above the PTA signal and even the DR4 1σ forecast (2.4e-4) sits
   ≥ 1e4 above. Scored SURVIVED if both ratios hold.

## Verdict rule
SURVIVED if P1, P2, P5 and ≥ 80% of P3 sub-items hold (the paper's machinery reproduces); the result is then
REDUCES-TO-KNOWN (established astrometric-GW theory, Book & Flanagan 2011 / Jaraba+23 / Darling 2025, applied to Quaia),
unless P1 fails (then KILLED). Each P scored separately; no retuning after seeing outputs.
