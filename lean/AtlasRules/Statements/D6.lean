import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# Statements for d6: what each bound theorem needs and promises

The definitions the claims are stated in (moved here from `Derivations/D6.lean`, same names),
then one `Prop` per bound theorem, copied from that theorem's signature: the hypotheses
are what it needs (`Cites` hypotheses name the sources), the conclusion is what it promises,
and the doc comment is the link's `shows:` line. A reviewer reads this file; the Lean test
checks that each bound theorem's type is exactly its statement (up to binder names).
-/

namespace Atlas.Derivations.D6

def β₀ : Rat := 1 / 1836.15267

end Atlas.Derivations.D6

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.D6

open Atlas.Derivations.D6

/-- With Barnes 2012's condition beta >= alpha^2/k, k = 100 cited, and beta at ours: alpha_max = sqrt(k beta) is between 0.2333 and 0.2334. -/
def barnes_cited : Prop :=
  ∀ (k x : Rat) (hk : Atlas.Cites "barnes2012" (k = 100)) (hx : 0 ≤ x) (h : x * x = β₀ * k), 0.2333 < x ∧ x < 0.2334

/-- With Tegmark 1998's k = 200 cited: alpha_max = sqrt(k beta) is between 0.3300 and 0.3301. -/
def tegmark_cited : Prop :=
  ∀ (k x : Rat) (hk : Atlas.Cites "tegmark1998" (k = 200)) (hx : 0 ≤ x) (h : x * x = β₀ * k), 0.3300 < x ∧ x < 0.3301

/-- With Adams 2019's k = 10^(8/3) cited (the positive k with k^3 = 10^8): alpha_max = sqrt(k beta) is between 0.5027 and 0.5029. -/
def adams_cited : Prop :=
  ∀ (k x : Rat) (hk : Atlas.Cites "adams2019" (0 ≤ k ∧ k^3 = 10^8)) (hx : 0 ≤ x) (h : x * x = β₀ * k), 0.5027 < x ∧ x < 0.5029

/-- alpha^2 beta >= 2.62e-12 needs alpha above 6.935e-5 to 6.937e-5. The constant 2.62e-12 is taken from derive.d6; the link does not name the paper it comes from. -/
def coulomb : Prop :=
  ∀ (x : Rat) (hx : 0 ≤ x) (h : x * x = 2.62e-12 / β₀), 6.935e-5 < x ∧ x < 6.937e-5

/-- alpha^2 beta >= b, with b = 2.62e-12 cited to Adams 2019 eq. (24), needs alpha above 6.935e-5 to 6.937e-5. -/
def coulomb_cited : Prop :=
  ∀ (b x : Rat) (hb : Atlas.Cites "adams2019" (b = 2.62e-12)) (hx : 0 ≤ x) (h : x * x = b / β₀), 6.935e-5 < x ∧ x < 6.937e-5

end Atlas.Statements.D6
