import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Topology.Order.IntermediateValue

/-!
# How large an epidemic gets: a floor from an inequality between means

Source: arXiv:2612.24220v1. `R` is the basic reproduction number and `s` the share of people never infected,
so `1 - s` is the outbreak size. The model enters only through its final-size equation.
-/

namespace PaperTests.Outside.Outbreak

/-- The final-size equation of a well-mixed epidemic that starts from almost nobody infected, with an outbreak
that reaches some people but not all. -/
def FinalSize (R s : ℝ) : Prop := 0 < s ∧ s < 1 ∧ 1 - s = -Real.log s / R

/-- The geometric mean of 1 and `s` is below their logarithmic mean. -/
theorem geometric_lt_logarithmic {s : ℝ} (h0 : 0 < s) (h1 : s < 1) :
    Real.sqrt s < (1 - s) / -Real.log s := by
  have hlog : Real.log s < 0 := Real.log_neg h0 h1
  obtain ⟨y, hy⟩ : ∃ y, y = -Real.log s / 2 := ⟨_, rfl⟩
  have hy0 : 0 < y := by rw [hy]; linarith
  have hs : s = Real.exp (-y) * Real.exp (-y) := by
    rw [← Real.exp_add, show -y + -y = Real.log s by rw [hy]; ring, Real.exp_log h0]
  have hsqrt : Real.sqrt s = Real.exp (-y) := by
    rw [hs]; exact Real.sqrt_mul_self (Real.exp_pos _).le
  have hsinh : y < Real.sinh y := Real.self_lt_sinh_iff.mpr hy0
  have hprod : Real.exp (-y) * Real.exp y = 1 := by rw [← Real.exp_add]; simp
  have hdiff : 1 - s = Real.exp (-y) * (2 * Real.sinh y) := by
    rw [Real.sinh_eq, hs]; linear_combination -hprod
  rw [hsqrt, lt_div_iff₀ (by linarith), hdiff, show -Real.log s = 2 * y by rw [hy]; ring]
  exact mul_lt_mul_of_pos_left (by linarith) (Real.exp_pos _)

/-- Whenever the reproduction number is above 1, the final-size equation has a solution of this kind. -/
theorem outbreak_exists {R : ℝ} (hR : 1 < R) : ∃ s, FinalSize R s := by
  have hR0 : 0 < R := by linarith
  let f : ℝ → ℝ := fun s => R * (1 - s) + Real.log s
  have hle : Real.exp (-R) ≤ 1 / R := by
    rw [Real.exp_neg, ← one_div]
    exact one_div_le_one_div_of_le hR0 (by linarith [Real.add_one_le_exp R])
  have hcont : ContinuousOn f (Set.Icc (Real.exp (-R)) (1 / R)) := by
    refine ContinuousOn.add (by fun_prop) (Real.continuousOn_log.mono fun x hx => ?_)
    exact ne_of_gt (lt_of_lt_of_le (Real.exp_pos _) hx.1)
  have hlo : f (Real.exp (-R)) ≤ 0 := by
    simp only [f, Real.log_exp]
    nlinarith [Real.exp_pos (-R)]
  have hhi : 0 ≤ f (1 / R) := by
    have h := Real.log_le_sub_one_of_pos hR0
    have h2 : R * (1 / R) = 1 := by field_simp
    simp only [f, one_div, Real.log_inv]
    rw [one_div] at h2
    linarith
  obtain ⟨s, hs, hfs⟩ := intermediate_value_Icc hle hcont ⟨hlo, hhi⟩
  have hs0 : 0 < s := lt_of_lt_of_le (Real.exp_pos _) hs.1
  refine ⟨s, hs0, lt_of_le_of_lt hs.2 (by rw [div_lt_one hR0]; exact hR), ?_⟩
  rw [eq_div_iff hR0.ne']
  simp only [f] at hfs
  linarith

/-- The outbreak always reaches more than `1 - 1/R²` of the people. -/
theorem outbreak_floor {R s : ℝ} (hR : 1 < R) (h : FinalSize R s) : 1 - 1 / R ^ 2 < 1 - s := by
  obtain ⟨h0, h1, heq⟩ := h
  have hR0 : 0 < R := by linarith
  have hlog : 0 < -Real.log s := by linarith [Real.log_neg h0 h1]
  have hmean : (1 - s) / -Real.log s = 1 / R := by
    rw [heq, div_div, mul_comm, ← div_div, div_self hlog.ne']
  have hlt := geometric_lt_logarithmic h0 h1
  rw [hmean] at hlt
  have hsq : Real.sqrt s ^ 2 < (1 / R) ^ 2 := pow_lt_pow_left₀ hlt (Real.sqrt_nonneg s) two_ne_zero
  rw [Real.sq_sqrt h0.le, one_div, inv_pow, ← one_div] at hsq
  linarith

end PaperTests.Outside.Outbreak
