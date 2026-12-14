import AtlasRules.Derivations.Common

/-!
# d1: orbit stability against the number of space dimensions n

`atlas/derivations/derive.py` (D1) scans the effective potential
`V(r) = L²/(2r²) + φₙ(r)`, with `φ = r` (n = 1), `ln r` (n = 2), `−r^(2−n)` (n ≥ 3), on a grid
and reports: a minimum (a stable circular orbit) for n = 1, 2, 3; no extremum for n = 4; only a
maximum, near r = 3, for n = 5 (with L = 1).

Here the same result is proved exactly, for every angular momentum L ≠ 0, not only L = 1.

**Assumed (standard calculus, not checked here):** the derivative formulas below, i.e.
`d/dr r^k = k r^(k−1)` and `d/dr ln r = 1/r`, and the second-derivative test
(`V' = 0`, `V'' > 0` is a minimum; `V'' < 0` a maximum). With Mathlib both would be proved, not
assumed. Everything else (where `V' = 0`, how many such points, the sign of `V''` there) is
checked by Lean.
-/

namespace Atlas.Derivations.D1

/-- `V'(r)` and `V''(r)` for each n, written out by the standard rules. -/
def dV : Nat → Rat → Rat → Rat
  | 1, L, r => -L^2/r^3 + 1
  | 2, L, r => -L^2/r^3 + 1/r
  | 3, L, r => -L^2/r^3 + 1/r^2
  | 4, L, r => -L^2/r^3 + 2/r^3
  | 5, L, r => -L^2/r^3 + 3/r^4
  | _, _, _ => 0

def d2V : Nat → Rat → Rat → Rat
  | 1, L, r => 3*L^2/r^4
  | 2, L, r => 3*L^2/r^4 - 1/r^2
  | 3, L, r => 3*L^2/r^4 - 2/r^3
  | 4, L, r => 3*L^2/r^4 - 6/r^4
  | 5, L, r => 3*L^2/r^4 - 12/r^5
  | _, _, _ => 0

theorem n3_identity (L r : Rat) (hr : r ≠ 0) : dV 3 L r = (r - L^2) / r^3 := by
  simp only [dV]; grind

/-- n = 3: the only critical point is r = L², and it is a minimum (a stable circular orbit). -/
theorem n3_stable (L : Rat) (hL : L ≠ 0) :
    dV 3 L (L^2) = 0 ∧ 0 < d2V 3 L (L^2) ∧ ∀ r, 0 < r → dV 3 L r = 0 → r = L^2 := by
  have hL2 : L^2 ≠ 0 := by grind
  refine ⟨?_, ?_, ?_⟩
  · rw [n3_identity _ _ hL2]; grind
  · have h : d2V 3 L (L^2) = 1 / (L^2)^3 := by simp only [d2V]; grind
    rw [h]
    exact div_pos' (by decide) (Rat.pow_pos (sq_pos' hL))
  · intro r hr h
    have hr0 : r ≠ 0 := by grind
    rw [n3_identity _ _ hr0] at h
    have hr3 : r^3 ≠ 0 := by grind
    grind

/-- n = 4 (L² ≠ 2, so in particular L = 1): `V'` is never zero, so there is no circular orbit. -/
theorem n4_no_extremum (L : Rat) (hL : L^2 ≠ 2) : ∀ r, 0 < r → dV 4 L r ≠ 0 := by
  intro r hr h
  have hr0 : r ≠ 0 := by grind
  have hid : dV 4 L r = (2 - L^2) / r^3 := by simp only [dV]; grind
  rw [hid] at h
  have hr3 : r^3 ≠ 0 := by grind
  grind

theorem n5_identity (L r : Rat) (hr : r ≠ 0) : dV 5 L r = (3 - L^2 * r) / r^4 := by
  simp only [dV]; grind

/-- n = 5: the only critical point is r = 3/L², and it is a maximum (with L = 1, r = 3, as the
grid found: 2.99999). -/
theorem n5_only_maximum (L : Rat) (hL : L ≠ 0) :
    dV 5 L (3/L^2) = 0 ∧ d2V 5 L (3/L^2) = -(L^2)^5/81 ∧
    ∀ r, 0 < r → dV 5 L r = 0 → r = 3/L^2 := by
  have hL2 : L^2 ≠ 0 := by grind
  have h3 : (3:Rat)/L^2 ≠ 0 := by grind
  refine ⟨?_, ?_, ?_⟩
  · rw [n5_identity _ _ h3]; grind
  · simp only [d2V]; grind
  · intro r hr h
    have hr0 : r ≠ 0 := by grind
    rw [n5_identity _ _ hr0] at h
    have hr4 : r^4 ≠ 0 := by grind
    grind

theorem n5_maximum_is_maximum (L : Rat) (hL : L ≠ 0) : d2V 5 L (3/L^2) < 0 := by
  rw [(n5_only_maximum L hL).2.1]
  have : 0 < (L^2)^5 := Rat.pow_pos (sq_pos' hL)
  grind

/-- n = 2 (logarithmic potential): the critical point r = |L| (here r = L for L > 0) is a minimum. -/
theorem n2_stable (L : Rat) (hL : 0 < L) : dV 2 L L = 0 ∧ d2V 2 L L = 2 / L^2 := by
  have : L ≠ 0 := by grind
  constructor <;> (simp only [dV, d2V]; grind)

/-- n = 1 with L = 1, as derive.py runs it: the critical point r = 1 is a minimum. -/
theorem n1_stable : dV 1 1 1 = 0 ∧ d2V 1 1 1 = 3 := by
  constructor <;> (simp only [dV, d2V]; decide +kernel)

end Atlas.Derivations.D1
