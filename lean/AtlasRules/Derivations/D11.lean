import AtlasRules.Derivations.Common

/-!
# d11: lifetime of a flat universe with a negative cosmological constant

Claim (README d11): a(t) ∝ sin^(2/3)((3/2) H_L t), so recollapse comes at t = (2π/3)/H_L.
With H0 = 67.4 km/s/Mpc, 1/H0 = 14.51 Gyr, 1/H_L,ours = 17.53 Gyr, t = 36.7 Gyr/√|x|;
t ≥ 13.787 Gyr gives x ≥ −7.09 and t ≥ 5 Gyr gives x ≥ −53.9.

**Assumed (standard calculus, not checked here):** the Friedmann solution and its recollapse time
(2π/3)/H_L. **Inputs:** 1 km/s/Mpc = 1/977.792 Gyr⁻¹, H0, Ω_Λ (imported); π enters as a number
between 3.14159 and 3.14160, and √0.685 as a positive number whose square is 0.685.
**Checked:** every number in the claim. The benchmarks need no square root at all: squaring
t = T/√|x| ≥ t_min gives |x| ≤ (T/t_min)², with T² = (2π/3)²·(1/H0)²/0.685.
-/

namespace Atlas.Derivations.D11

def invH0 : Rat := 977.792 / 67.4

theorem invH0_14_51 : 14.505 < invH0 ∧ invH0 < 14.515 := by decide +kernel

theorem invHL_17_53 (s : Rat) (hs : 0 ≤ s) (hs2 : s * s = 0.685) :
    17.525 < invH0 / s ∧ invH0 / s < 17.535 := by
  obtain ⟨s1, s2⟩ := root_between (a := 0.82764) (b := 0.82765) hs (by decide +kernel)
    (by rw [hs2]; decide +kernel) (by rw [hs2]; decide +kernel)
  have hpos : (0 : Rat) < s := by grind
  rw [Rat.lt_div_iff hpos, Rat.div_lt_iff hpos]
  have h1 : (14.5072 : Rat) < invH0 ∧ invH0 < 14.5073 := by decide +kernel
  constructor <;> grind

/-- (T / t_min)² with T = (2π/3)/H_L, written without the square root. -/
def xMax (π tmin : Rat) : Rat := (2 * π / 3)^2 * invH0^2 / 0.685 / tmin^2

theorem xMax_mono {p q tmin : Rat} (hp : 0 < p) (hpq : p < q) (ht : 0 < tmin) :
    xMax p tmin < xMax q tmin := by
  have hk : 0 < invH0^2 / 0.685 / tmin^2 :=
    div_pos' (div_pos' (by decide +kernel) (by decide +kernel)) (Rat.pow_pos ht)
  have hsq : (2 * p / 3)^2 < (2 * q / 3)^2 := by
    have a : 0 < 2 * p / 3 := by grind
    have b : 2 * p / 3 < 2 * q / 3 := by grind
    have c := Rat.mul_lt_mul_of_pos_left b a
    have d := Rat.mul_lt_mul_of_pos_right b (show 0 < 2 * q / 3 by grind)
    grind
  have := Rat.mul_lt_mul_of_pos_right hsq hk
  simp only [xMax]; grind

/-- Our observers (t ≥ 13.787 Gyr): x ≥ −7.09, and 5 Gyr: x ≥ −53.9. -/
theorem benchmarks (π : Rat) (hlo : 3.14159 < π) (hhi : π < 3.14160) :
    7.085 < xMax π 13.787 ∧ xMax π 13.787 < 7.095 ∧ 53.85 < xMax π 5 ∧ xMax π 5 < 53.95 := by
  have a := xMax_mono (tmin := 13.787) (by decide +kernel) hlo (by decide +kernel)
  have b := xMax_mono (tmin := 13.787) (by grind) hhi (by decide +kernel)
  have c := xMax_mono (tmin := 5) (by decide +kernel) hlo (by decide +kernel)
  have d := xMax_mono (tmin := 5) (by grind) hhi (by decide +kernel)
  have e : (7.085 : Rat) < xMax 3.14159 13.787 ∧ xMax 3.14160 13.787 < 7.095 ∧
      (53.85 : Rat) < xMax 3.14159 5 ∧ xMax 3.14160 5 < 53.95 := by decide +kernel
  grind

end Atlas.Derivations.D11
