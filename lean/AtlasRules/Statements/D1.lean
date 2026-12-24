import AtlasRules.Derivations.Common

/-!
# Statements for d1: what each bound theorem needs and promises

The definitions the claims are stated in (moved here from `Derivations/D1.lean`, same names),
then one `Prop` per bound theorem, copied from that theorem's signature: the hypotheses
are what it needs (`Cites` hypotheses name the sources), the conclusion is what it promises,
and the doc comment is the link's `shows:` line. A reviewer reads this file; the Lean test
checks that each bound theorem's type is exactly its statement (up to binder names).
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

end Atlas.Derivations.D1

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.D1

open Atlas.Derivations.D1

/-- n = 3: for every L != 0, the only point where V' = 0 is r = L^2, and V'' > 0 there (a stable circular orbit). -/
def n3_stable : Prop :=
  ∀ (L : Rat) (hL : L ≠ 0), dV 3 L (L^2) = 0 ∧ 0 < d2V 3 L (L^2) ∧ ∀ r, 0 < r → dV 3 L r = 0 → r = L^2

/-- n = 4: for every L with L^2 != 2, V' is never zero, so there is no circular orbit. -/
def n4_no_extremum : Prop :=
  ∀ (L : Rat) (hL : L^2 ≠ 2), ∀ r, 0 < r → dV 4 L r ≠ 0

/-- n = 5: for every L != 0, the only point where V' = 0 is r = 3/L^2, and V'' < 0 there (a maximum, so unstable). -/
def n5_only_maximum : Prop :=
  ∀ (L : Rat) (hL : L ≠ 0), dV 5 L (3/L^2) = 0 ∧ d2V 5 L (3/L^2) = -(L^2)^5/81 ∧ ∀ r, 0 < r → dV 5 L r = 0 → r = 3/L^2

/-- n = 2: for L > 0, V' = 0 at r = L and V'' = 2/L^2 > 0 there. -/
def n2_stable : Prop :=
  ∀ (L : Rat) (hL : 0 < L), dV 2 L L = 0 ∧ d2V 2 L L = 2 / L^2

/-- n = 1, at L = 1 only: V' = 0 at r = 1 and V'' = 3 there. -/
def n1_stable : Prop :=
  dV 1 1 1 = 0 ∧ d2V 1 1 1 = 3

end Atlas.Statements.D1
