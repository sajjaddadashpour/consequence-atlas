import AtlasRules.Derivations.Common

/-!
# d3: atomic size and the Rydberg energy under the dials α and β

Claim (README d3): at fixed proton mass, atomic size ∝ 1/(αβ), the Rydberg ∝ α²β, and v/c = α in
the ground state.

**Assumed (imported physics):** the Bohr formulas a₀ = ħ/(mₑ c α), Ry = mₑ c² α²/2, v = α c,
with mₑ = β mₚ. **Checked:** the scalings follow for every value of the constants (pure algebra),
and three rows of `derived.json` match the formulas with α₀ = 1/137.035999.
-/

namespace Atlas.Derivations.D3

def a0 (hbar c mp α β : Rat) : Rat := hbar / (β * mp * c * α)
def Ry (c mp α β : Rat) : Rat := β * mp * c^2 * α^2 / 2

theorem size_scaling (hbar c mp α β α₀ β₀ : Rat) (hh : hbar ≠ 0) (hc : c ≠ 0) (hm : mp ≠ 0)
    (ha : α ≠ 0) (hb : β ≠ 0) (ha₀ : α₀ ≠ 0) (hb₀ : β₀ ≠ 0) :
    a0 hbar c mp α β / a0 hbar c mp α₀ β₀ = (α₀ * β₀) / (α * β) := by
  simp only [a0]; grind

theorem rydberg_scaling (c mp α β α₀ β₀ : Rat) (hc : c ≠ 0) (hm : mp ≠ 0)
    (ha₀ : α₀ ≠ 0) (hb₀ : β₀ ≠ 0) :
    Ry c mp α β / Ry c mp α₀ β₀ = (α^2 * β) / (α₀^2 * β₀) := by
  simp only [Ry]; grind

/-- The ground-state speed v = ħ/(mₑ a₀) is α c. -/
theorem speed (hbar c mp α β : Rat) (hh : hbar ≠ 0) (hc : c ≠ 0) (hm : mp ≠ 0) (hb : β ≠ 0)
    (ha : α ≠ 0) : hbar / (β * mp * a0 hbar c mp α β) = α * c := by
  simp only [a0]; grind

/-- Rows of `derived.json` (D3), recomputed exactly: a0_rel = α₀/α and Ry_rel = (α/α₀)². -/
def α₀ : Rat := 1 / 137.035999

/-- `a` is within `ε` of `b`. -/
def near (a b ε : Rat) : Prop := a - b < ε ∧ b - a < ε
instance (a b ε : Rat) : Decidable (near a b ε) := inferInstanceAs (Decidable (_ ∧ _))

theorem row_0_02 : near (α₀ / 0.02) 0.3648676286878457 1e-12 ∧ near ((0.02 / α₀)^2) 7.511546008771202 1e-9 := by
  decide +kernel
theorem row_0_1 : near (α₀ / 0.1) 0.07297352573756914 1e-12 ∧ near ((0.1 / α₀)^2) 187.78865021928007 1e-9 := by
  decide +kernel
theorem row_0_5 : near (α₀ / 0.5) 0.014594705147513829 1e-12 ∧ near ((0.5 / α₀)^2) 4694.716255482001 1e-8 := by
  decide +kernel

end Atlas.Derivations.D3
