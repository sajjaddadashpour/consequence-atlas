import AtlasRules.Cites
import Mathlib.Analysis.Calculus.LocalExtr.Basic
import Mathlib.Analysis.Complex.Basic
import Mathlib.Analysis.Calculus.FDeriv.Analytic
import Mathlib.Topology.Instances.Rat
import Mathlib.Topology.Algebra.Order.Archimedean
import Mathlib.Tactic

/-!
# What core Lean could not say

The first paper test met steps the core project (`lean/`) cannot state: classes of analytic functions,
"a maximum inside the region is a critical point", and a bound for every real number rather than every rational
one. Each has its counterpart here. `Atlas.Cites` comes from the core project, so borrowed facts keep their source.
-/

namespace PaperTests
open Metric

/-- The Carathéodory class: analytic on the open unit disc, value 1 at 0, positive real part. -/
def Caratheodory (p : ℂ → ℂ) : Prop :=
  AnalyticOnNhd ℂ p (ball 0 1) ∧ p 0 = 1 ∧ ∀ z ∈ ball (0 : ℂ) 1, 0 < (p z).re

/-- `(1 + z) / (1 - z)` is in the class. -/
theorem caratheodory_half_plane : Caratheodory fun z => (1 + z) / (1 - z) := by
  have ne : ∀ z ∈ ball (0 : ℂ) 1, (1 - z) ≠ 0 := by
    intro z hz h
    have : z = 1 := by linear_combination -h
    simp [this] at hz
  refine ⟨fun z hz => ?_, by simp, fun z hz => ?_⟩
  · exact (analyticAt_const.add analyticAt_id).div (analyticAt_const.sub analyticAt_id) (ne z hz)
  · have hn : Complex.normSq z < 1 := by
      have : ‖z‖ < 1 := by simpa using hz
      rw [Complex.normSq_eq_norm_sq]; nlinarith [norm_nonneg z]
    have hd : 0 < Complex.normSq (1 - z) := Complex.normSq_pos.mpr (ne z hz)
    rw [Complex.div_re, ← add_div]
    apply div_pos _ hd
    simp [Complex.normSq_apply] at hn ⊢
    nlinarith

/-- A largest value inside an open interval sits where the derivative is zero. -/
theorem interior_max {f : ℝ → ℝ} {a b x : ℝ} (hx : x ∈ Set.Ioo a b)
    (h : ∀ y ∈ Set.Ioo a b, f y ≤ f x) : deriv f x = 0 :=
  IsLocalMax.deriv_eq_zero (Filter.eventually_of_mem (Ioo_mem_nhds hx.1 hx.2) h)

/-- A bound proved at every rational point holds at every real one, for a continuous function. -/
theorem bound_of_rat {f : ℝ → ℝ} (hf : Continuous f) {M : ℝ} (h : ∀ q : ℚ, f q ≤ M) (x : ℝ) : f x ≤ M :=
  Rat.denseRange_cast.induction_on (p := fun x => f x ≤ M) x (isClosed_le hf continuous_const) h

/-- A borrowed fact enters by name, as in the core project: here the known bound |c₁| ≤ 2 for the class, taken from a source. -/
theorem uses_source {p : ℂ → ℂ} (hp : Caratheodory p)
    (h : Atlas.Cites "example-source" (∀ q, Caratheodory q → ‖deriv q 0‖ ≤ 2)) : ‖deriv p 0‖ ≤ 2 :=
  h.holds p hp

end PaperTests
