import AtlasRules.Derivations.Common

/-!
# d10: the cosmological-constant galaxy bound in dial units

Claim (README d10): ρ_V ≤ (500/729)·1.686³·(1+z)³ ρ_m0 = 411 ρ_m0 at z = 4; with Ω_m = 0.315
(Planck 2018), ρ_Λ,ours = 2.17 ρ_m0, so the bound is ≈ 189 × ours (formerly 125/2.17 ≈ 57.5).

**Imported:** the bound's form (MSW 1998 eq. 4, from Weinberg 1987), δ = 1.686, z = 4, Ω_m.
**Checked:** all the arithmetic, to the digits stated. The old 57.5 holds only with the unrounded
ratio 0.685/0.315 = 2.1746 (125/2.17 itself is 57.6).
-/

namespace Atlas.Derivations.D10

def bound : Rat := 500 / 729 * 1.686^3 * (1 + 4)^3
def ratioOurs : Rat := 0.685 / 0.315

theorem bound_411 : 410.5 < bound ∧ bound < 411.5 := by decide +kernel
theorem ours_2_17 : 2.165 < ratioOurs ∧ ratioOurs < 2.175 := by decide +kernel
theorem dial_189 : 188.5 < bound / ratioOurs ∧ bound / ratioOurs < 189.5 := by decide +kernel
theorem old_57_5 : 57.45 < 125 / ratioOurs ∧ 125 / ratioOurs < 57.55 ∧ 57.55 < (125 : Rat) / 2.17 := by
  decide +kernel

end Atlas.Derivations.D10
