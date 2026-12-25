import AtlasRules.Statements.D6
import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# d6: the stellar mass window

Claim (README d6): with β fixed at ours, the window closes at α > 0.233 (Barnes 2012),
0.330 (Tegmark 1998), 0.503 (Adams 2019); the Coulomb-barrier condition α²β ≥ 2.62e-12 needs
α > 6.94e-5.

**Imported:** each paper's condition β ≥ k·α², i.e. α_max = √(β/k), with k = 1/100, 1/200 and
10^(−8/3), and the barrier constant 2.62e-12. **Checked:** the four numbers, to the digits stated.
Square roots and 10^(8/3) enter as positive numbers with the stated square or cube.
-/

namespace Atlas.Derivations.D6

theorem barnes (x : Rat) (hx : 0 ≤ x) (h : x * x = β₀ * 100) : 0.2333 < x ∧ x < 0.2334 :=
  root_between hx (by decide +kernel) (by rw [h]; decide +kernel) (by rw [h]; decide +kernel)

theorem tegmark (x : Rat) (hx : 0 ≤ x) (h : x * x = β₀ * 200) : 0.3300 < x ∧ x < 0.3301 :=
  root_between hx (by decide +kernel) (by rw [h]; decide +kernel) (by rw [h]; decide +kernel)

theorem cube_bounds {y a b : Rat} (hy : 0 ≤ y) (_ha : 0 ≤ a) (hlo : a^3 < y^3) (hhi : y^3 < b^3)
    (hb : 0 ≤ b) : a < y ∧ y < b := by
  have mono : ∀ u v : Rat, 0 ≤ u → u ≤ v → u^3 ≤ v^3 := by
    intro u v hu huv
    have hv : 0 ≤ v := by grind
    have h1 := Rat.mul_le_mul_of_nonneg_right huv hu
    have h2 := Rat.mul_le_mul_of_nonneg_left huv hv
    have h3 : u * u ≤ v * v := by grind
    have h4 := Rat.mul_le_mul_of_nonneg_right h3 hu
    have h5 := Rat.mul_le_mul_of_nonneg_left huv (Rat.mul_nonneg hv hv)
    grind
  constructor
  · by_cases h : a < y
    · exact h
    · have := mono y a hy (by grind); grind
  · by_cases h : y < b
    · exact h
    · have := mono b y hb (by grind); grind

/-- Adams 2019: k = 10^(−8/3); y = 10^(8/3) is the positive number with y³ = 10⁸. -/
theorem adams (y x : Rat) (hy : 0 ≤ y) (hy3 : y^3 = 10^8) (hx : 0 ≤ x) (h : x * x = β₀ * y) :
    0.5027 < x ∧ x < 0.5029 := by
  obtain ⟨y1, y2⟩ := cube_bounds (a := 464.15) (b := 464.16) hy (by decide +kernel)
    (by rw [hy3]; decide +kernel) (by rw [hy3]; decide +kernel) (by decide +kernel)
  have hb : (0 : Rat) < β₀ := by decide +kernel
  have l := Rat.mul_lt_mul_of_pos_left y1 hb
  have u := Rat.mul_lt_mul_of_pos_left y2 hb
  have k : (0.5027 : Rat) * 0.5027 < β₀ * 464.15 ∧ β₀ * 464.16 < 0.5029 * 0.5029 := by decide +kernel
  exact root_between hx (by decide +kernel) (by grind) (by grind)

theorem coulomb (x : Rat) (hx : 0 ≤ x) (h : x * x = 2.62e-12 / β₀) : 6.935e-5 < x ∧ x < 6.937e-5 :=
  root_between hx (by decide +kernel) (by rw [h]; decide +kernel) (by rw [h]; decide +kernel)


/-! ## The same limits with each paper's condition named

Each paper's condition is β ≥ α²/k; its k enters as a `Cites` hypothesis. β₀ (the electron-proton
mass ratio) stays a definition from derive.py. -/

theorem barnes_cited (k x : Rat) (hk : Atlas.Cites "barnes2012" (k = 100)) (hx : 0 ≤ x)
    (h : x * x = β₀ * k) : 0.2333 < x ∧ x < 0.2334 := by
  rw [hk.holds] at h; exact barnes x hx h

theorem tegmark_cited (k x : Rat) (hk : Atlas.Cites "tegmark1998" (k = 200)) (hx : 0 ≤ x)
    (h : x * x = β₀ * k) : 0.3300 < x ∧ x < 0.3301 := by
  rw [hk.holds] at h; exact tegmark x hx h

/-- Adams 2019: k = 10^(8/3), the positive number whose cube is 10⁸. -/
theorem adams_cited (k x : Rat) (hk : Atlas.Cites "adams2019" (0 ≤ k ∧ k^3 = 10^8)) (hx : 0 ≤ x)
    (h : x * x = β₀ * k) : 0.5027 < x ∧ x < 0.5029 :=
  adams k x hk.holds.1 hk.holds.2 hx h

/-- The Coulomb-barrier floor α²β ≥ b, with b = 2.62e-12 cited to Adams 2019 eq. (24). -/
theorem coulomb_cited (b x : Rat) (hb : Atlas.Cites "adams2019" (b = 2.62e-12)) (hx : 0 ≤ x)
    (h : x * x = b / β₀) : 6.935e-5 < x ∧ x < 6.937e-5 := by
  rw [hb.holds] at h; exact coulomb x hx h

end Atlas.Derivations.D6
