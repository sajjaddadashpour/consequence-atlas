/-!
# Measurements as intervals

`Interval` is a closed range of rationals. Each operation (add, neg, sub, mul, inv, div, pow) comes with
a soundness theorem: numbers inside the input ranges give a result inside the computed range.

`Formula` puts them together. `Formula.range` computes the range of a whole formula from the ranges
of its inputs, and **`Formula.range_sound`** proves that the formula's true value lies inside,
whatever the inputs are within their ranges. `range` answers `none`, never a wrong range, when a
formula divides by a range that contains zero.

**What a range means.** A paper reports a value v and a standard uncertainty u. That is what a
`Cites` hypothesis borrows from it. "The true value lies within k·u of v" is more than the paper
says (for a normal error it fails about 32% of the time at k = 1), so theorems here write it as a
separate hypothesis, `x ∈ around v (k * u)`, with k in plain sight. "This number is outside
`around v (k * u)`" needs no such hypothesis.
-/

namespace Atlas

/-- The closed range from `lo` to `hi`; empty if `hi < lo`. -/
structure Interval where
  lo : Rat
  hi : Rat
  deriving DecidableEq, Repr

namespace Interval

instance : Membership Rat Interval := ⟨fun I x => I.lo ≤ x ∧ x ≤ I.hi⟩

theorem mem_iff {I : Interval} {x : Rat} : x ∈ I ↔ I.lo ≤ x ∧ x ≤ I.hi := Iff.rfl

instance (x : Rat) (I : Interval) : Decidable (x ∈ I) := inferInstanceAs (Decidable (_ ∧ _))

/-- `v ± r`. -/
def around (v r : Rat) : Interval := ⟨v - r, v + r⟩

/-- A single exact number. -/
def exact (q : Rat) : Interval := ⟨q, q⟩

theorem mem_exact {x q : Rat} : x ∈ exact q ↔ x = q := by
  simp only [mem_iff, exact]; grind

/-- `I` lies inside `J`. -/
def Inside (I J : Interval) : Prop := J.lo ≤ I.lo ∧ I.hi ≤ J.hi

instance (I J : Interval) : Decidable (I.Inside J) := inferInstanceAs (Decidable (_ ∧ _))

theorem Inside.mem {I J : Interval} (h : I.Inside J) {x : Rat} (hx : x ∈ I) : x ∈ J := by
  obtain ⟨h1, h2⟩ := h
  rw [mem_iff] at *; grind

/-- A wider error bar still contains the value. -/
theorem around_mono {v r s : Rat} (h : r ≤ s) : (around v r).Inside (around v s) := by
  simp only [Inside, around]; grind

/-- The two ranges share no number: one ends before the other starts. -/
def Apart (I J : Interval) : Prop := I.hi < J.lo ∨ J.hi < I.lo

instance (I J : Interval) : Decidable (I.Apart J) := inferInstanceAs (Decidable (_ ∨ _))

/-- No value is in two ranges that are apart: the measurements conflict at these widths. -/
theorem Apart.no_common {I J : Interval} (h : I.Apart J) (x : Rat) : ¬ (x ∈ I ∧ x ∈ J) := by
  simp only [mem_iff]; unfold Apart at h; grind

/-- The smallest range that covers both. -/
def hull (I J : Interval) : Interval := ⟨min I.lo J.lo, max I.hi J.hi⟩

theorem mem_hull {I J : Interval} {x : Rat} (h : x ∈ I ∨ x ∈ J) : x ∈ hull I J := by
  simp only [mem_iff, hull] at *; grind

/-! ## Arithmetic, each operation proved sound -/

def add (I J : Interval) : Interval := ⟨I.lo + J.lo, I.hi + J.hi⟩
def neg (I : Interval) : Interval := ⟨-I.hi, -I.lo⟩
def sub (I J : Interval) : Interval := I.add J.neg

/-- The least and greatest of the four corner products. -/
def mul (I J : Interval) : Interval :=
  ⟨min (min (I.lo * J.lo) (I.lo * J.hi)) (min (I.hi * J.lo) (I.hi * J.hi)),
   max (max (I.lo * J.lo) (I.lo * J.hi)) (max (I.hi * J.lo) (I.hi * J.hi))⟩

/-- The range does not touch zero, so dividing by it is safe. -/
def NonZero (I : Interval) : Prop := 0 < I.lo ∨ I.hi < 0

instance (I : Interval) : Decidable I.NonZero := inferInstanceAs (Decidable (_ ∨ _))

/-- Reciprocal; meaningful only for a `NonZero` range, which `mem_inv` requires. -/
def inv (I : Interval) : Interval := ⟨I.hi⁻¹, I.lo⁻¹⟩
def div (I J : Interval) : Interval := I.mul J.inv

/-- Repeated multiplication. Sound for any range; wider than needed when the range straddles zero. -/
def pow (I : Interval) : Nat → Interval
  | 0 => exact 1
  | n + 1 => (I.pow n).mul I

variable {I J : Interval} {x y : Rat}

theorem mem_add (hx : x ∈ I) (hy : y ∈ J) : x + y ∈ I.add J := by
  simp only [mem_iff, add] at *; grind

theorem mem_neg (hx : x ∈ I) : -x ∈ I.neg := by
  simp only [mem_iff, neg] at *; grind

theorem mem_sub (hx : x ∈ I) (hy : y ∈ J) : x - y ∈ I.sub J := by
  rw [Rat.sub_eq_add_neg]; exact mem_add hx (mem_neg hy)

/-- For fixed `y`, `x * y` lies between its values at the two ends of `x`'s range. -/
theorem mul_between {a b : Rat} (h1 : a ≤ x) (h2 : x ≤ b) (y : Rat) :
    (a * y ≤ x * y ∧ x * y ≤ b * y) ∨ (b * y ≤ x * y ∧ x * y ≤ a * y) := by
  rcases Rat.nonneg_total y with hy | hy
  · exact .inl ⟨Rat.mul_le_mul_of_nonneg_right h1 hy, Rat.mul_le_mul_of_nonneg_right h2 hy⟩
  · have p := Rat.mul_le_mul_of_nonneg_right h1 hy
    have q := Rat.mul_le_mul_of_nonneg_right h2 hy
    right; constructor <;> grind

theorem mem_mul (hx : x ∈ I) (hy : y ∈ J) : x * y ∈ I.mul J := by
  obtain ⟨x1, x2⟩ := hx
  obtain ⟨y1, y2⟩ := hy
  have h := mul_between x1 x2 y
  have l := mul_between y1 y2 I.lo
  have r := mul_between y1 y2 I.hi
  rw [Rat.mul_comm J.lo, Rat.mul_comm y, Rat.mul_comm J.hi] at l r
  simp only [mem_iff, mul]
  generalize I.lo * J.lo = a at *
  generalize I.lo * J.hi = b at *
  generalize I.hi * J.lo = c at *
  generalize I.hi * J.hi = d at *
  generalize I.lo * y = p at *
  generalize I.hi * y = q at *
  generalize x * y = z at *
  grind

theorem inv_anti {a b : Rat} (ha : 0 < a) (hab : a ≤ b) : b⁻¹ ≤ a⁻¹ := by
  have hb : 0 < b := by grind
  have h := Rat.mul_le_mul_of_nonneg_right hab
    (Rat.le_of_lt (Rat.mul_pos (Rat.inv_pos.mpr ha) (Rat.inv_pos.mpr hb)))
  have e1 := Rat.mul_inv_cancel a (by grind)
  have e2 := Rat.mul_inv_cancel b (by grind)
  have l : a * (a⁻¹ * b⁻¹) = b⁻¹ := by rw [← Rat.mul_assoc, e1, Rat.one_mul]
  have r : b * (a⁻¹ * b⁻¹) = a⁻¹ := by rw [Rat.mul_comm a⁻¹, ← Rat.mul_assoc, e2, Rat.one_mul]
  rwa [l, r] at h

theorem mem_inv (h : I.NonZero) (hx : x ∈ I) : x⁻¹ ∈ I.inv := by
  obtain ⟨x1, x2⟩ := hx
  rcases h with h | h
  · exact ⟨inv_anti (by grind) x2, inv_anti h x1⟩
  · have a := inv_anti (a := -I.hi) (b := -x) (by grind) (by grind)
    have b := inv_anti (a := -x) (b := -I.lo) (by grind) (by grind)
    simp only [mem_iff, inv]
    constructor <;> grind

theorem mem_div (h : J.NonZero) (hx : x ∈ I) (hy : y ∈ J) : x / y ∈ I.div J := by
  rw [Rat.div_def]; exact mem_mul hx (mem_inv h hy)

theorem mem_pow (hx : x ∈ I) : ∀ n : Nat, x ^ n ∈ I.pow n
  | 0 => mem_exact.mpr (Rat.pow_zero x)
  | n + 1 => by rw [Rat.pow_succ]; exact mem_mul (mem_pow hx n) hx

end Interval

/-! ## Whole formulas -/

/-- An arithmetic formula in inputs numbered 0, 1, 2, … -/
inductive Formula where
  | input (i : Nat)
  | const (q : Rat)
  | add (f g : Formula)
  | sub (f g : Formula)
  | mul (f g : Formula)
  | div (f g : Formula)
  | pow (f : Formula) (n : Nat)

namespace Formula

/-- The formula's value when input `i` is `x i`. -/
def value (x : Nat → Rat) : Formula → Rat
  | input i => x i
  | const q => q
  | add f g => f.value x + g.value x
  | sub f g => f.value x - g.value x
  | mul f g => f.value x * g.value x
  | div f g => f.value x / g.value x
  | pow f n => f.value x ^ n

/-- The formula's range when input `i` lies in `X i`; `none` if a divisor's range contains zero. -/
def range (X : Nat → Interval) : Formula → Option Interval
  | input i => some (X i)
  | const q => some (.exact q)
  | add f g => do return (← f.range X).add (← g.range X)
  | sub f g => do return (← f.range X).sub (← g.range X)
  | mul f g => do return (← f.range X).mul (← g.range X)
  | div f g => do
      let J ← g.range X
      if J.NonZero then return (← f.range X).div J else none
  | pow f n => do return (← f.range X).pow n

/-- **Soundness.** With every input inside its range, the value is inside the computed range. -/
theorem range_sound {X : Nat → Interval} {x : Nat → Rat} (hx : ∀ i, x i ∈ X i) :
    ∀ (f : Formula) {R : Interval}, f.range X = some R → f.value x ∈ R := by
  intro f
  induction f with
  | input i => intro R h; simp only [range, Option.some.injEq] at h; subst h; exact hx i
  | const q => intro R h; simp only [range, Option.some.injEq] at h; subst h; exact Interval.mem_exact.mpr rfl
  | add f g hf hg | sub f g hf hg | mul f g hf hg =>
    intro R h
    simp only [range, Option.bind_eq_bind, Option.pure_def, Option.bind_eq_some_iff, Option.some.injEq] at h
    obtain ⟨I, hI, J, hJ, rfl⟩ := h
    first
      | exact Interval.mem_add (hf hI) (hg hJ)
      | exact Interval.mem_sub (hf hI) (hg hJ)
      | exact Interval.mem_mul (hf hI) (hg hJ)
  | pow f n hf =>
    intro R h
    simp only [range, Option.bind_eq_bind, Option.pure_def, Option.bind_eq_some_iff, Option.some.injEq] at h
    obtain ⟨I, hI, rfl⟩ := h
    exact Interval.mem_pow (hf hI) n
  | div f g hf hg =>
    intro R h
    simp only [range, Option.bind_eq_bind, Option.pure_def, Option.bind_eq_some_iff] at h
    obtain ⟨J, hJ, h⟩ := h
    split at h
    · rename_i hz
      simp only [Option.bind_eq_some_iff, Option.some.injEq] at h
      obtain ⟨I, hI, rfl⟩ := h
      exact Interval.mem_div hz (hf hI) (hg hJ)
    · cases h

/-- The formula has a range, and it lies inside `J`. Decidable, so Lean computes the answer. -/
def LandsIn (f : Formula) (X : Nat → Interval) (J : Interval) : Bool :=
  match f.range X with
  | some R => decide (R.Inside J)
  | none => false

/-- What a passing `LandsIn` check proves: every allowed choice of inputs lands in `J`. -/
theorem LandsIn.sound {f : Formula} {X : Nat → Interval} {J : Interval} (h : f.LandsIn X J = true)
    {x : Nat → Rat} (hx : ∀ i, x i ∈ X i) : f.value x ∈ J := by
  unfold LandsIn at h
  split at h
  · rename_i R hR
    exact (of_decide_eq_true h).mem (range_sound hx f hR)
  · cases h

/-- Dividing by a range that contains zero gives no range at all, so no claim can pass on it. -/
theorem div_across_zero : (div (const 1) (input 0)).range (fun _ => ⟨-1, 1⟩) = none := by decide +kernel

/-- `LandsIn` refuses a target that is too narrow: 1/x for x in [2, 4] is in [1/4, 1/2], not [0.3, 0.5]. -/
theorem too_narrow_refused :
    (div (const 1) (input 0)).LandsIn (fun _ => ⟨2, 4⟩) ⟨0.25, 0.5⟩ = true ∧
    (div (const 1) (input 0)).LandsIn (fun _ => ⟨2, 4⟩) ⟨0.3, 0.5⟩ = false := by decide +kernel

end Formula

/-- Inputs from a list; positions past its end are exactly zero. -/
def inputs (l : List Rat) (i : Nat) : Rat := l.getD i 0
def ranges (l : List Interval) (i : Nat) : Interval := l.getD i (.exact 0)

theorem inputs_mem_nil : ∀ i, inputs [] i ∈ ranges [] i := fun _ => Interval.mem_exact.mpr rfl

theorem inputs_mem_cons {x : Rat} {I : Interval} {l : List Rat} {L : List Interval}
    (h : x ∈ I) (hl : ∀ i, inputs l i ∈ ranges L i) : ∀ i, inputs (x :: l) i ∈ ranges (I :: L) i
  | 0 => h
  | i + 1 => hl i

end Atlas
