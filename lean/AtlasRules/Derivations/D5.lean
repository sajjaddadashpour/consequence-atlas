import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# d5: where the periodic table ends (our universe)

Claim (README d5): L = min(relativistic limit, fission limit); ours: Z_Dirac = 137, Z_cr ≈ 169,
fission ≈ 134, so L = 134.

**Assumed (imported or assumed on the link):** Z_Dirac = ⌊1/α⌋, Z_cr = ⌊1.24/α⌋, the
liquid-drop fission rule Z²/A < 2·17.8(1+s)/(0.711·α/α₀) with the valley of stability
Z = A/2 − 0.2A²/(A+200), and α₀ = 1/137.035999. **Checked:** with those inputs the three limits
are exactly 137, 169 and 134, and L = 134. `derive.py` finds A(Z) by 60 float bisection steps;
here the fission test is decided exactly, through `fission_test_exact`.
-/

namespace Atlas.Derivations.D5

def α₀ : Rat := 1 / 137.035999

theorem z_dirac : (137 : Rat) ≤ 1 / α₀ ∧ 1 / α₀ < 138 := by decide +kernel
theorem z_cr : (169 : Rat) ≤ 1.24 / α₀ ∧ 1.24 / α₀ < 170 := by decide +kernel

/-- Valley of stability: Z as a function of A. -/
def f (A : Rat) : Rat := A / 2 - 0.2 * A^2 / (A + 200)

theorem f_diff (x y : Rat) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    f y - f x = (y - x) * (3*x*y + 600*(x + y) + 200000) / (10 * ((x + 200) * (y + 200))) := by
  have : x + 200 ≠ 0 := by grind
  have : y + 200 ≠ 0 := by grind
  simp only [f]; grind

theorem f_strictMono {x y : Rat} (hx : 0 ≤ x) (hxy : x < y) : f x < f y := by
  have hy : 0 ≤ y := by grind
  have h := f_diff x y hx hy
  have hnum : 0 < (y - x) * (3*x*y + 600*(x + y) + 200000) := by
    apply Rat.mul_pos (by grind)
    have : 0 ≤ x * y := Rat.mul_nonneg hx hy
    grind
  have hden : 0 < 10 * ((x + 200) * (y + 200)) :=
    Rat.mul_pos (by decide) (Rat.mul_pos (by grind) (by grind))
  have := div_pos' hnum hden
  grind

/-- Critical Z²/A for fission at dials (α, s). -/
def crit (α s : Rat) : Rat := 2 * 17.8 * (1 + s) / (0.711 * α / α₀)

/-- The exact form of derive.py's test `Z²/A(Z) < crit`, where A(Z) solves f(A) = Z. -/
def fissionOk (Z c : Rat) : Bool := decide (f (Z^2 / c) < Z)

theorem fission_test_exact {Z A c : Rat} (hA : 0 < A) (hc : 0 < c) (hZ : f A = Z) :
    Z^2 / A < c ↔ f (Z^2 / c) < Z := by
  have hZ2 : 0 ≤ Z^2 / c := by
    have : 0 ≤ Z^2 := by
      rcases Rat.nonneg_total Z with h | h
      · exact Rat.pow_nonneg h
      · have := Rat.pow_nonneg (n := 2) h; grind
    rw [Rat.div_def]; exact Rat.mul_nonneg this (Rat.le_of_lt (Rat.inv_pos.mpr hc))
  constructor
  · intro h
    have h1 : Z^2 / c < A := by
      rw [Rat.div_lt_iff hA] at h
      rw [Rat.div_lt_iff hc]; grind
    have := f_strictMono hZ2 h1; rw [hZ] at this; exact this
  · intro h
    have h1 : Z^2 / c < A := by
      by_cases hlt : Z^2 / c < A
      · exact hlt
      · rcases (show A < Z^2 / c ∨ A = Z^2 / c by grind) with h2 | h2
        · have := f_strictMono (Rat.le_of_lt hA) h2; grind
        · rw [← h2] at h; grind
    rw [Rat.div_lt_iff hc] at h1
    rw [Rat.div_lt_iff hA]; grind

/-- derive.py's loop: every Z from 1 to 134 passes the fission test at our dials, and 135 fails,
so Z_fis = 134. -/
theorem z_fis_ours :
    ((List.range' 1 134).all fun z => fissionOk z (crit α₀ 0)) = true ∧
    fissionOk 135 (crit α₀ 0) = false := by
  decide +kernel

/-- The end of our table: min(Z_cr, Z_fis) = 134 (and min(Z_Dirac, Z_fis) = 134 too). -/
theorem table_length_ours : min 169 134 = (134 : Nat) ∧ min 137 134 = (134 : Nat) := by decide


/-! ## The same limits with their imported inputs named

Z_cr ≈ 1.24/α is Zeldovich & Popov 1972's finite-nucleus limit; the fission rule's form is Bohr &
Wheeler 1939's, and its coefficients a_s = 17.8 MeV and a_c = 0.711 MeV are the Rohlf 1994 fit.
The valley of stability `f` stays a definition from derive.py. -/

theorem z_cr_cited (c : Rat) (hc : Atlas.Cites "zeldovich-popov1972" (c = 1.24)) :
    (169 : Rat) ≤ c / α₀ ∧ c / α₀ < 170 := by
  rw [hc.holds]; exact z_cr

theorem z_fis_cited (R : Rat → Rat → Rat → Rat → Rat) (aS aC : Rat)
    (hR : Atlas.Cites "bohr-wheeler1939" (∀ s' c' α s, R s' c' α s = 2 * s' * (1 + s) / (c' * α / α₀)))
    (hK : Atlas.Cites "rohlf1994" (aS = 17.8 ∧ aC = 0.711)) :
    ((List.range' 1 134).all fun z => fissionOk z (R aS aC α₀ 0)) = true ∧
    fissionOk 135 (R aS aC α₀ 0) = false := by
  obtain ⟨hs, hc⟩ := hK.holds
  rw [hR.holds, hs, hc]; exact z_fis_ours

end Atlas.Derivations.D5
