import Mathlib.Analysis.Calculus.ContDiff.Basic
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic

/-!
# The Price equation: end points, and the route between them

Source: arXiv:2612.38182v1. `f i` is group `i`'s starting share, `w i t` its size relative to the start,
`φ i t` its trait value. Time runs from 0 to 1.
-/

open MeasureTheory intervalIntegral
open scoped BigOperators

namespace PaperTests.Outside.Price

variable {ι : Type*} [Fintype ι]

/-- Average over the starting population. -/
noncomputable def avg (f g : ι → ℝ) : ℝ := ∑ i, f i * g i

/-- Covariance over the starting population. -/
noncomputable def cov (f g h : ι → ℝ) : ℝ := avg f (fun i => g i * h i) - avg f g * avg f h

/-- Selection along a route (the paper's eq. for `S`). -/
noncomputable def selection (f : ι → ℝ) (w φ : ι → ℝ → ℝ) : ℝ :=
  ∑ i, f i * ∫ t in (0:ℝ)..1, φ i t * (deriv (w i) t - ∑ k, f k * deriv (w k) t)

/-- Average transmission along a route (the paper's eq. for `T̄`). -/
noncomputable def transmission (f : ι → ℝ) (w φ : ι → ℝ → ℝ) : ℝ :=
  ∑ i, f i * ∫ t in (0:ℝ)..1, w i t * deriv (φ i) t

/-- The covariance part of transmission along a route. -/
noncomputable def transmissionCov (f : ι → ℝ) (w φ : ι → ℝ → ℝ) : ℝ :=
  ∑ i, f i * ∫ t in (0:ℝ)..1, w i t * (deriv (φ i) t - ∑ k, f k * deriv (φ k) t)

/-- A smooth route that starts with every group at relative size 1. -/
def Route (w φ : ι → ℝ → ℝ) : Prop :=
  (∀ i, ContDiff ℝ 1 (w i)) ∧ (∀ i, ContDiff ℝ 1 (φ i)) ∧ ∀ i, w i 0 = 1

/-- The classic Price equation holds for every start and end state: the change in the mean trait, times mean
fitness, is the covariance of fitness with the starting trait plus the mean of fitness times trait change. -/
theorem classic_identity (f w φ₀ φ₁ : ι → ℝ) (hw : avg f w ≠ 0) :
    avg f w * (avg f (fun i => w i / avg f w * φ₁ i) - avg f φ₀) =
      cov f w φ₀ + avg f (fun i => w i * (φ₁ i - φ₀ i)) := by
  have h : avg f (fun i => w i / avg f w * φ₁ i) = avg f (fun i => w i * φ₁ i) / avg f w := by
    simp only [avg, Finset.sum_div]
    exact Finset.sum_congr rfl fun i _ => by ring
  have h2 : avg f (fun i => w i * (φ₁ i - φ₀ i)) =
      avg f (fun i => w i * φ₁ i) - avg f (fun i => w i * φ₀ i) := by
    simp only [avg, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl fun i _ => by ring
  rw [h, h2, cov]
  field_simp
  ring

/-- Selection plus transmission along a route is not fixed by the start and end states: no function of those
states alone gives it, however many groups there are, once some group has a nonzero share. -/
theorem total_depends_on_route (f : ι → ℝ) (hf : ∃ i, f i ≠ 0) :
    ¬ ∃ F : (ι → ℝ) → (ι → ℝ) → (ι → ℝ) → (ι → ℝ) → ℝ, ∀ w φ : ι → ℝ → ℝ, Route w φ →
      selection f w φ + transmission f w φ =
        F (fun i => w i 0) (fun i => φ i 0) (fun i => w i 1) (fun i => φ i 1) := by
  classical
  rintro ⟨F, hF⟩
  obtain ⟨j, hj⟩ := hf
  -- one group changes; its size grows as `1 + t` on one route and `1 + t ^ 2` on the other
  let φ : ι → ℝ → ℝ := fun i t => if i = j then t else 0
  let w : ℕ → ι → ℝ → ℝ := fun m i t => if i = j then 1 + t ^ m else 1
  have dw : ∀ m i t, deriv (w m i) t = if i = j then (m : ℝ) * t ^ (m - 1) else 0 := by
    intro m i t
    by_cases h : i = j <;> simp [w, h]
  have dφ : ∀ i t, deriv (φ i) t = if i = j then 1 else 0 := by
    intro i t
    by_cases h : i = j <;> simp [φ, h]
  have hr : ∀ m, m ≠ 0 → Route (w m) φ := by
    intro m hm
    refine ⟨fun i => ?_, fun i => ?_, fun i => ?_⟩
    · by_cases h : i = j
      · simp only [w, h, ite_true]; fun_prop
      · simp only [w, h, ite_false]; fun_prop
    · by_cases h : i = j
      · simp only [φ, h, ite_true]; fun_prop
      · simp only [φ, h, ite_false]; fun_prop
    · by_cases h : i = j <;> simp [w, h, hm]
  have hs : ∀ m, selection f (w m) φ =
      f j * ∫ t in (0:ℝ)..1, t * ((m : ℝ) * t ^ (m - 1) - f j * ((m : ℝ) * t ^ (m - 1))) := by
    intro m
    unfold selection
    rw [Finset.sum_eq_single j]
    · simp [dw, φ]
    · intro i _ h; simp [φ, h]
    · simp
  have ht : ∀ m, transmission f (w m) φ = f j * ∫ t in (0:ℝ)..1, (1 + t ^ m) := by
    intro m
    unfold transmission
    rw [Finset.sum_eq_single j]
    · simp [dφ, w]
    · intro i _ h; simp [dφ, h]
    · simp
  have h1 := hF _ _ (hr 1 one_ne_zero)
  have h2 := hF _ _ (hr 2 two_ne_zero)
  have e1 : selection f (w 1) φ + transmission f (w 1) φ = selection f (w 2) φ + transmission f (w 2) φ := by
    rw [h1, h2]
    have a0 : (fun i => w 1 i 0) = fun i => w 2 i 0 := by
      funext i; by_cases h : i = j <;> simp [w, h]
    have a1 : (fun i => w 1 i 1) = fun i => w 2 i 1 := by
      funext i; by_cases h : i = j <;> simp [w, h]
    rw [a0, a1]
  rw [hs, hs, ht, ht] at e1
  have i1 : (∫ t in (0:ℝ)..1, t * (((1:ℕ) : ℝ) * t ^ (1 - 1) - f j * (((1:ℕ) : ℝ) * t ^ (1 - 1)))) = (1 - f j) / 2 := by
    have : (fun t : ℝ => t * (((1:ℕ) : ℝ) * t ^ (1 - 1) - f j * (((1:ℕ) : ℝ) * t ^ (1 - 1)))) =
        fun t => (1 - f j) * t := by funext t; simp; ring
    rw [this, intervalIntegral.integral_const_mul, integral_id]; ring
  have i2 : (∫ t in (0:ℝ)..1, t * (((2:ℕ) : ℝ) * t ^ (2 - 1) - f j * (((2:ℕ) : ℝ) * t ^ (2 - 1)))) = 2 * (1 - f j) / 3 := by
    have : (fun t : ℝ => t * (((2:ℕ) : ℝ) * t ^ (2 - 1) - f j * (((2:ℕ) : ℝ) * t ^ (2 - 1)))) =
        fun t => (2 * (1 - f j)) * t ^ 2 := by funext t; simp; ring
    rw [this, intervalIntegral.integral_const_mul, integral_pow]; norm_num; ring
  have i3 : ∀ m : ℕ, (∫ t in (0:ℝ)..1, (1 + t ^ m)) = 1 + 1 / ((m : ℝ) + 1) := by
    intro m
    rw [intervalIntegral.integral_add (by simp) (by apply Continuous.intervalIntegrable; fun_prop), integral_pow]
    simp
  rw [i1, i2, i3, i3] at e1
  push_cast at e1
  have : f j ^ 2 = 0 := by linarith [e1]
  exact hj (by simpa using this)

/-- Selection plus the covariance part of transmission is the same on every smooth route: it is the covariance of
final fitness with the final trait. -/
theorem covariance_part_route_free (f : ι → ℝ) (hf : ∑ i, f i = 1) (w φ : ι → ℝ → ℝ) (h : Route w φ) :
    selection f w φ + transmissionCov f w φ = cov f (fun i => w i 1) (fun i => φ i 1) := by
  obtain ⟨hw, hφ, h0⟩ := h
  have cw : ∀ i, Continuous (w i) := fun i => (hw i).continuous
  have cφ : ∀ i, Continuous (φ i) := fun i => (hφ i).continuous
  have cdw : ∀ i, Continuous (deriv (w i)) := fun i => (hw i).continuous_deriv le_rfl
  have cdφ : ∀ i, Continuous (deriv (φ i)) := fun i => (hφ i).continuous_deriv le_rfl
  let G : ℝ → ℝ := fun t => ∑ i, f i * (φ i t * w i t) - (∑ i, f i * w i t) * ∑ k, f k * φ k t
  let g : ℝ → ℝ := fun t => ∑ i, f i * (φ i t * (deriv (w i) t - ∑ k, f k * deriv (w k) t)) +
    ∑ i, f i * (w i t * (deriv (φ i) t - ∑ k, f k * deriv (φ k) t))
  have hG : ∀ t, HasDerivAt G (g t) t := by
    intro t
    have dw : ∀ i, HasDerivAt (w i) (deriv (w i) t) t := fun i =>
      ((hw i).differentiable one_ne_zero t).hasDerivAt
    have dφ : ∀ i, HasDerivAt (φ i) (deriv (φ i) t) t := fun i =>
      ((hφ i).differentiable one_ne_zero t).hasDerivAt
    have a := HasDerivAt.fun_sum (u := Finset.univ) fun i _ => ((dφ i).mul (dw i)).const_mul (f i)
    have b := HasDerivAt.fun_sum (u := Finset.univ) fun i _ => (dw i).const_mul (f i)
    have c := HasDerivAt.fun_sum (u := Finset.univ) fun i _ => (dφ i).const_mul (f i)
    refine (a.sub (b.mul c)).congr_deriv ?_
    simp only [g, mul_sub, mul_add, Finset.sum_sub_distrib, Finset.sum_add_distrib, ← mul_assoc,
      ← Finset.sum_mul]
    have s1 : ∑ i, f i * deriv (φ i) t * w i t = ∑ i, f i * w i t * deriv (φ i) t :=
      Finset.sum_congr rfl fun i _ => by ring
    rw [s1]
    ring
  have cg : Continuous g := by fun_prop
  have key : selection f w φ + transmissionCov f w φ = ∫ t in (0:ℝ)..1, g t := by
    simp only [g]
    rw [intervalIntegral.integral_add (by apply Continuous.intervalIntegrable; fun_prop)
      (by apply Continuous.intervalIntegrable; fun_prop),
      intervalIntegral.integral_finsetSum (fun i _ => by apply Continuous.intervalIntegrable; fun_prop),
      intervalIntegral.integral_finsetSum (fun i _ => by apply Continuous.intervalIntegrable; fun_prop)]
    simp only [intervalIntegral.integral_const_mul, selection, transmissionCov]
  rw [key, integral_eq_sub_of_hasDerivAt (fun t _ => hG t) (cg.intervalIntegrable _ _)]
  simp only [G, h0, mul_one, hf, one_mul, sub_self, sub_zero, cov, avg]
  congr 1
  exact Finset.sum_congr rfl fun i _ => by ring

end PaperTests.Outside.Price
