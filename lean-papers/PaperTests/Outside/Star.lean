import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Topology.Algebra.Order.LiminfLimsup

/-!
# Cooperation on a star when two update rules are mixed

Source: arXiv:2612.17061v1. One hub, `n` leaves. A cooperator pays `c` per neighbour, who gains `b`. An individual
with payoff `π` has fitness `1 - w + w π`. Each step is death-Birth with probability `1 - e`, Birth-death otherwise.
A state is the hub's type and the number `i` of cooperating leaves.
-/

namespace PaperTests.Outside.Star

/-- Fitness at selection strength `w`. -/
def fit (w π : ℝ) : ℝ := 1 - w + w * π

/-- Payoffs: the hub, a cooperating leaf, a defecting leaf. `s = 1` for a cooperating hub, `0` for a defecting one. -/
def hubPay (n b c s i : ℝ) : ℝ := i * b - s * n * c
def coopPay (b c s : ℝ) : ℝ := s * b - c
def defPay (b s : ℝ) : ℝ := s * b

/-- Total fitness of the leaves, and of everyone. -/
def leaves (n b c s i w : ℝ) : ℝ := i * fit w (coopPay b c s) + (n - i) * fit w (defPay b s)
def total (n b c s i w : ℝ) : ℝ := leaves n b c s i w + fit w (hubPay n b c s i)

/-- One-step probability that the hub's offspring replaces a leaf of the other type (`k` such leaves):
the leaf dies (death-Birth), or the hub is chosen to reproduce and hits it (Birth-death). -/
noncomputable def leafStep (n e b c s i k w : ℝ) : ℝ :=
  (1 - e) * (k / (n + 1)) + e * (fit w (hubPay n b c s i) / total n b c s i w * (k / n))

/-- One-step probability that a leaf of the other type (payoff `π`, `k` such leaves) replaces the hub:
the hub dies and that leaf wins (death-Birth), or that leaf is chosen to reproduce (Birth-death). -/
noncomputable def hubStep (n e b c s i k π w : ℝ) : ℝ :=
  (1 - e) * (1 / (n + 1) * (k * fit w π / leaves n b c s i w)) + e * (k * fit w π / total n b c s i w)

/-- `hC w i`, `hD w i`: the chance that cooperators take over from `i` cooperating leaves with a cooperating or a
defecting hub. These are the first-step equations of the process: what happens from a state is the average of what
happens after the next change. -/
structure Fixation (n : ℕ) (e b c : ℝ) (hC hD : ℝ → ℕ → ℝ) : Prop where
  all_coop : ∀ w, hC w n = 1
  all_def : ∀ w, hD w 0 = 0
  coop_hub : ∀ᶠ w in nhds (0 : ℝ), ∀ i < n,
    (leafStep n e b c 1 i (n - i) w + hubStep n e b c 1 i (n - i) (defPay b 1) w) * hC w i =
      leafStep n e b c 1 i (n - i) w * hC w (i + 1) + hubStep n e b c 1 i (n - i) (defPay b 1) w * hD w i
  def_hub : ∀ᶠ w in nhds (0 : ℝ), ∀ i < n,
    (leafStep n e b c 0 (i + 1) (i + 1) w + hubStep n e b c 0 (i + 1) (i + 1) (coopPay b c 0) w) * hD w (i + 1) =
      leafStep n e b c 0 (i + 1) (i + 1) w * hD w i +
        hubStep n e b c 0 (i + 1) (i + 1) (coopPay b c 0) w * hC w (i + 1)

/-- Chance that one cooperator, placed at a uniformly random vertex among defectors, takes over. -/
noncomputable def randomStart (n : ℕ) (hC hD : ℝ → ℕ → ℝ) (w : ℝ) : ℝ := (hC w 0 + n * hD w 1) / (n + 1)

/-- The paper's polynomials `U` and `V`. -/
def U (n e : ℝ) : ℝ := e * n ^ 2 * ((n ^ 2 - 6 * n + 1) - 2 * e * (n - 1) * (n - 3))
def V (n e : ℝ) : ℝ := 4 * n ^ 2 * (n - 1) + e * n * (8 * n ^ 3 - 19 * n ^ 2 + 22 * n - 7) +
  e ^ 2 * (n - 1) * (2 * n ^ 4 - 13 * n ^ 3 + 21 * n ^ 2 - 17 * n + 3) - e ^ 3 * (n - 1) ^ 4 * (n - 3)

/-- The denominator of the paper's slope formula. -/
def den (n e : ℝ) : ℝ := 2 * (n + 1) ^ 2 * (n - e * (n - 1)) * (e * (n - 1) ^ 2 + 2 * n)

/-! ### The linear equations have one solution -/

/-- Two solutions of `(L+H)x_i = L x_{i+1} + H y_i + ..`, `(L+H)y_{i+1} = L y_i + H x_{i+1} + ..` with the same ends agree. -/
theorem unique {n : ℕ} {L H : ℝ} (hL : 0 < L) (hH : 0 < H) (x y : ℕ → ℝ) (hn : x n = 0) (h0 : y 0 = 0)
    (hx : ∀ i < n, (L + H) * x i = L * x (i + 1) + H * y i)
    (hy : ∀ i < n, (L + H) * y (i + 1) = L * y i + H * x (i + 1)) :
    (∀ i ≤ n, x i = 0) ∧ ∀ i ≤ n, y i = 0 := by
  -- x i = (L k + i H k)/(L+H), y i = i H k/(L+H) with k = x 1
  have form : ∀ i ≤ n, (L + H) * x i = (L + i * H) * ((L + H) / L * x 0) ∧ (L + H) * y i = i * H * ((L + H) / L * x 0) := by
    intro i
    induction i with
    | zero => intro _; constructor
              · push_cast; field_simp; ring
              · simp [h0]
    | succ i ih =>
      intro hi
      obtain ⟨a, b⟩ := ih (by omega)
      have e1 := hx i (by omega)
      have e2 := hy i (by omega)
      have hLH : L + H ≠ 0 := by positivity
      set k := (L + H) / L * x 0
      have xi : x i = (L + i * H) * k / (L + H) := by field_simp; linarith
      have yi : y i = i * H * k / (L + H) := by field_simp; linarith
      have x1 : x (i + 1) = ((L + H) * x i - H * y i) / L := by field_simp; linarith
      have x1' : (L + H) * x (i + 1) = (L + (i + 1 : ℕ) * H) * k := by
        rw [x1, xi, yi]; push_cast; field_simp; ring
      refine ⟨x1', ?_⟩
      have x2 : x (i + 1) = (L + (i + 1 : ℕ) * H) * k / (L + H) := by field_simp; linarith
      rw [e2, yi, x2]; push_cast; field_simp; ring
  have k0 : (L + H) / L * x 0 = 0 := by
    have := (form n le_rfl).1
    rw [hn, mul_zero] at this
    have p : 0 < L + n * H := by positivity
    rcases mul_eq_zero.1 this.symm with h | h
    · exact absurd h p.ne'
    · exact h
  have hLH : L + H ≠ 0 := by positivity
  constructor <;> intro i hi
  · have := (form i hi).1; rw [k0, mul_zero] at this; exact (mul_eq_zero.1 this).resolve_left hLH
  · have := (form i hi).2; rw [k0, mul_zero] at this; exact (mul_eq_zero.1 this).resolve_left hLH


/-! ### Derivatives of the update rule at zero selection -/

/-- Neutral one-step rates per leaf. -/
private noncomputable def L0 (n e : ℝ) : ℝ := (1 - e) / (n + 1) + e / ((n + 1) * n)
private noncomputable def H0 (n e : ℝ) : ℝ := (1 - e) / ((n + 1) * n) + e / (n + 1)
/-- Sum of `payoff - 1` over the leaves. -/
private def tl (n b c s i : ℝ) : ℝ := i * (coopPay b c s - 1) + (n - i) * (defPay b s - 1)
private noncomputable def L1 (n e b c s i : ℝ) : ℝ :=
  e / n * (((hubPay n b c s i - 1) * (n + 1) - (tl n b c s i + (hubPay n b c s i - 1))) / (n + 1) ^ 2)
private noncomputable def H1 (n e b c s i π : ℝ) : ℝ :=
  (1 - e) / (n + 1) * (((π - 1) * n - tl n b c s i) / n ^ 2) +
    e * (((π - 1) * (n + 1) - (tl n b c s i + (hubPay n b c s i - 1))) / (n + 1) ^ 2)

private theorem hasDerivAt_fit (π : ℝ) : HasDerivAt (fun w => fit w π) (π - 1) 0 := by
  have h := ((hasDerivAt_id (0 : ℝ)).const_sub 1).fun_add ((hasDerivAt_id (0 : ℝ)).mul_const π)
  refine h.congr_deriv ?_
  ring

private theorem fit_zero (π : ℝ) : fit 0 π = 1 := by simp [fit]

private theorem hasDerivAt_leaves (n b c s i : ℝ) : HasDerivAt (leaves n b c s i) (tl n b c s i) 0 :=
  ((hasDerivAt_fit _).const_mul i).fun_add ((hasDerivAt_fit _).const_mul (n - i))

private theorem hasDerivAt_total (n b c s i : ℝ) :
    HasDerivAt (total n b c s i) (tl n b c s i + (hubPay n b c s i - 1)) 0 :=
  (hasDerivAt_leaves n b c s i).fun_add (hasDerivAt_fit _)

private theorem leaves_zero (n b c s i : ℝ) : leaves n b c s i 0 = n := by simp [leaves, fit_zero]
private theorem total_zero (n b c s i : ℝ) : total n b c s i 0 = n + 1 := by simp [total, leaves_zero, fit_zero]

private theorem hasDerivAt_leafStep {n : ℝ} (hn : 0 < n) (e b c s i k : ℝ) :
    HasDerivAt (leafStep n e b c s i k) (k * L1 n e b c s i) 0 := by
  have hN : total n b c s i 0 ≠ 0 := by rw [total_zero]; positivity
  have h := ((((hasDerivAt_fit (hubPay n b c s i)).div (hasDerivAt_total n b c s i) hN).mul_const
    (k / n)).const_mul e).const_add ((1 - e) * (k / (n + 1)))
  refine h.congr_deriv ?_
  rw [total_zero, fit_zero, L1]
  field_simp

private theorem hasDerivAt_hubStep {n : ℝ} (hn : 0 < n) (e b c s i k π : ℝ) :
    HasDerivAt (hubStep n e b c s i k π) (k * H1 n e b c s i π) 0 := by
  have hN : total n b c s i 0 ≠ 0 := by rw [total_zero]; positivity
  have hM : leaves n b c s i 0 ≠ 0 := by rw [leaves_zero]; positivity
  have h := ((((hasDerivAt_fit π).const_mul k).div (hasDerivAt_leaves n b c s i) hM).const_mul (1 / (n + 1))
    |>.const_mul (1 - e)).fun_add ((((hasDerivAt_fit π).const_mul k).div (hasDerivAt_total n b c s i) hN).const_mul e)
  refine h.congr_deriv ?_
  rw [total_zero, leaves_zero, fit_zero, H1]
  field_simp

private theorem leafStep_zero {n : ℝ} (hn : 0 < n) (e b c s i k : ℝ) : leafStep n e b c s i k 0 = k * L0 n e := by
  rw [leafStep, total_zero, fit_zero, L0]; field_simp

private theorem hubStep_zero {n : ℝ} (hn : 0 < n) (e b c s i k π : ℝ) :
    hubStep n e b c s i k π 0 = k * H0 n e := by
  rw [hubStep, total_zero, leaves_zero, fit_zero, H0]; field_simp

/-! ### The solution -/

/-- The denominator factor `Q` of the paper. -/
private def Q (n e : ℝ) : ℝ := e * n ^ 2 - 2 * e * n + e + 2 * n
private def R (n e : ℝ) : ℝ := e * n - e - n
private noncomputable def x0 (n e b c : ℝ) : ℝ :=
  (-2 * b * e ^ 2 * n ^ 4 + 4 * b * e ^ 2 * n ^ 3 - 2 * b * e ^ 2 * n ^ 2 + b * e * n ^ 4 - 4 * b * e * n ^ 3 - b * e * n ^ 2 + c * e ^ 3 * n ^ 5 - 5 * c * e ^ 3 * n ^ 4 + 10 * c * e ^ 3 * n ^ 3 - 10 * c * e ^ 3 * n ^ 2 + 5 * c * e ^ 3 * n - c * e ^ 3 - 2 * c * e ^ 2 * n ^ 5 + 9 * c * e ^ 2 * n ^ 4 - 18 * c * e ^ 2 * n ^ 3 + 18 * c * e ^ 2 * n ^ 2 - 8 * c * e ^ 2 * n + c * e ^ 2 - 6 * c * e * n ^ 4 + 9 * c * e * n ^ 3 - 10 * c * e * n ^ 2 + 3 * c * e * n - 2 * c * n ^ 3 + 2 * c * n ^ 2) /
    (2 * (n + 1) * Q n e ^ 2)
private noncomputable def x1 (n e b c : ℝ) : ℝ :=
  (2 * b * e ^ 3 * n ^ 5 - 6 * b * e ^ 3 * n ^ 4 + 6 * b * e ^ 3 * n ^ 3 - 2 * b * e ^ 3 * n ^ 2 - b * e ^ 2 * n ^ 5 + 5 * b * e ^ 2 * n ^ 4 - 3 * b * e ^ 2 * n ^ 3 - b * e ^ 2 * n ^ 2 - b * e * n ^ 4 - b * e * n ^ 3 - c * e ^ 4 * n ^ 6 + 6 * c * e ^ 4 * n ^ 5 - 15 * c * e ^ 4 * n ^ 4 + 20 * c * e ^ 4 * n ^ 3 - 15 * c * e ^ 4 * n ^ 2 + 6 * c * e ^ 4 * n - c * e ^ 4 + 2 * c * e ^ 3 * n ^ 6 - 12 * c * e ^ 3 * n ^ 5 + 31 * c * e ^ 3 * n ^ 4 - 42 * c * e ^ 3 * n ^ 3 + 30 * c * e ^ 3 * n ^ 2 - 10 * c * e ^ 3 * n + c * e ^ 3 + 6 * c * e ^ 2 * n ^ 5 - 20 * c * e ^ 2 * n ^ 4 + 30 * c * e ^ 2 * n ^ 3 - 20 * c * e ^ 2 * n ^ 2 + 4 * c * e ^ 2 * n + 4 * c * e * n ^ 4 - 11 * c * e * n ^ 3 + 5 * c * e * n ^ 2 + 2 * c * n ^ 3) /
    (2 * n * R n e * Q n e ^ 2)
private noncomputable def x2 (n e b c : ℝ) : ℝ :=
  (-2 * b * e ^ 2 * n ^ 3 + 2 * b * e ^ 2 * n ^ 2 + b * e * n ^ 3 - b * e * n ^ 2 + c * e ^ 3 * n ^ 4 - 4 * c * e ^ 3 * n ^ 3 + 6 * c * e ^ 3 * n ^ 2 - 4 * c * e ^ 3 * n + c * e ^ 3 - 2 * c * e ^ 2 * n ^ 4 + 7 * c * e ^ 2 * n ^ 3 - 11 * c * e ^ 2 * n ^ 2 + 7 * c * e ^ 2 * n - c * e ^ 2 - 4 * c * e * n ^ 3 + 7 * c * e * n ^ 2 - 3 * c * e * n - 2 * c * n ^ 2) /
    (2 * n * (n + 1) * R n e * Q n e)
private noncomputable def y1 (n e b c : ℝ) : ℝ :=
  (2 * b * e ^ 3 * n ^ 6 - 8 * b * e ^ 3 * n ^ 5 + 12 * b * e ^ 3 * n ^ 4 - 8 * b * e ^ 3 * n ^ 3 + 2 * b * e ^ 3 * n ^ 2 - b * e ^ 2 * n ^ 6 + 8 * b * e ^ 2 * n ^ 5 - 14 * b * e ^ 2 * n ^ 4 + 8 * b * e ^ 2 * n ^ 3 - b * e ^ 2 * n ^ 2 - b * e * n ^ 5 + 6 * b * e * n ^ 4 - b * e * n ^ 3 - c * e ^ 4 * n ^ 7 + 7 * c * e ^ 4 * n ^ 6 - 21 * c * e ^ 4 * n ^ 5 + 35 * c * e ^ 4 * n ^ 4 - 35 * c * e ^ 4 * n ^ 3 + 21 * c * e ^ 4 * n ^ 2 - 7 * c * e ^ 4 * n + c * e ^ 4 + 2 * c * e ^ 3 * n ^ 7 - 16 * c * e ^ 3 * n ^ 6 + 51 * c * e ^ 3 * n ^ 5 - 85 * c * e ^ 3 * n ^ 4 + 80 * c * e ^ 3 * n ^ 3 - 42 * c * e ^ 3 * n ^ 2 + 11 * c * e ^ 3 * n - c * e ^ 3 + 10 * c * e ^ 2 * n ^ 6 - 42 * c * e ^ 2 * n ^ 5 + 74 * c * e ^ 2 * n ^ 4 - 66 * c * e ^ 2 * n ^ 3 + 28 * c * e ^ 2 * n ^ 2 - 4 * c * e ^ 2 * n + 14 * c * e * n ^ 5 - 29 * c * e * n ^ 4 + 24 * c * e * n ^ 3 - 5 * c * e * n ^ 2 + 6 * c * n ^ 4 - 2 * c * n ^ 3) /
    (2 * n * (n + 1) * R n e * Q n e ^ 2)
private noncomputable def y2 (n e b c : ℝ) : ℝ :=
  (-2 * b * e ^ 2 * n ^ 3 + 2 * b * e ^ 2 * n ^ 2 + b * e * n ^ 3 - b * e * n ^ 2 + c * e ^ 3 * n ^ 4 - 4 * c * e ^ 3 * n ^ 3 + 6 * c * e ^ 3 * n ^ 2 - 4 * c * e ^ 3 * n + c * e ^ 3 - 2 * c * e ^ 2 * n ^ 4 + 7 * c * e ^ 2 * n ^ 3 - 11 * c * e ^ 2 * n ^ 2 + 7 * c * e ^ 2 * n - c * e ^ 2 - 4 * c * e * n ^ 3 + 7 * c * e * n ^ 2 - 3 * c * e * n - 2 * c * n ^ 2) /
    (2 * n * (n + 1) * R n e * Q n e)

private noncomputable def xs (n e b c i : ℝ) : ℝ := x0 n e b c + x1 n e b c * i + x2 n e b c * i ^ 2
private noncomputable def ys (n e b c i : ℝ) : ℝ := y1 n e b c * i + y2 n e b c * i ^ 2
/-- Neutral chances of taking over. -/
private noncomputable def hc0 (n e i : ℝ) : ℝ := (i * (e * n + 1 - e) + (e + (1 - e) * n)) / Q n e
private noncomputable def hd0 (n e i : ℝ) : ℝ := i * (e * n + 1 - e) / Q n e

private theorem Q_pos {n e : ℝ} (hn : 1 ≤ n) (he : 0 ≤ e) : 0 < Q n e := by
  have : Q n e = e * (n - 1) ^ 2 + 2 * n := by unfold Q; ring
  rw [this]; positivity

private theorem R_neg {n e : ℝ} (hn : 1 ≤ n) (he : e ≤ 1) : R n e < 0 := by unfold R; nlinarith

private theorem xs_end {n e b c : ℝ} (hn : 1 ≤ n) (he : 0 ≤ e) (he1 : e ≤ 1) : xs n e b c n = 0 := by
  have h1 := (Q_pos hn he).ne'
  have h2 := (R_neg hn he1).ne
  have h3 : n ≠ 0 := by positivity
  have h4 : n + 1 ≠ 0 := by positivity
  unfold xs x0 x1 x2
  field_simp
  unfold Q R
  ring

set_option maxRecDepth 8000 in
private theorem xs_eq {n e b c : ℝ} (hn : 1 ≤ n) (he : 0 ≤ e) (he1 : e ≤ 1) (i : ℝ) :
    (L0 n e + H0 n e) * xs n e b c i = L0 n e * xs n e b c (i + 1) + H0 n e * ys n e b c i +
      (L1 n e b c 1 i * (hc0 n e (i + 1) - hc0 n e i) - H1 n e b c 1 i (defPay b 1) * (hc0 n e i - hd0 n e i)) := by
  have h1 := (Q_pos hn he).ne'
  have h2 := (R_neg hn he1).ne
  have h3 : n ≠ 0 := by positivity
  have h4 : n + 1 ≠ 0 := by positivity
  unfold xs ys x0 x1 x2 y1 y2 L0 H0 L1 H1 hc0 hd0 tl hubPay coopPay defPay
  field_simp
  unfold Q R
  ring

set_option maxRecDepth 8000 in
private theorem ys_eq {n e b c : ℝ} (hn : 1 ≤ n) (he : 0 ≤ e) (he1 : e ≤ 1) (i : ℝ) :
    (L0 n e + H0 n e) * ys n e b c (i + 1) = L0 n e * ys n e b c i + H0 n e * xs n e b c (i + 1) +
      (H1 n e b c 0 (i + 1) (coopPay b c 0) * (hc0 n e (i + 1) - hd0 n e (i + 1)) -
        L1 n e b c 0 (i + 1) * (hd0 n e (i + 1) - hd0 n e i)) := by
  have h1 := (Q_pos hn he).ne'
  have h2 := (R_neg hn he1).ne
  have h3 : n ≠ 0 := by positivity
  have h4 : n + 1 ≠ 0 := by positivity
  unfold xs ys x0 x1 x2 y1 y2 L0 H0 L1 H1 hc0 hd0 tl hubPay coopPay defPay
  field_simp
  unfold Q R
  ring

private theorem mix_eq {n e b c : ℝ} (hn : 1 ≤ n) (he : 0 ≤ e) (he1 : e ≤ 1) :
    (xs n e b c 0 + n * ys n e b c 1) / (n + 1) = (b * U n e - c * V n e) / den n e := by
  have h1 := (Q_pos hn he).ne'
  have h2 := (R_neg hn he1).ne
  have h3 : n ≠ 0 := by positivity
  have h4 : n + 1 ≠ 0 := by positivity
  have h7 : den n e = 2 * (n + 1) ^ 2 * (-(R n e)) * Q n e := by
    unfold den Q R; ring
  rw [h7]
  unfold xs ys x0 x1 x2 y1 y2 U V
  field_simp
  unfold Q R
  ring

private theorem L0_pos {n e : ℝ} (hn : 1 ≤ n) (_he : 0 ≤ e) (he1 : e ≤ 1) : 0 < L0 n e := by
  have h : L0 n e = ((1 - e) * n + e) / ((n + 1) * n) := by unfold L0; field_simp
  rw [h]; apply div_pos _ (by positivity); nlinarith

private theorem H0_pos {n e : ℝ} (hn : 1 ≤ n) (he : 0 ≤ e) (_he1 : e ≤ 1) : 0 < H0 n e := by
  have h : H0 n e = ((1 - e) + e * n) / ((n + 1) * n) := by unfold H0; field_simp
  rw [h]; apply div_pos _ (by positivity); nlinarith

private theorem hc0_eq {n e : ℝ} (hn : 1 ≤ n) (he : 0 ≤ e) (i : ℝ) :
    (L0 n e + H0 n e) * hc0 n e i = L0 n e * hc0 n e (i + 1) + H0 n e * hd0 n e i := by
  have h1 := (Q_pos hn he).ne'
  unfold L0 H0 hc0 hd0
  field_simp
  ring

private theorem hd0_eq {n e : ℝ} (hn : 1 ≤ n) (he : 0 ≤ e) (i : ℝ) :
    (L0 n e + H0 n e) * hd0 n e (i + 1) = L0 n e * hd0 n e i + H0 n e * hc0 n e (i + 1) := by
  have h1 := (Q_pos hn he).ne'
  unfold L0 H0 hc0 hd0
  field_simp
  ring

private theorem hc0_end {n e : ℝ} (hn : 1 ≤ n) (he : 0 ≤ e) : hc0 n e n = 1 := by
  unfold hc0; rw [div_eq_one_iff_eq (Q_pos hn he).ne']; unfold Q; ring

/-! ### Main result -/

/-- The paper's slope: how fast one random cooperator's chance of taking over rises with selection strength. -/
noncomputable def slope (n e b c : ℝ) : ℝ := (b * U n e - c * V n e) / den n e

/-- **The slope formula, from the update rule.** For any solution of the first-step equations that is differentiable
at zero selection, one random cooperator's chance of taking over has derivative `(b U - c V) / den` there. -/
theorem slope_from_rule {n : ℕ} (hn : 1 ≤ n) {e b c : ℝ} (he : 0 ≤ e) (he1 : e ≤ 1) {hC hD : ℝ → ℕ → ℝ}
    (h : Fixation n e b c hC hD) (dC : ∀ i ≤ n, DifferentiableAt ℝ (fun w => hC w i) 0)
    (dD : ∀ i ≤ n, DifferentiableAt ℝ (fun w => hD w i) 0) :
    HasDerivAt (randomStart n hC hD) (slope n e b c) 0 := by
  have hn' : (1 : ℝ) ≤ n := by exact_mod_cast hn
  have n0 : (0 : ℝ) < n := by linarith
  have L := L0_pos hn' he he1
  have H := H0_pos hn' he he1
  -- neutral values
  have e1 := h.coop_hub.self_of_nhds
  have e2 := h.def_hub.self_of_nhds
  have neutral := unique L H (fun i => hC 0 i - hc0 n e i) (fun i => hD 0 i - hd0 n e i)
    (by show hC 0 n - hc0 n e n = 0; rw [h.all_coop, hc0_end hn' he, sub_self]) (by simp [h.all_def, hd0])
    (by
      intro i hi
      have a := e1 i hi
      have k : (0 : ℝ) < n - i := by have : (i : ℝ) < n := by exact_mod_cast hi
                                     linarith
      rw [leafStep_zero n0, hubStep_zero n0] at a
      have a' : (L0 n e + H0 n e) * hC 0 i = L0 n e * hC 0 (i + 1) + H0 n e * hD 0 i := by
        apply mul_left_cancel₀ k.ne'; linarith
      have b' := hc0_eq hn' he (i : ℝ)
      push_cast; linarith)
    (by
      intro i hi
      have a := e2 i hi
      have k : (0 : ℝ) < i + 1 := by positivity
      rw [leafStep_zero n0, hubStep_zero n0] at a
      have a' : (L0 n e + H0 n e) * hD 0 (i + 1) = L0 n e * hD 0 i + H0 n e * hC 0 (i + 1) := by
        apply mul_left_cancel₀ k.ne'; linarith
      have b' := hd0_eq hn' he (i : ℝ)
      push_cast; linarith)
  have nC : ∀ i ≤ n, hC 0 i = hc0 n e i := fun i hi => sub_eq_zero.1 (neutral.1 i hi)
  have nD : ∀ i ≤ n, hD 0 i = hd0 n e i := fun i hi => sub_eq_zero.1 (neutral.2 i hi)
  -- derivatives
  let x : ℕ → ℝ := fun i => deriv (fun w => hC w i) 0
  let y : ℕ → ℝ := fun i => deriv (fun w => hD w i) 0
  have hx : ∀ i ≤ n, HasDerivAt (fun w => hC w i) (x i) 0 := fun i hi => (dC i hi).hasDerivAt
  have hy : ∀ i ≤ n, HasDerivAt (fun w => hD w i) (y i) 0 := fun i hi => (dD i hi).hasDerivAt
  have sol := unique L H (fun i => x i - xs n e b c i) (fun i => y i - ys n e b c i)
    (by
      have : x n = 0 := by simp [x, h.all_coop]
      show x n - xs n e b c n = 0
      rw [this, xs_end hn' he he1, sub_self])
    (by
      have : y 0 = 0 := by simp [y, h.all_def]
      simp [this, ys])
    (by
      intro i hi
      have k : (0 : ℝ) < n - i := by have : (i : ℝ) < n := by exact_mod_cast hi
                                     linarith
      have dl := hasDerivAt_leafStep n0 e b c 1 i (n - i)
      have dh := hasDerivAt_hubStep n0 e b c 1 i (n - i) (defPay b 1)
      have lhs := (dl.fun_add dh).fun_mul (hx i hi.le)
      have rhs := (dl.fun_mul (hx (i + 1) hi)).fun_add (dh.fun_mul (hy i hi.le))
      have ev := h.coop_hub.mono fun w hw => hw i hi
      have a := (lhs.congr_of_eventuallyEq (Filter.EventuallyEq.symm ev)).unique rhs
      rw [leafStep_zero n0, hubStep_zero n0, nC i hi.le, nC (i + 1) hi, nD i hi.le] at a
      have b' := xs_eq (b := b) (c := c) hn' he he1 (i : ℝ)
      push_cast at a ⊢
      have a' : (L0 n e + H0 n e) * x i = L0 n e * x (i + 1) + H0 n e * y i +
          (L1 n e b c 1 i * (hc0 n e (i + 1) - hc0 n e i) - H1 n e b c 1 i (defPay b 1) * (hc0 n e i - hd0 n e i)) := by
        apply mul_left_cancel₀ k.ne'; linarith
      linarith)
    (by
      intro i hi
      have k : (0 : ℝ) < i + 1 := by positivity
      have dl := hasDerivAt_leafStep n0 e b c 0 (i + 1) (i + 1)
      have dh := hasDerivAt_hubStep n0 e b c 0 (i + 1) (i + 1) (coopPay b c 0)
      have lhs := (dl.fun_add dh).fun_mul (hy (i + 1) hi)
      have rhs := (dl.fun_mul (hy i hi.le)).fun_add (dh.fun_mul (hx (i + 1) hi))
      have ev := h.def_hub.mono fun w hw => hw i hi
      have a := (lhs.congr_of_eventuallyEq (Filter.EventuallyEq.symm ev)).unique rhs
      rw [leafStep_zero n0, hubStep_zero n0, nC (i + 1) hi, nD (i + 1) hi, nD i hi.le] at a
      have b' := ys_eq (b := b) (c := c) hn' he he1 (i : ℝ)
      push_cast at a ⊢
      have a' : (L0 n e + H0 n e) * y (i + 1) = L0 n e * y i + H0 n e * x (i + 1) +
          (H1 n e b c 0 (i + 1) (coopPay b c 0) * (hc0 n e (i + 1) - hd0 n e (i + 1)) -
            L1 n e b c 0 (i + 1) * (hd0 n e (i + 1) - hd0 n e i)) := by
        apply mul_left_cancel₀ k.ne'; linarith
      linarith)
  have x0' : x 0 = xs n e b c 0 := by simpa using sub_eq_zero.1 (sol.1 0 (Nat.zero_le n))
  have y1' : y 1 = ys n e b c 1 := by simpa using sub_eq_zero.1 (sol.2 1 hn)
  have d := ((hx 0 (Nat.zero_le n)).fun_add ((hy 1 hn).const_mul (n : ℝ))).div_const ((n : ℝ) + 1)
  rw [x0', y1', mix_eq hn' he he1] at d
  exact d

theorem den_pos {n e : ℝ} (hn : 1 ≤ n) (he : 0 ≤ e) (he1 : e ≤ 1) : 0 < den n e := by
  have h : 0 < n - e * (n - 1) := by nlinarith
  unfold den; positivity

/-- Selection never helps a random cooperator under pure death-Birth updating. -/
theorem pure_deathBirth {n b c : ℝ} (hn : 2 ≤ n) (hc : 0 < c) : slope n 0 b c < 0 := by
  apply div_neg_of_neg_of_pos _ (den_pos (by linarith) le_rfl zero_le_one)
  have : 0 < c * (4 * n ^ 2 * (n - 1)) := by have : 0 < n - 1 := by linarith
                                             positivity
  unfold U V; linarith

/-- Selection never helps a random cooperator under pure Birth-death updating. -/
theorem pure_birthDeath {n b c : ℝ} (hn : 2 ≤ n) (hb : 0 < b) (hc : 0 < c) : slope n 1 b c < 0 := by
  apply div_neg_of_neg_of_pos _ (den_pos (by linarith) zero_le_one le_rfl)
  have e : b * U n 1 - c * V n 1 =
      -(b * (n ^ 2 * ((n - 1) ^ 2 + 4)) + c * (n ^ 2 * (n + 1) * (n * (n - 1) + 2))) := by unfold U V; ring
  have : 0 < n - 1 := by linarith
  rw [e, neg_lt_zero]; positivity

/-- The cost polynomial is positive. -/
theorem V_pos {n e : ℝ} (hn : 2 ≤ n) (he : 0 ≤ e) (he1 : e ≤ 1) : 0 < V n e := by
  obtain ⟨m, rfl⟩ : ∃ m, n = m + 2 := ⟨n - 2, by ring⟩
  have hm : 0 ≤ m := by linarith
  have h1 : 0 ≤ 1 - e := by linarith
  have : V (m + 2) e = 4 * (m + 2) ^ 2 * (m + 1) + e * (
      (8 * m ^ 4 + 45 * m ^ 3 + 100 * m ^ 2 + 109 * m + 50) * (1 - e) ^ 2 +
      (2 * m ^ 5 + 21 * m ^ 4 + 84 * m ^ 3 + 166 * m ^ 2 + 174 * m + 81) * (e * (1 - e)) +
      (m ^ 5 + 10 * m ^ 4 + 37 * m ^ 3 + 68 * m ^ 2 + 68 * m + 32) * e ^ 2) := by unfold V; ring
  rw [this]; positivity

/-- Whatever the mix and the benefit, selection helps a random cooperator only if there are at least 6 leaves,
that is 7 individuals. -/
theorem at_least_seven {n : ℕ} (hn : 2 ≤ n) {e b c : ℝ} (he : 0 ≤ e) (he1 : e ≤ 1) (hb : 0 < b) (hc : 0 < c)
    (h : 0 < slope n e b c) : 7 ≤ n + 1 := by
  by_contra hlt
  have hn' : (2 : ℝ) ≤ n := by exact_mod_cast hn
  have num : 0 < b * U n e - c * V n e := (div_pos_iff_of_pos_right (den_pos (by linarith) he he1)).1 h
  have hV := mul_pos hc (V_pos hn' he he1)
  have hU : 0 < U n e := pos_of_mul_pos_right (by linarith : 0 < b * U n e) hb.le
  have : U n e ≤ 0 := by
    unfold U
    apply mul_nonpos_of_nonneg_of_nonpos (by positivity)
    have : n = 2 ∨ n = 3 ∨ n = 4 ∨ n = 5 := by omega
    rcases this with rfl | rfl | rfl | rfl <;> norm_num <;> linarith
  linarith

/-- The large-star threshold. With `t` Birth-death steps per `n` steps held fixed, selection helps a random cooperator
on every large enough star when `b / c > 2 t + 8 + 4 / t`, and hurts it when `b / c < 2 t + 8 + 4 / t`. -/
theorem large_star {t b c : ℝ} (ht : 0 < t) (hc : 0 < c) :
    (2 * t + 8 + 4 / t < b / c → ∀ᶠ n : ℕ in Filter.atTop, 0 < slope n (t / n) b c) ∧
    (b / c < 2 * t + 8 + 4 / t → ∀ᶠ n : ℕ in Filter.atTop, slope n (t / n) b c < 0) := by
  let G : ℝ → ℝ := fun x => b * (-6 * t ^ 2 * x ^ 3 + 8 * t ^ 2 * x ^ 2 - 2 * t ^ 2 * x + t * x ^ 2 - 6 * t * x + t) - c * (3 * t ^ 3 * x ^ 6 - 13 * t ^ 3 * x ^ 5 + 22 * t ^ 3 * x ^ 4 - 18 * t ^ 3 * x ^ 3 + 7 * t ^ 3 * x ^ 2 - t ^ 3 * x - 3 * t ^ 2 * x ^ 5 + 20 * t ^ 2 * x ^ 4 - 38 * t ^ 2 * x ^ 3 + 34 * t ^ 2 * x ^ 2 - 15 * t ^ 2 * x + 2 * t ^ 2 - 7 * t * x ^ 3 + 22 * t * x ^ 2 - 19 * t * x + 8 * t - 4 * x + 4)
  have G0 : G 0 = c * t * (b / c - (2 * t + 8 + 4 / t)) := by simp only [G]; field_simp; ring
  have lim : Filter.Tendsto (fun n : ℕ => G (1 / (n : ℝ))) Filter.atTop (nhds (G 0)) := by
    have : Continuous G := by fun_prop
    exact (this.tendsto 0).comp tendsto_one_div_atTop_nhds_zero_nat
  have ev : ∀ᶠ n : ℕ in Filter.atTop, 0 < den n (t / n) ∧ (0 : ℝ) < (n : ℝ) ^ 3 ∧
      b * U n (t / n) - c * V n (t / n) = (n : ℝ) ^ 3 * G (1 / n) := by
    filter_upwards [Filter.eventually_ge_atTop (max 1 ⌈t⌉₊)] with n hn
    have n1 : (1 : ℝ) ≤ n := by exact_mod_cast le_trans (le_max_left _ _) hn
    have nt : t ≤ n := le_trans (Nat.le_ceil t) (by exact_mod_cast le_trans (le_max_right _ _) hn)
    have n0 : (0 : ℝ) < n := by linarith
    refine ⟨den_pos n1 (by positivity) ((div_le_one n0).2 nt), by positivity, ?_⟩
    simp only [G, U, V]; field_simp; ring
  constructor <;> intro h
  · have : 0 < G 0 := by rw [G0]; exact mul_pos (mul_pos hc ht) (by linarith)
    filter_upwards [ev, lim.eventually (lt_mem_nhds this)] with n ⟨d, p, q⟩ g
    rw [slope, q]; exact div_pos (mul_pos p g) d
  · have : G 0 < 0 := by rw [G0]; exact mul_neg_of_pos_of_neg (mul_pos hc ht) (by linarith)
    filter_upwards [ev, lim.eventually (gt_mem_nhds this)] with n ⟨d, p, q⟩ g
    rw [slope, q]; exact div_neg_of_neg_of_pos (mul_neg_of_pos_of_neg p g) d

/-- The threshold is lowest at `t = √2`, where it is `8 + 4 √2`. -/
theorem lowest_threshold {t : ℝ} (ht : 0 < t) :
    8 + 4 * √2 ≤ 2 * t + 8 + 4 / t ∧ 2 * √2 + 8 + 4 / √2 = 8 + 4 * √2 := by
  have s : √2 * √2 = 2 := Real.mul_self_sqrt (by norm_num)
  have s0 : 0 < √2 := by positivity
  constructor
  · have : 2 * t + 8 + 4 / t - (8 + 4 * √2) = 2 * (t - √2) ^ 2 / t := by
      field_simp; nlinarith
    have : 0 ≤ 2 * (t - √2) ^ 2 / t := by positivity
    linarith
  · field_simp; nlinarith

end PaperTests.Outside.Star
