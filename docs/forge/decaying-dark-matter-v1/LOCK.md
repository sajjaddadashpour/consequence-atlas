# LOCK — decaying-dark-matter (2026-12-31, overnight scan)

Paper: Javier Juárez-Jiménez and Ana Avilez-López (2026), "Constraints and forecasts on the lifetime and fraction of decaying dark matter from Planck, DESI, Pantheon+ and future redshift-space distortions", arXiv:2612.47635v1 [astro-ph.CO], 30 Dec 2026. Single unrefereed preprint.

Honesty note: this LOCK is written AFTER reading the main text (numbers quoted below), BEFORE writing any code. Most checks are re-derivations of quoted numbers, not blind predictions. P5 and P7 test consequences of the stated model that the paper does not quote.

## Quoted claims (IMPORTED)
- Abstract: "We obtain Γ_eff < 3.05 km s⁻¹ Mpc⁻¹ (95% C.L.), equivalently τ_eff > 321 Gyr, tightening the previous best limit on this combination by 19%." And "the decay rate Γ_dcdm and the unstable fraction f_dcdm are not individually constrained by these data".
- Sec. III.1: "the decay rate is sampled in Γ_dcdm ∈ [0, 30] km s⁻¹ Mpc⁻¹".
- Table 3 (baseline | no CMB): f_dcdm < 0.82 | < 0.86; unstable density < 0.097 | < 0.109; Γ_eff < 3.05 | < 26.7; τ_eff > 321 | > 36.7 Gyr; Γ_dcdm < 24.9† | < 90.4†; τ_dcdm > 39† | > 11†.
- Table 6: previous tightest Nygaard et al. < 3.72×10⁻³ Gyr⁻¹ (> 269 Gyr); this work < 3.12×10⁻³ Gyr⁻¹ (> 321 Gyr).
- Sec. VI: RSD-only forecast "projects to τ_eff > 140 Gyr at 95% C.L." with σ(Γ_eff) = 4.24 km s⁻¹ Mpc⁻¹.

## Locked definitions
- IMPORTED constants: 1 pc = 3.0856775814913673×10¹⁶ m (IAU 2015); 1 Julian Gyr = 3.15576×10¹⁶ s. Paper's rounded factor: 1 km s⁻¹ Mpc⁻¹ = 1.022×10⁻³ Gyr⁻¹.
- IMPORTED: Eqs. (1)–(2), dρ_d/dt + 3Hρ_d = −Γρ_d, dρ_dr/dt + 4Hρ_dr = +Γρ_d. Γ_eff ≡ f Γ.
- IMPORTED Table 2 baseline: ω_b = 0.022482, ω_cdm + ω_dcdm^ini = 0.1183, H0 = 68.49 km s⁻¹ Mpc⁻¹, Ω_m = 0.2977.
- IMPORTED Eqs. (18), (20), (21) for Kaiser multipoles; standard multipole definition ξ_l = (2l+1)/2 ∫ dμ P_l(μ) ξ^s.
- ASSUMED toy cosmology for P5–P6: flat, t from 0 to t0, H fixed to a prespecified function a(t) = sinh(3 H0 sqrt(Ω_Λ) t / 2)^(2/3), H0 = 68.49, Ω_m = 0.2977, Ω_Λ = 1 − Ω_m. Neglect radiation and neutrinos. This is a background test fluid, not a full Boltzmann calculation.
- ASSUMED toy prior/posterior for P7: independent uniform f ∈ [0,1] and Γ ∈ [0,30]; likelihood 1 for fΓ ≤ L and 0 otherwise, with L = 3.05 (baseline) and L = 26.7 (no CMB). The true likelihood and the paper's f prior are not given.

## Locked predictions (tolerances fixed now)
P1 Unit conversions. Paper's conversion factor equals the IAU value within 0.2%. All four Table 3 rate/lifetime pairs (baseline and no-CMB, Γ_eff and Γ_dcdm), Table 6 present-work rate, and all six Table 6 lifetimes agree with the reciprocal of the paired rate within 2%.
P2 Improvement. Increase of the effective-lifetime lower bound over Nygaard et al., computed from 3.72×10⁻³ and 3.05×1.022×10⁻³, equals 19% within ±1.5 percentage points. Report the corresponding fractional reduction of the decay-rate bound separately, as a diagnostic only.
P3 Forecast table. Table 5 σ(Γ_dcdm) = σ(Γ_eff)/f for f = 0.25, 0.50, 1 equals the printed 16.7, 8.5, 4.24 within 1% each. Figure 4 says σ(Γ_eff) is independent of f "to 0.2%": the full range of the three tabulated values divided by their mean is ≤ 0.5% (looser than the figure's wording, to allow rounding). Forecast 95% lifetime: using a half-normal one-sided quantile, τ = 1/(1.6448536 σ), equals the printed 140/141/140 Gyr within 3%. FAIL of any sub-check fails P3.
P4 Prior consistency. Every Γ_dcdm upper limit in Table 3 lies within the stated prior [0,30]. KILL condition for the paper's internal consistency: any entry outside it.
P5 Density budget. With f = 1 and Γ = 3.05 (worst case), or f → 0, the present matter fraction [ω_b + 0.1183 (1 − f + f exp(−Γ t0))] / h² equals Ω_m = 0.2977 within 3%, for both limits and for f = 0.25 at the same Γ_eff.
P6 Background degeneracy.
   - P6a: at Γ_eff = 3.05, present comoving CDM lost, for f = 0.1, 0.25, 0.5, 1, differs from the common linear value Γ_eff t0 by less than 3% relative; dark-radiation density today differs between f = 0.1 and f = 1 by less than 5%.
   - P6b: at a faster Γ_eff = 20 (the regime where the paper says f starts to become measurable), the separation of dark-radiation density between f = 0.1 and f = 1 is larger than at 3.05 by at least a factor 3.
   - P6c: total dark energy balance: final value of [ρ_d + ρ_dr] equals initial value plus the integrated expansion work −∫(3Hρ_d + 4Hρ_dr)dt, within 1e−6 relative to initial density.
P7 Marginal limits from a degenerate model (falsifiable interpretation). In the ASSUMED toy posterior, the marginal 95% upper limits on f for L = 3.05 and 26.7 reproduce 0.82 and 0.86 within ±0.05 absolute each, and marginal Γ limits for the baseline reproduce 24.9 within 10%. If this passes, the tabulated marginal limits are compatible with a model in which only the product is constrained; if it fails, the toy is rejected, not necessarily the paper.

Verdict scale: SURVIVED / KILLED / REDUCES-TO-KNOWN / NOT-TESTABLE-YET / UNSCORED.
Scope: MCMC chains, CLASS Boltzmann runs and Fisher derivatives are NOT re-derived; the paper does not publish the derivatives needed to reproduce σ = 4.24.
