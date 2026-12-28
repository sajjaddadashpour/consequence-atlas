import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.BigOperators.Field
import Mathlib.LinearAlgebra.Matrix.Notation
import Mathlib.Tactic.NormNum

/-!
# The energy price of discrimination

Source: arXiv:2612.11104v1, Theorem L and its corollary (the WAG inequality). An enzyme-like network has an empty
state and two copies, correct and wrong, of the same bound states `ι`. The wrong copy differs only in that
unbinding is faster by one factor `a > 1`. The network is in a steady state.
-/

open scoped BigOperators

namespace PaperTests.Outside.Proofreading

variable {ι : Type*} [Fintype ι]

/-- Entropy production of one pair of opposite steps with fluxes `x` and `y`, in units of Boltzmann's constant. -/
noncomputable def pairCost (x y : ℝ) : ℝ := (y - x) * Real.log (y / x)

/-- A steady network of the class. `r i` is the binding flux into state `i` (the same for both copies), `l i` the
unbinding rate, `w i` the product-release rate, `K i j` the internal rates, `p i` and `q i` the steady
probabilities of the correct and wrong copy of state `i`. -/
structure Net (ι : Type*) [Fintype ι] where
  a : ℝ
  r : ι → ℝ
  l : ι → ℝ
  w : ι → ℝ
  K : ι → ι → ℝ
  p : ι → ℝ
  q : ι → ℝ
  one_lt_a : 1 < a
  r_nonneg : ∀ i, 0 ≤ r i
  l_nonneg : ∀ i, 0 ≤ l i
  w_nonneg : ∀ i, 0 ≤ w i
  K_nonneg : ∀ i j, 0 ≤ K i j
  p_pos : ∀ i, 0 < p i
  q_pos : ∀ i, 0 < q i
  /-- a step back to the empty state exists exactly when the binding step does -/
  reversible : ∀ i, 0 < r i ↔ 0 < l i + w i
  /-- every internal step can run both ways -/
  internal_reversible : ∀ i j, 0 < K i j ↔ 0 < K j i
  /-- steady state of the correct copy -/
  steady : ∀ i, r i + ∑ j, K j i * p j = (l i + w i + ∑ j, K i j) * p i
  /-- steady state of the wrong copy: unbinding is `a` times faster, product release is not -/
  steady_wrong : ∀ i, r i + ∑ j, K j i * q j = (a * l i + w i + ∑ j, K i j) * q i
  /-- some state releases product -/
  releases : ∃ i, 0 < w i

namespace Net
variable (N : Net ι)

/-- Correct product flux. -/
def speed : ℝ := ∑ i, N.w i * N.p i
/-- Wrong product flux over correct product flux. -/
noncomputable def error : ℝ := (∑ i, N.w i * N.q i) / N.speed
/-- Entropy production of all step pairs of the network. -/
noncomputable def dissipation : ℝ :=
  ∑ i, pairCost ((N.l i + N.w i) * N.p i) (N.r i) + ∑ i, pairCost ((N.a * N.l i + N.w i) * N.q i) (N.r i) +
    (∑ i, ∑ j, pairCost (N.K i j * N.p i) (N.K j i * N.p j)) / 2 +
    (∑ i, ∑ j, pairCost (N.K i j * N.q i) (N.K j i * N.q j)) / 2

end Net

theorem pairCost_nonneg {x y : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) : 0 ≤ pairCost x y := by
  unfold pairCost
  rcases hx.eq_or_lt with rfl | hx
  · simp
  rcases hy.eq_or_lt with rfl | hy
  · simp
  rcases le_total x y with h | h
  · exact mul_nonneg (by linarith) (Real.log_nonneg ((one_le_div hx).2 h))
  · exact mul_nonneg_of_nonpos_of_nonpos (by linarith)
      (Real.log_nonpos (by positivity) ((div_le_one hx).2 h))

/-- `(-log u)` where positive, else 0. -/
noncomputable def ell (u : ℝ) : ℝ := max (-Real.log u) 0
noncomputable def F (b u : ℝ) : ℝ := ell u + ell u ^ 2 / (2 * b)
noncomputable def H (b u : ℝ) : ℝ := -(ell u ^ 2 / 2 + ell u ^ 3 / (6 * b))

theorem ell_nonneg (u : ℝ) : 0 ≤ ell u := le_max_right _ _

theorem ell_of_one_le {u : ℝ} (h : 1 ≤ u) : ell u = 0 :=
  max_eq_right (by linarith [Real.log_nonneg h])

theorem exp_ell {u : ℝ} (h0 : 0 < u) (h : u ≤ 1) : Real.exp (ell u) = 1 / u := by
  rw [ell, max_eq_left (by linarith [Real.log_nonpos h0.le h]), Real.exp_neg, Real.exp_log h0, one_div]

/-- The paper's condition PAIR. -/
theorem pair_step {b u v : ℝ} (hb : 0 < b) (hu : 0 < u) (hv : 0 < v) :
    0 ≤ F b u * (v / u - 1) - (H b v - H b u) := by
  have hy := ell_nonneg v
  rcases le_total 1 u with h | h
  · have : ell u = 0 := ell_of_one_le h
    simp only [F, H, this]
    have : 0 ≤ ell v ^ 2 / 2 + ell v ^ 3 / (6 * b) := by positivity
    norm_num
    linarith
  · have hx := ell_nonneg u
    have e : Real.exp (ell u) = 1 / u := exp_ell hu h
    have key : ell u - ell v ≤ v / u - 1 := by
      rcases le_total 1 v with h' | h'
      · have := Real.add_one_le_exp (ell u)
        have : v / u ≥ 1 / u := by gcongr
        linarith
      · have h2 := Real.add_one_le_exp (ell u - ell v)
        rw [Real.exp_sub, e, exp_ell hv h'] at h2
        have : 1 / u / (1 / v) = v / u := by field_simp
        linarith
    have hF : 0 ≤ F b u := by unfold F; positivity
    have h1 := mul_le_mul_of_nonneg_left key hF
    have h2 : F b u * (ell u - ell v) - (H b v - H b u) =
        (ell u - ell v) ^ 2 / 2 + (ell u - ell v) ^ 2 * (2 * ell u + ell v) / (6 * b) := by
      unfold F H; field_simp; ring
    have h3 : 0 ≤ (ell u - ell v) ^ 2 / 2 + (ell u - ell v) ^ 2 * (2 * ell u + ell v) / (6 * b) := by
      positivity
    linarith

/-- The paper's condition DUAL, in the form its proof checks. -/
theorem dual_step {a u s : ℝ} (ha : 1 < a) (hu : 0 < u) (hs : 0 < s) :
    0 ≤ (F (a - 1) u * (a / u - 1) + H (a - 1) u) / (a - 1) - (F (a - 1) u + H (a - 1) u / (a - 1)) * s +
      (s - 1) * Real.log s := by
  have hb : 0 < a - 1 := by linarith
  have hf : 0 ≤ (s - 1) * Real.log s := by
    have := pairCost_nonneg zero_le_one hs.le
    simpa [pairCost] using this
  rcases le_total 1 u with h | h
  · simpa [F, H, ell_of_one_le h] using hf
  · set x := ell u with hx
    have x0 : 0 ≤ x := ell_nonneg u
    have e : Real.exp x = 1 / u := exp_ell hu h
    set y := Real.exp x with hy
    have y1 : x + 1 ≤ y := Real.add_one_le_exp x
    have first : 0 ≤ x * y - x * s + (s - 1) * Real.log s := by
      rcases le_total s y with h' | h'
      · nlinarith
      · have : x ≤ Real.log s := (Real.le_log_iff_exp_le hs).2 h'
        nlinarith
    have expand : (F (a - 1) u * (a / u - 1) + H (a - 1) u) / (a - 1) - (F (a - 1) u + H (a - 1) u / (a - 1)) * s +
        (s - 1) * Real.log s =
        (x * y - x * s + (s - 1) * Real.log s) + (x ^ 2 / 2 * (y - 1) + x * (y - 1)) / (a - 1) +
          (x ^ 2 / 2 * (y - 1) - x ^ 3 / 6 + s * x ^ 3 / 6) / (a - 1) ^ 2 := by
      have : a / u = a * y := by rw [e]; ring
      rw [this]; unfold F H; rw [← hx]
      field_simp
      ring
    rw [expand]
    have second : 0 ≤ x ^ 2 / 2 * (y - 1) + x * (y - 1) := by
      have : 0 ≤ y - 1 := by linarith
      positivity
    have third : 0 ≤ x ^ 2 / 2 * (y - 1) - x ^ 3 / 6 + s * x ^ 3 / 6 := by
      have h1 : x ^ 2 / 2 * x ≤ x ^ 2 / 2 * (y - 1) := by gcongr; linarith
      have h2 : 0 ≤ s * x ^ 3 / 6 := by positivity
      have h3 : 0 ≤ x ^ 3 := by positivity
      nlinarith
    positivity

/-- Tangent line of `F` at `m` (used in place of Jensen's inequality). -/
theorem tangent {b u m : ℝ} (hb : 0 < b) (hu : 0 < u) (hm : 0 < m) (hE : 0 ≤ -Real.log m) :
    (-Real.log m) + (-Real.log m) ^ 2 / (2 * b) - (1 + (-Real.log m) / b) * (u / m - 1) ≤ F b u := by
  set E := -Real.log m
  have h1 : Real.log (u / m) ≤ u / m - 1 := by
    have := Real.log_le_sub_one_of_pos (div_pos hu hm); linarith
  rw [Real.log_div hu.ne' hm.ne'] at h1
  have h2 : 0 ≤ 1 + E / b := by positivity
  have h3 := mul_le_mul_of_nonneg_left h1 h2
  have h4 : -Real.log u ≤ ell u := le_max_left _ _
  have h5 := ell_nonneg u
  have h6 : E + E ^ 2 / (2 * b) - (1 + E / b) * (E - -Real.log u) ≤ F b u := by
    have : F b u - (E + E ^ 2 / (2 * b) - (1 + E / b) * (E - -Real.log u)) =
        (ell u - -Real.log u) * (1 + E / b) + (ell u - E) ^ 2 / (2 * b) := by
      unfold F; field_simp; ring
    have : 0 ≤ (ell u - -Real.log u) * (1 + E / b) + (ell u - E) ^ 2 / (2 * b) := by
      have : 0 ≤ ell u - -Real.log u := by linarith
      positivity
    linarith
  have h7 : Real.log u - Real.log m = E - -Real.log u := by simp only [E]; ring
  rw [h7] at h3
  linarith

namespace Net
variable (N : Net ι)

theorem speed_pos : 0 < N.speed := by
  obtain ⟨i, hi⟩ := N.releases
  exact Finset.sum_pos' (fun j _ => mul_nonneg (N.w_nonneg j) (N.p_pos j).le)
    ⟨i, Finset.mem_univ i, mul_pos hi (N.p_pos i)⟩

theorem error_pos : 0 < N.error := by
  obtain ⟨i, hi⟩ := N.releases
  exact div_pos (Finset.sum_pos' (fun j _ => mul_nonneg (N.w_nonneg j) (N.q_pos j).le)
    ⟨i, Finset.mem_univ i, mul_pos hi (N.q_pos i)⟩) N.speed_pos

/-- The correct copy's binding and unbinding steps alone already cost this much. -/
theorem exchange_bound (hE : N.error ≤ 1 / N.a) :
    N.speed * (Real.log (1 / N.a / N.error) + Real.log (1 / N.a / N.error) ^ 2 / (2 * (N.a - 1))) ≤
      ∑ i, pairCost ((N.l i + N.w i) * N.p i) (N.r i) := by
  have ha := N.one_lt_a
  have a0 : 0 < N.a := by linarith
  have hb : 0 < N.a - 1 := by linarith
  set b := N.a - 1 with hbdef
  let u : ι → ℝ := fun i => N.a * N.q i / N.p i
  have u0 : ∀ i, 0 < u i := fun i => div_pos (mul_pos a0 (N.q_pos i)) (N.p_pos i)
  let X : ι → ℝ := fun i => (N.l i + N.w i) * N.p i
  -- (KL) and (TT)
  have KL : ∀ i, X i = N.r i + ∑ j, N.K j i * N.p j - ∑ j, N.K i j * N.p i := by
    intro i
    have := N.steady i
    simp only [X, ← Finset.sum_mul]; linarith
  have TT : ∀ i, b * (N.l i * N.p i) =
      N.r i * (N.a / u i - 1) + ∑ j, N.K j i * N.p j * (u j / u i - 1) := by
    intro i
    have h1 := N.steady i
    have h2 := N.steady_wrong i
    have pi := (N.p_pos i).ne'
    have qi := (N.q_pos i).ne'
    have e : ∑ j, N.K j i * N.p j * (u j / u i - 1) =
        (∑ j, N.K j i * N.q j) * (N.p i / N.q i) - ∑ j, N.K j i * N.p j := by
      rw [Finset.sum_mul, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun j _ => ?_
      have pj := (N.p_pos j).ne'
      simp only [u]; field_simp
    have e2 : N.a / u i = N.p i / N.q i := by simp only [u]; field_simp
    rw [e, e2]
    have h3 : (N.r i + ∑ j, N.K j i * N.q j) * (N.p i / N.q i) =
        (N.a * N.l i + N.w i + ∑ j, N.K i j) * N.p i := by rw [h2]; field_simp
    rw [hbdef]; linarith
  let Fi : ι → ℝ := fun i => F b (u i)
  let Hi : ι → ℝ := fun i => H b (u i)
  -- one state at a time
  have local_bound : ∀ i, (Fi i + Hi i / b) * X i - N.r i * ((Fi i * (N.a / u i - 1) + Hi i) / b) ≤
      pairCost (X i) (N.r i) := by
    intro i
    rcases (N.r_nonneg i).eq_or_lt with h | h
    · have : ¬ 0 < N.l i + N.w i := fun h' => absurd ((N.reversible i).2 h') (by rw [← h]; exact lt_irrefl _)
      have h0 : N.l i + N.w i = 0 := le_antisymm (not_lt.1 this) (add_nonneg (N.l_nonneg i) (N.w_nonneg i))
      simp [X, h0, ← h, pairCost]
    · have X0 : 0 < X i := mul_pos ((N.reversible i).1 h) (N.p_pos i)
      have d := mul_nonneg h.le (dual_step ha (u0 i) (div_pos X0 h))
      have l : Real.log (N.r i / X i) = -Real.log (X i / N.r i) := by rw [← Real.log_inv, inv_div]
      have : pairCost (X i) (N.r i) = N.r i * ((X i / N.r i - 1) * Real.log (X i / N.r i)) := by
        unfold pairCost; rw [l]; field_simp; ring
      rw [this]
      have e : N.r i * ((Fi i + Hi i / b) * (X i / N.r i)) = (Fi i + Hi i / b) * X i := by field_simp
      simp only [← hbdef] at d
      simp only [Fi, Hi] at e ⊢
      linarith
  -- the certificate identity
  have master : ∑ i, ((Fi i + Hi i / b) * X i - N.r i * ((Fi i * (N.a / u i - 1) + Hi i) / b)) =
      ∑ i, N.w i * N.p i * Fi i +
        ∑ i, ∑ j, N.K j i * N.p j * ((Fi i * (u j / u i - 1) - (Hi j - Hi i)) / b) := by
    have swap : ∑ i, ∑ j, N.K i j * N.p i * Hi i = ∑ i, ∑ j, N.K j i * N.p j * Hi j := Finset.sum_comm
    have each : ∀ i, (Fi i + Hi i / b) * X i - N.r i * ((Fi i * (N.a / u i - 1) + Hi i) / b) =
        N.w i * N.p i * Fi i + ∑ j, N.K j i * N.p j * ((Fi i * (u j / u i - 1) - (Hi j - Hi i)) / b) +
          (∑ j, N.K j i * N.p j * Hi j - ∑ j, N.K i j * N.p i * Hi i) / b := by
      intro i
      have s : ∑ j, N.K j i * N.p j * ((Fi i * (u j / u i - 1) - (Hi j - Hi i)) / b) =
          Fi i / b * ∑ j, N.K j i * N.p j * (u j / u i - 1) - (∑ j, N.K j i * N.p j * Hi j) / b +
            Hi i / b * ∑ j, N.K j i * N.p j := by
        rw [Finset.mul_sum, Finset.mul_sum, Finset.sum_div, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun j _ => by ring
      have t := TT i
      have k := KL i
      have x : X i = N.l i * N.p i + N.w i * N.p i := by simp only [X]; ring
      have t' : ∑ j, N.K j i * N.p j * (u j / u i - 1) = b * (N.l i * N.p i) - N.r i * (N.a / u i - 1) := by linarith
      have k' : ∑ j, N.K j i * N.p j = X i - N.r i + ∑ j, N.K i j * N.p i := by linarith
      have o : ∑ j, N.K i j * N.p i * Hi i = (∑ j, N.K i j * N.p i) * Hi i := by rw [Finset.sum_mul]
      rw [s, t', k', o, x]
      field_simp
      ring
    rw [Finset.sum_congr rfl fun i _ => each i, Finset.sum_add_distrib, Finset.sum_add_distrib,
      ← Finset.sum_div, Finset.sum_sub_distrib, swap]
    simp
  have cert : ∑ i, N.w i * N.p i * Fi i ≤ ∑ i, pairCost (X i) (N.r i) := by
    have h1 := Finset.sum_le_sum fun i (_ : i ∈ Finset.univ) => local_bound i
    have h2 : 0 ≤ ∑ i, ∑ j, N.K j i * N.p j * ((Fi i * (u j / u i - 1) - (Hi j - Hi i)) / b) :=
      Finset.sum_nonneg fun i _ => Finset.sum_nonneg fun j _ =>
        mul_nonneg (mul_nonneg (N.K_nonneg _ _) (N.p_pos j).le) (div_nonneg (pair_step hb (u0 i) (u0 j)) hb.le)
    linarith
  refine le_trans ?_ cert
  -- averaging over the product-releasing states
  have m0 : 0 < N.a * N.error := mul_pos a0 N.error_pos
  have le1 : N.a * N.error ≤ 1 := by
    have := mul_le_mul_of_nonneg_left hE a0.le
    rwa [mul_one_div_cancel a0.ne'] at this
  have E0 : 0 ≤ -Real.log (N.a * N.error) := by linarith [Real.log_nonpos m0.le le1]
  have El : Real.log (1 / N.a / N.error) = -Real.log (N.a * N.error) := by
    rw [← Real.log_inv, div_div, one_div]
  rw [El]
  set E := -Real.log (N.a * N.error)
  have t := Finset.sum_le_sum fun i (_ : i ∈ Finset.univ) =>
    mul_le_mul_of_nonneg_left (tangent hb (u0 i) m0 E0) (mul_nonneg (N.w_nonneg i) (N.p_pos i).le)
  refine le_trans (le_of_eq ?_) t
  have mean : ∑ i, N.w i * N.p i * (u i / (N.a * N.error) - 1) = 0 := by
    have h1 : ∀ i, N.w i * N.p i * (u i / (N.a * N.error) - 1) = N.w i * N.q i / N.error - N.w i * N.p i := by
      intro i
      have := (N.p_pos i).ne'
      have := N.error_pos.ne'
      simp only [u]; field_simp
    rw [Finset.sum_congr rfl fun i _ => h1 i, Finset.sum_sub_distrib, ← Finset.sum_div]
    have : (∑ i, N.w i * N.q i) / N.error = N.speed := by
      have h2 := N.speed_pos.ne'
      have h3 := N.error_pos.ne'
      rw [div_eq_iff h3, error]; field_simp
    rw [this, speed, sub_self]
  have : ∀ i, N.w i * N.p i * (E + E ^ 2 / (2 * b) - (1 + E / b) * (u i / (N.a * N.error) - 1)) =
      N.w i * N.p i * (E + E ^ 2 / (2 * b)) - (1 + E / b) * (N.w i * N.p i * (u i / (N.a * N.error) - 1)) := by
    intro i; ring
  rw [Finset.sum_congr rfl fun i _ => this i, Finset.sum_sub_distrib, ← Finset.mul_sum, mean,
    ← Finset.sum_mul, speed]
  ring

/-- **The price of accuracy.** Pushing the error below `1 / a` costs, per correct product, at least
`E + E² / (2 (a - 1))` of entropy production, where `E` is the log of the improvement. -/
theorem price_of_accuracy (hE : N.error < 1 / N.a) :
    Real.log (1 / N.a / N.error) + Real.log (1 / N.a / N.error) ^ 2 / (2 * (N.a - 1)) ≤
      N.dissipation / N.speed ∧
    Real.log (1 / N.a / N.error) < N.dissipation / N.speed := by
  have a0 : 0 < N.a := by linarith [N.one_lt_a]
  have hb : 0 < N.a - 1 := by linarith [N.one_lt_a]
  have h := N.exchange_bound hE.le
  have h1 : 0 ≤ ∑ i, pairCost ((N.a * N.l i + N.w i) * N.q i) (N.r i) := Finset.sum_nonneg fun i _ =>
    pairCost_nonneg (mul_nonneg (add_nonneg (mul_nonneg a0.le (N.l_nonneg i)) (N.w_nonneg i)) (N.q_pos i).le) (N.r_nonneg i)
  have h2 : 0 ≤ ∑ i, ∑ j, pairCost (N.K i j * N.p i) (N.K j i * N.p j) := Finset.sum_nonneg fun i _ =>
    Finset.sum_nonneg fun j _ => pairCost_nonneg (mul_nonneg (N.K_nonneg _ _) (N.p_pos _).le)
      (mul_nonneg (N.K_nonneg _ _) (N.p_pos _).le)
  have h3 : 0 ≤ ∑ i, ∑ j, pairCost (N.K i j * N.q i) (N.K j i * N.q j) := Finset.sum_nonneg fun i _ =>
    Finset.sum_nonneg fun j _ => pairCost_nonneg (mul_nonneg (N.K_nonneg _ _) (N.q_pos _).le)
      (mul_nonneg (N.K_nonneg _ _) (N.q_pos _).le)
  have main : Real.log (1 / N.a / N.error) + Real.log (1 / N.a / N.error) ^ 2 / (2 * (N.a - 1)) ≤
      N.dissipation / N.speed := by
    rw [le_div_iff₀ N.speed_pos, mul_comm, dissipation]
    linarith
  refine ⟨main, lt_of_lt_of_le ?_ main⟩
  have : 0 < Real.log (1 / N.a / N.error) := Real.log_pos ((one_lt_div N.error_pos).2 hE)
  have : 0 < Real.log (1 / N.a / N.error) ^ 2 / (2 * (N.a - 1)) := by positivity
  linarith

/-- A network of the class whose error really is below `1 / a`, so the theorem is not about nothing: two bound states,
entry `0` and exit `1`, with `a = 2` and an error of `23/60 < 1/2`. -/
noncomputable def example₁ : Net (Fin 2) where
  a := 2
  r := ![1, 1 / 10]
  l := ![1, 1]
  w := ![0, 1 / 10]
  K := !![0, 1; 1 / 10, 0]
  p := ![121 / 230, 12 / 23]
  q := ![17 / 50, 1 / 5]
  one_lt_a := by norm_num
  r_nonneg := by intro i; fin_cases i <;> norm_num
  l_nonneg := by intro i; fin_cases i <;> norm_num
  w_nonneg := by intro i; fin_cases i <;> norm_num
  K_nonneg := by intro i j; fin_cases i <;> fin_cases j <;> norm_num
  p_pos := by intro i; fin_cases i <;> norm_num
  q_pos := by intro i; fin_cases i <;> norm_num
  reversible := by intro i; fin_cases i <;> norm_num
  internal_reversible := by intro i j; fin_cases i <;> fin_cases j <;> norm_num
  steady := by intro i; fin_cases i <;> norm_num [Fin.sum_univ_two]
  steady_wrong := by intro i; fin_cases i <;> norm_num [Fin.sum_univ_two]
  releases := ⟨1, by norm_num⟩

theorem example₁_error : example₁.error = 23 / 60 ∧ example₁.error < 1 / example₁.a := by
  constructor <;> norm_num [error, speed, example₁, Fin.sum_univ_two]

end Net
end PaperTests.Outside.Proofreading
