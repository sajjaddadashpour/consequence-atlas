import AtlasRules.Derivations.Common

/-!
# d7: Landauer's bound at 300 K

Claim (README d7): k_B T ln 2 at 300 K = 0.0179 eV per erased bit.

**Inputs:** k_B and e are exact SI values; ln 2 is not rational, so it enters as a number between
0.693147 and 0.693148 (the hypothesis; Mathlib would prove those bounds). **Checked:** the value
lies in [0.017915, 0.017925], so it is 0.0179 eV to the digits stated.
-/

namespace Atlas.Derivations.D7

def kB : Rat := 1380649 / 10^29
def e : Rat := 1602176634 / 10^28

theorem landauer_300K (ln2 : Rat) (hlo : 0.693147 < ln2) (hhi : ln2 < 0.693148) :
    0.017915 < kB * 300 * ln2 / e ∧ kB * 300 * ln2 / e < 0.017925 := by
  have he : (0 : Rat) < e := by decide +kernel
  have hk : kB * 300 * ln2 / e = (kB * 300 / e) * ln2 := by
    have : e ≠ 0 := by grind
    grind
  have hc : (0.025851 : Rat) < kB * 300 / e ∧ kB * 300 / e < 0.025853 := by decide +kernel
  rw [hk]
  obtain ⟨hc1, hc2⟩ := hc
  have h1 : (0.025851 : Rat) * 0.693147 < (kB * 300 / e) * ln2 := by
    have a := Rat.mul_lt_mul_of_pos_right hc1 (show (0 : Rat) < 0.693147 by decide +kernel)
    have b := Rat.mul_lt_mul_of_pos_left hlo (show (0 : Rat) < kB * 300 / e by grind)
    grind
  have h2 : (kB * 300 / e) * ln2 < (0.025853 : Rat) * 0.693148 := by
    have a := Rat.mul_lt_mul_of_pos_right hc2 (show (0 : Rat) < ln2 by grind)
    have b := Rat.mul_lt_mul_of_pos_left hhi (show (0 : Rat) < 0.025853 by decide +kernel)
    grind
  have l1 : (0.017915 : Rat) ≤ 0.025851 * 0.693147 := by decide +kernel
  have l2 : (0.025853 : Rat) * 0.693148 ≤ 0.017925 := by decide +kernel
  constructor <;> grind

end Atlas.Derivations.D7
