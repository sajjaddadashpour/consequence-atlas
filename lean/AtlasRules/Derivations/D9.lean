import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# d9: when does hydrogen stay stable as α changes?

Claim (README d9): with mₙ − mₚ = Q + E·(α/α₀), Q = 2.52 ± 0.294 MeV, E = −1.00 ± 0.157 MeV
(Borsanyi et al. 2015, imported), hydrogen is stable iff mₙ − mₚ > mₑ. The critical α is
2.01 × ours (0.01466), 1σ band 1.48–2.73 × ours.

**Inputs:** Q, E and their errors are imported; the errors are √(0.17² + 0.24²) and
√(0.07² + 0.14²) as `derive.py` combines them, so they enter as positive numbers whose squares are
0.0865 and 0.0245. mₑ = 938.272/1836.15267 MeV as in `derive.py`. **Checked:** the critical ratio
r = (Q − mₑ)/(−E) and its band, to the digits stated, and the stability rule's direction.
-/

namespace Atlas.Derivations.D9

def me : Rat := 938.272 / 1836.15267

/-- Hydrogen is stable iff mₙ − mₚ > mₑ; with E < 0 that is exactly α/α₀ < (Q − mₑ)/(−E). -/
theorem stable_iff (Q E x : Rat) (hE : E < 0) : me < Q + E * x ↔ x < (Q - me) / (-E) := by
  have hE' : 0 < -E := by grind
  rw [Rat.lt_div_iff hE']; grind

theorem central : 2.005 < (2.52 - me) / 1 ∧ (2.52 - me) / 1 < 2.015 ∧
    0.01465 < (2.52 - me) * (1 / 137.035999) ∧ (2.52 - me) * (1 / 137.035999) < 0.01467 := by
  decide +kernel

/-- Lower end of the band: Q − dQ over −(E − dE). -/
theorem band_low (dQ dE : Rat) (hq : 0 ≤ dQ) (he : 0 ≤ dE) (hq2 : dQ * dQ = 0.0865) (he2 : dE * dE = 0.0245) :
    1.475 < (2.52 - dQ - me) / (1 + dE) ∧ (2.52 - dQ - me) / (1 + dE) < 1.485 := by
  obtain ⟨q1, q2⟩ := root_between (a := 0.29410) (b := 0.29411) hq (by decide +kernel)
    (by rw [hq2]; decide +kernel) (by rw [hq2]; decide +kernel)
  obtain ⟨e1, e2⟩ := root_between (a := 0.15652) (b := 0.15653) he (by decide +kernel)
    (by rw [he2]; decide +kernel) (by rw [he2]; decide +kernel)
  have hm : (0.510998 : Rat) < me ∧ me < 0.510999 := by decide +kernel
  have hd : (0 : Rat) < 1 + dE := by grind
  rw [Rat.lt_div_iff hd, Rat.div_lt_iff hd]
  constructor <;> grind

/-- Upper end of the band: Q + dQ over −(E + dE). -/
theorem band_high (dQ dE : Rat) (hq : 0 ≤ dQ) (he : 0 ≤ dE) (hq2 : dQ * dQ = 0.0865) (he2 : dE * dE = 0.0245) :
    2.725 < (2.52 + dQ - me) / (1 - dE) ∧ (2.52 + dQ - me) / (1 - dE) < 2.735 := by
  obtain ⟨q1, q2⟩ := root_between (a := 0.29410) (b := 0.29411) hq (by decide +kernel)
    (by rw [hq2]; decide +kernel) (by rw [hq2]; decide +kernel)
  obtain ⟨e1, e2⟩ := root_between (a := 0.15652) (b := 0.15653) he (by decide +kernel)
    (by rw [he2]; decide +kernel) (by rw [he2]; decide +kernel)
  have hm : (0.510998 : Rat) < me ∧ me < 0.510999 := by decide +kernel
  have hd : (0 : Rat) < 1 - dE := by grind
  rw [Rat.lt_div_iff hd, Rat.div_lt_iff hd]
  constructor <;> grind

/-! ## The same result with its imported inputs named

`Inputs` is what the link takes from Borsanyi et al. 2015 (via derive.py's error combination):
Q = 2.52 MeV, E = −1.00 MeV, and the errors as the positive roots of 0.17² + 0.24² and
0.07² + 0.14². `limit_cited` takes them as one `Cites "borsanyi2015"` hypothesis, so the source
is part of the theorem's statement; mₑ stays a definition from derive.py. -/

def Inputs (Q E dQ dE : Rat) : Prop :=
  Q = 2.52 ∧ E = -1 ∧ 0 ≤ dQ ∧ dQ * dQ = 0.17 ^ 2 + 0.24 ^ 2 ∧ 0 ≤ dE ∧ dE * dE = 0.07 ^ 2 + 0.14 ^ 2

/-- The critical α/α₀ and its 1σ band, from the cited inputs: 2.01 (1.48 to 2.73) × ours. -/
theorem limit_cited (Q E dQ dE : Rat) (h : Atlas.Cites "borsanyi2015" (Inputs Q E dQ dE)) :
    (2.005 < (Q - me) / (-E) ∧ (Q - me) / (-E) < 2.015) ∧
    (1.475 < (Q - dQ - me) / (-(E - dE)) ∧ (Q - dQ - me) / (-(E - dE)) < 1.485) ∧
    (2.725 < (Q + dQ - me) / (-(E + dE)) ∧ (Q + dQ - me) / (-(E + dE)) < 2.735) := by
  obtain ⟨hQ, hE, hq, hq2, he, he2⟩ := h.holds
  subst hQ hE
  have q2 : dQ * dQ = 0.0865 := by rw [hq2]; decide +kernel
  have e2 : dE * dE = 0.0245 := by rw [he2]; decide +kernel
  have n1 : -(-1 : Rat) = 1 := by decide +kernel
  have n2 : -((-1 : Rat) - dE) = 1 + dE := by grind
  have n3 : -((-1 : Rat) + dE) = 1 - dE := by grind
  rw [n1, n2, n3]
  obtain ⟨c1, c2, -, -⟩ := central
  exact ⟨⟨c1, c2⟩, band_low dQ dE hq he q2 e2, band_high dQ dE hq he q2 e2⟩

end Atlas.Derivations.D9
