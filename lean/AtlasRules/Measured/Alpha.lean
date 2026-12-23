import AtlasRules.Cites
import AtlasRules.Interval

/-!
# The measured fine-structure constant, and formulas that miss it

Each measurement enters as `Cites src (v = … ∧ u = …)`: the value and the standard uncertainty the
source reports. "Formula F is outside `around v (k * u)`" then rests on those two numbers alone,
with no assumption about how likely the true value is to be within k standard uncertainties.

π enters as a number between 3.14159265 and 3.14159266 (a hypothesis, as in d11).
-/

namespace Atlas.Measured.Alpha

open Atlas

/-- CODATA 2022: 1/α = 137.035999177(21). -/
abbrev Codata (v u : Rat) : Prop := v = 137.035999177 ∧ u = 0.000000021
/-- Cesium recoil, Parker et al. 2018: 137.035999046(27). -/
abbrev Cesium (v u : Rat) : Prop := v = 137.035999046 ∧ u = 0.000000027
/-- Rubidium recoil, Morel et al. 2020: 137.035999206(11). -/
abbrev Rubidium (v u : Rat) : Prop := v = 137.035999206 ∧ u = 0.000000011
/-- Electron magnetic moment, Fan et al. 2023: 137.035999166(15). -/
abbrev Electron (v u : Rat) : Prop := v = 137.035999166 ∧ u = 0.000000015

/-! ## d5's Z_Dirac from the measurement -/

/-- If 1/α lies within a million standard uncertainties of CODATA 2022, then Z_Dirac = ⌊1/α⌋ = 137.
d5's `z_dirac` checks the same for one rounded value; here it holds across the measured range. -/
theorem z_dirac {v u ia : Rat} (h : Cites "codata2022" (Codata v u))
    (hia : ia ∈ Interval.around v (1000000 * u)) : ia.floor = 137 := by
  obtain ⟨rfl, rfl⟩ := h.holds
  have k : (Interval.around 137.035999177 (1000000 * 0.000000021)).Inside ⟨137, 137.9⟩ := by decide +kernel
  obtain ⟨a, b⟩ := k.mem hia
  have lo : (137 : Int) ≤ ia.floor := Rat.le_floor_iff.mpr a
  have hi : ia.floor < (138 : Int) := Rat.floor_lt_iff.mpr (by
    have : (137.9 : Rat) < ((138 : Int) : Rat) := by decide +kernel
    grind)
  omega

/-! ## Named formulas for 1/α -/

/-- Eddington's 136 and 137 are both more than a million standard uncertainties away. -/
theorem eddington_outside {v u : Rat} (h : Cites "codata2022" (Codata v u)) :
    136 ∉ Interval.around v (1000000 * u) ∧ 137 ∉ Interval.around v (1000000 * u) := by
  obtain ⟨rfl, rfl⟩ := h.holds
  decide +kernel

def piRange : Interval := ⟨3.14159265, 3.14159266⟩

/-- The fourth power of Wyler's 1/α = (8π⁴/9)·(1920/π⁵)^(1/4), with π as input 0. -/
def wyler4 : Formula :=
  .mul (.pow (.div (.mul (.const 8) (.pow (.input 0) 4)) (.const 9)) 4)
    (.div (.const 1920) (.pow (.input 0) 5))

theorem lt_of_pow4_lt {a b : Rat} (hb : 0 ≤ b) (h : a ^ 4 < b ^ 4) : a < b := by
  by_cases hab : a < b
  · exact hab
  · have hba : b ≤ a := by grind
    have ha : 0 ≤ a := by grind
    have sq : b * b ≤ a * a := by
      have p := Rat.mul_le_mul_of_nonneg_right hba hb
      have q := Rat.mul_le_mul_of_nonneg_left hba ha
      grind
    have p := Rat.mul_le_mul_of_nonneg_right sq (Rat.mul_nonneg hb hb)
    have q := Rat.mul_le_mul_of_nonneg_left sq (Rat.mul_nonneg ha ha)
    grind

def wylerBand4 : Interval := ⟨137.036081 ^ 4, 137.036084 ^ 4⟩

/-- Wyler's value (1971), as the nonnegative w with w⁴ = (8π⁴/9)⁴·(1920/π⁵): 137.03608 to 137.03609. -/
theorem wyler_value {π w : Rat} (hπ : π ∈ piRange) (hw : 0 ≤ w)
    (h : w ^ 4 = (8 * π ^ 4 / 9) ^ 4 * (1920 / π ^ 5)) : 137.03608 < w ∧ w < 137.03609 := by
  have hl : wyler4.LandsIn (ranges [piRange]) wylerBand4 = true := by decide +kernel
  have hv := Formula.LandsIn.sound hl (inputs_mem_cons hπ inputs_mem_nil)
  have e : wyler4.value (inputs [π]) = (8 * π ^ 4 / 9) ^ 4 * (1920 / π ^ 5) := by
    simp only [wyler4, Formula.value, inputs, List.getD_cons_zero]
  rw [e, ← h] at hv
  have lo : (137.03608 : Rat) ^ 4 < wylerBand4.lo := by decide +kernel
  have hi : wylerBand4.hi < (137.03609 : Rat) ^ 4 := by decide +kernel
  exact ⟨lt_of_pow4_lt hw (Std.lt_of_lt_of_le lo hv.1),
    lt_of_pow4_lt (by decide +kernel) (Std.lt_of_le_of_lt hv.2 hi)⟩

/-- Wyler's value is more than 3,800 standard uncertainties from CODATA 2022. -/
theorem wyler_outside {v u π w : Rat} (h : Cites "codata2022" (Codata v u)) (hπ : π ∈ piRange)
    (hw : 0 ≤ w) (hw4 : w ^ 4 = (8 * π ^ 4 / 9) ^ 4 * (1920 / π ^ 5)) :
    w ∉ Interval.around v (3800 * u) := by
  obtain ⟨rfl, rfl⟩ := h.holds
  have a := (wyler_value hπ hw hw4).1
  have k : (Interval.around 137.035999177 (3800 * 0.000000021)).hi < 137.03608 := by decide +kernel
  intro hm
  have := hm.2
  grind

/-- 4π³ + π² + π, with π as input 0. -/
def piSum : Formula :=
  .add (.add (.mul (.const 4) (.pow (.input 0) 3)) (.pow (.input 0) 2)) (.input 0)

/-- 4π³ + π² + π is more than 14,000 standard uncertainties from CODATA 2022. -/
theorem pi_sum_outside {v u π : Rat} (h : Cites "codata2022" (Codata v u)) (hπ : π ∈ piRange) :
    4 * π ^ 3 + π ^ 2 + π ∉ Interval.around v (14000 * u) := by
  obtain ⟨rfl, rfl⟩ := h.holds
  have hl : piSum.LandsIn (ranges [piRange]) ⟨137.0363, 137.0364⟩ = true := by decide +kernel
  have hv := Formula.LandsIn.sound hl (inputs_mem_cons hπ inputs_mem_nil)
  have e : piSum.value (inputs [π]) = 4 * π ^ 3 + π ^ 2 + π := by
    simp only [piSum, Formula.value, inputs, List.getD_cons_zero]
  rw [e] at hv
  have k : (Interval.around 137.035999177 (14000 * 0.000000021)).Apart ⟨137.0363, 137.0364⟩ := by decide +kernel
  exact fun hm => k.no_common _ ⟨hm, hv⟩

/-! ## The bench's acceptance band (`c.alpha-value`) -/

/-- The band in `bench/ledger/particles.yaml`. `verify/tests/test_lean_rules.py` checks that the
two files hold the same numbers. -/
def benchBand : Interval := ⟨137.035998911, 137.035999282⟩

/-- The band is exactly the smallest range covering five standard uncertainties around CODATA 2022
and around each of the three most precise measurements. -/
theorem bench_band_from_sources {v₁ u₁ v₂ u₂ v₃ u₃ v₄ u₄ : Rat}
    (h₁ : Cites "codata2022" (Codata v₁ u₁)) (h₂ : Cites "parker2018-alpha-cesium" (Cesium v₂ u₂))
    (h₃ : Cites "morel2020-alpha-rubidium" (Rubidium v₃ u₃))
    (h₄ : Cites "fan2023-electron-moment" (Electron v₄ u₄)) :
    (((Interval.around v₁ (5 * u₁)).hull (.around v₂ (5 * u₂))).hull (.around v₃ (5 * u₃))).hull
      (.around v₄ (5 * u₄)) = benchBand := by
  obtain ⟨rfl, rfl⟩ := h₁.holds
  obtain ⟨rfl, rfl⟩ := h₂.holds
  obtain ⟨rfl, rfl⟩ := h₃.holds
  obtain ⟨rfl, rfl⟩ := h₄.holds
  decide +kernel

/-- The bench rejects Wyler's value, whatever π is within its bounds. -/
theorem wyler_fails_bench {π w : Rat} (hπ : π ∈ piRange) (hw : 0 ≤ w)
    (h : w ^ 4 = (8 * π ^ 4 / 9) ^ 4 * (1920 / π ^ 5)) : w ∉ benchBand := by
  have a := (wyler_value hπ hw h).1
  have k : benchBand.hi < 137.03608 := by decide +kernel
  intro hm
  have := hm.2
  grind

/-- The cesium and rubidium results conflict: no value is within four standard uncertainties of
both. This is why the band is a union rather than an overlap. -/
theorem cesium_rubidium_conflict {v₁ u₁ v₂ u₂ : Rat}
    (h₁ : Cites "parker2018-alpha-cesium" (Cesium v₁ u₁))
    (h₂ : Cites "morel2020-alpha-rubidium" (Rubidium v₂ u₂)) (x : Rat) :
    ¬ (x ∈ Interval.around v₁ (4 * u₁) ∧ x ∈ Interval.around v₂ (4 * u₂)) := by
  obtain ⟨rfl, rfl⟩ := h₁.holds
  obtain ⟨rfl, rfl⟩ := h₂.holds
  exact Interval.Apart.no_common (by decide +kernel) x

end Atlas.Measured.Alpha
