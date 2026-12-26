import AtlasRules.Statements.D10
import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# d10: the cosmological-constant galaxy bound in dial units

Claim (README d10): ρ_V ≤ (500/729)·1.686³·(1+z)³ ρ_m0 = 411 ρ_m0 at z = 4; with Ω_m = 0.315
(Planck 2018), ρ_Λ,ours = 2.17 ρ_m0, so the bound is ≈ 189 × ours (formerly 125/2.17 ≈ 57.5).

**Imported:** the bound's form (MSW 1998 eq. 4, from Weinberg 1987), z = 4 (MSW 1998 p. 3), δ = 1.686
(Tegmark et al. 2006), Ω_m.
**Checked:** all the arithmetic, to the digits stated. The old 57.5 holds only with the unrounded
ratio 0.685/0.315 = 2.1746 (125/2.17 itself is 57.6).
-/

namespace Atlas.Derivations.D10

theorem bound_411 : 410.5 < bound ∧ bound < 411.5 := by decide +kernel
theorem ours_2_17 : 2.165 < ratioOurs ∧ ratioOurs < 2.175 := by decide +kernel
theorem dial_189 : 188.5 < bound / ratioOurs ∧ bound / ratioOurs < 189.5 := by decide +kernel
theorem old_57_5 : 57.45 < 125 / ratioOurs ∧ 125 / ratioOurs < 57.55 ∧ 57.55 < (125 : Rat) / 2.17 := by
  decide +kernel


/-! ## The same results with their imported inputs named

The bound's form is MSW 1998 eq. (4), and the redshift z = 4 (125 times today's matter density) is
on their p. 3. MSW do not state the collapse overdensity δ = 1.686; Tegmark et al. 2006 do (1.68647,
the early-time top-hat value); Ω_m and Ω_Λ are Planck 2018's. Each enters as a `Cites` hypothesis, so the theorem's
statement lists the sources it rests on. -/

theorem bound_cited (B : Rat → Rat → Rat) (δ z : Rat)
    (hB : Atlas.Cites "msw1998" ((∀ d w, B d w = 500 / 729 * d^3 * (1 + w)^3) ∧ z = 4))
    (hδ : Atlas.Cites "tarw2006" (δ = 1.686)) :
    410.5 < B δ z ∧ B δ z < 411.5 := by
  obtain ⟨hB, hz⟩ := hB.holds
  rw [hB, hδ.holds, hz]; exact bound_411

theorem ours_cited (Ωm ΩΛ : Rat) (h : Atlas.Cites "planck2018" (Ωm = 0.315 ∧ ΩΛ = 0.685)) :
    2.165 < ΩΛ / Ωm ∧ ΩΛ / Ωm < 2.175 := by
  obtain ⟨hm, hl⟩ := h.holds
  rw [hm, hl]; exact ours_2_17

theorem dial_cited (B : Rat → Rat → Rat) (δ z Ωm ΩΛ : Rat)
    (hB : Atlas.Cites "msw1998" ((∀ d w, B d w = 500 / 729 * d^3 * (1 + w)^3) ∧ z = 4))
    (hδ : Atlas.Cites "tarw2006" (δ = 1.686))
    (hΩ : Atlas.Cites "planck2018" (Ωm = 0.315 ∧ ΩΛ = 0.685)) :
    188.5 < B δ z / (ΩΛ / Ωm) ∧ B δ z / (ΩΛ / Ωm) < 189.5 := by
  obtain ⟨hB, hz⟩ := hB.holds
  obtain ⟨hm, hl⟩ := hΩ.holds
  rw [hB, hδ.holds, hz, hm, hl]; exact dial_189

end Atlas.Derivations.D10
