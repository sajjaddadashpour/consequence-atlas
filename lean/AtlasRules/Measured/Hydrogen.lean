import AtlasRules.Statements.Hydrogen
import AtlasRules.Interval
import AtlasRules.Derivations.D9

/-!
# d9 on intervals: hydrogen's stability band, computed

The card's rule is: PASS if hydrogen is stable for every (Q, E) in the 1σ box, FAIL if it is
unstable for every (Q, E) in it. `D9.band_low` and `D9.band_high` check two corners of that box.
Here the whole box is covered: the range is computed by `Formula.range` and proved sound.

**Borrowed:** the central values and errors, as one `Cites "borsanyi2015"` (`D9.Inputs`).
**Assumed, in the open:** Q and E lie within one standard error (`hQ`, `hE`); the linear scaling
in α that the card states; mₑ from `derive.py` (`D9.me`).
-/

namespace Atlas.Measured.Hydrogen

open Atlas Atlas.Derivations Atlas.Derivations.D9

/-- (Q − mₑ) / (0 − E), with Q as input 0 and E as input 1. -/
def limit : Formula := .div (.sub (.input 0) (.const me)) (.sub (.const 0) (.input 1))

/-- The 1σ box, with the irrational errors √0.0865 and √0.0245 rounded outward. -/
def box : List Interval := [.around 2.52 0.29411, .around (-1) 0.15653]

theorem in_box {Q₀ E₀ dQ dE Q E : Rat} (h : Cites "borsanyi2015" (Inputs Q₀ E₀ dQ dE))
    (hQ : Q ∈ Interval.around Q₀ dQ) (hE : E ∈ Interval.around E₀ dE) :
    Q ∈ Interval.around 2.52 0.29411 ∧ E ∈ Interval.around (-1) 0.15653 := by
  obtain ⟨rfl, rfl, hq, hq2, he, he2⟩ := h.holds
  have q := pos_of_sq_lt (x := dQ) (y := 0.29411) (by decide +kernel) (by rw [hq2]; decide +kernel)
  have e := pos_of_sq_lt (x := dE) (y := 0.15653) (by decide +kernel) (by rw [he2]; decide +kernel)
  exact ⟨(Interval.around_mono (Rat.le_of_lt q)).mem hQ, (Interval.around_mono (Rat.le_of_lt e)).mem hE⟩

/-- For every Q and E in the 1σ box, the critical α/α₀ lies between 1.482 and 2.731. -/
theorem limit_in_band {Q₀ E₀ dQ dE Q E : Rat} (h : Cites "borsanyi2015" (Inputs Q₀ E₀ dQ dE))
    (hQ : Q ∈ Interval.around Q₀ dQ) (hE : E ∈ Interval.around E₀ dE) :
    (Q - me) / (-E) ∈ (⟨1.482, 2.731⟩ : Interval) := by
  obtain ⟨q, e⟩ := in_box h hQ hE
  have hl : limit.LandsIn (ranges box) ⟨1.482, 2.731⟩ = true := by decide +kernel
  have hv := Formula.LandsIn.sound hl (inputs_mem_cons q (inputs_mem_cons e inputs_mem_nil))
  have : limit.value (inputs [Q, E]) = (Q - me) / (0 - E) := rfl
  rw [this] at hv
  have z : (0 : Rat) - E = -E := by grind
  rwa [z] at hv

/-- The card's verdict rule over the whole box, x = α/α₀: stable for every allowed Q and E when
x < 1.482, unstable for every allowed Q and E when x > 2.731. In between, the inputs do not decide. -/
theorem verdict (Q₀ E₀ dQ dE Q E : Rat) (h : Cites "borsanyi2015" (Inputs Q₀ E₀ dQ dE))
    (hQ : Q ∈ Interval.around Q₀ dQ) (hE : E ∈ Interval.around E₀ dE) (x : Rat) :
    (x < 1.482 → me < Q + E * x) ∧ (2.731 < x → ¬ me < Q + E * x) := by
  obtain ⟨-, e⟩ := in_box h hQ hE
  have neg : E < 0 := by
    have := e.2
    have k : (Interval.around (-1) 0.15653).hi < 0 := by decide +kernel
    grind
  obtain ⟨lo, hi⟩ := limit_in_band h hQ hE
  rw [stable_iff Q E x neg]
  constructor <;> intro hx <;> grind

end Atlas.Measured.Hydrogen
