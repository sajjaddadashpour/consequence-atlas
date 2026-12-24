import AtlasRules.Statements.D2
import AtlasRules.Derivations.Common

/-!
# d2: hydrogen-like ground states in n = 3, 4, 5 space dimensions

Claim (README d2), from a finite-difference eigenvalue scan with a shrinking inner cutoff:
n = 3 converges to −1/4; n = 4 has no bound state at the critical 1/r² pull; n = 5 has no ground
state (collapse).

**What Lean checks here:**
* n = 3: u = r·e^(−r/2) solves −u'' − u/r = −u/4 exactly, so −1/4 is an eigenvalue.
  Assumed: the derivative of the exponential (e' = −e/2). Not checked: that it is the *lowest*
  eigenvalue (needs node counting).
* The scaling argument behind collapse: for a trial state squeezed by a factor t, the kinetic
  energy scales as t² and a −1/r^(n−2) potential as t^(n−2). Assumed: those two scalings (a change
  of variables in the integrals). Checked: for n = 3 the energy A t² − B t is bounded below by
  −B²/(4A); for n = 5, A t² − B t³ goes below every bound (no ground state); for n = 4 both scale
  as t², so the sign of A − B decides (the critical case).
* Not checked: the numbers in `derived.json` (−0.218 … −960,116). Approving a numerical
  eigenvalue needs verified numerics (interval arithmetic), which this checker does not have yet.
-/

namespace Atlas.Derivations.D2

/-- n = 3: given e' = −e/2 and e'' = e/4, u = r e has u' = e + r e', u'' = 2e' + r e'', and
−u'' − u/r = −u/4. -/
theorem n3_eigenfunction (r e e' e'' : Rat) (hr : r ≠ 0) (h1 : e' = -e / 2) (h2 : e'' = e / 4) :
    -(2 * e' + r * e'') - (r * e) / r = -(1/4) * (r * e) := by
  subst h1 h2; grind

/-- n = 3: the scaled energy is bounded below. -/
theorem n3_bounded (A B t : Rat) (hA : 0 < A) : -(B^2) / (4 * A) ≤ A * t^2 - B * t := by
  have h4 : 0 < 4 * A := by grind
  have hsq : 0 ≤ (2 * A * t - B)^2 := by
    rcases Rat.nonneg_total (2 * A * t - B) with h | h
    · exact Rat.pow_nonneg h
    · have := Rat.pow_nonneg (n := 2) h; grind
  have : (A * t^2 - B * t) - (-(B^2) / (4 * A)) = (2 * A * t - B)^2 / (4 * A) := by
    have : A ≠ 0 := by grind
    grind
  have : 0 ≤ (2 * A * t - B)^2 / (4 * A) := by
    rw [Rat.div_def]; exact Rat.mul_nonneg hsq (Rat.le_of_lt (Rat.inv_pos.mpr h4))
  grind

/-- n = 5: the scaled energy has no lower bound, so there is no ground state. -/
theorem n5_collapse (A B M : Rat) (hA : 0 < A) (hB : 0 < B) :
    ∃ t, 0 < t ∧ A * t^2 - B * t^3 < -M := by
  let m : Rat := if 0 ≤ M then M else -M
  have hm : 0 ≤ m ∧ M ≤ m := by
    by_cases h : 0 ≤ M <;> simp [m, h] <;> grind
  refine ⟨(A + m + 1) / B + 1, ?_, ?_⟩
  · have := div_pos' (show 0 < A + m + 1 by grind) hB; grind
  · have hq := div_pos' (show 0 < A + m + 1 by grind) hB
    have hBt : B * ((A + m + 1) / B + 1) = A + m + 1 + B := by
      have : B ≠ 0 := by grind
      grind
    generalize ht : (A + m + 1) / B + 1 = t at hBt
    have ht1 : 1 ≤ t := by grind
    have hneg : A - B * t ≤ -(m + 1) := by grind
    have ht2 : 1 ≤ t^2 := by
      have := Rat.mul_le_mul_of_nonneg_left ht1 (show 0 ≤ t by grind); grind
    have hf : A * t^2 - B * t^3 = t^2 * (A - B * t) := by grind
    have : t^2 * (A - B * t) ≤ 1 * (A - B * t) := by
      have := Rat.mul_le_mul_of_nonneg_right ht2 (show 0 ≤ -(A - B * t) by grind); grind
    grind

/-- n = 4: kinetic and potential scale alike, A t² − B t² = (A − B) t². -/
theorem n4_critical (A B t : Rat) : A * t^2 - B * t^2 = (A - B) * t^2 := by grind

end Atlas.Derivations.D2
