/-!
# Helpers for the derivation checks

Core Lean only: quantities are rationals. A physical input that is irrational (ln 2, π, a square
root) enters as a variable together with rational bounds; the bounds are hypotheses, written out in
each theorem, so a reader sees exactly what was assumed.
-/

namespace Atlas.Derivations

theorem pos_of_sq_lt {x y : Rat} (hy : 0 ≤ y) (h : x * x < y * y) : x < y := by
  by_cases hxy : x < y
  · exact hxy
  · have hyx : y ≤ x := by grind
    have hx : 0 ≤ x := by grind
    have h1 : y * y ≤ x * y := Rat.mul_le_mul_of_nonneg_right hyx hy
    have h2 : x * y ≤ x * x := Rat.mul_le_mul_of_nonneg_left hyx hx
    grind

/-- Bounds on a positive root from bounds on its square. -/
theorem root_between {x a b : Rat} (hx : 0 ≤ x) (hb : 0 ≤ b) (hlo : a * a < x * x)
    (hhi : x * x < b * b) : a < x ∧ x < b :=
  ⟨pos_of_sq_lt hx hlo, pos_of_sq_lt hb hhi⟩

theorem sq_pos' {x : Rat} (h : x ≠ 0) : 0 < x ^ 2 := by
  rcases Rat.nonneg_total x with hx | hx
  · have hx' : 0 < x := by grind
    exact Rat.pow_pos hx'
  · have hx' : 0 < -x := by grind
    have : 0 < (-x) ^ 2 := Rat.pow_pos hx'
    grind

theorem div_pos' {a b : Rat} (ha : 0 < a) (hb : 0 < b) : 0 < a / b := by
  rw [Rat.div_def]; exact Rat.mul_pos ha (Rat.inv_pos.mpr hb)

end Atlas.Derivations
