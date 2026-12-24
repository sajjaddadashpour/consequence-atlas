import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# Statements for d5: what each bound theorem needs and promises

The definitions the claims are stated in (moved here from `Derivations/D5.lean`, same names),
then one `Prop` per bound theorem, copied from that theorem's signature: the hypotheses
are what it needs (`Cites` hypotheses name the sources), the conclusion is what it promises,
and the doc comment is the link's `shows:` line. A reviewer reads this file; the Lean test
checks that each bound theorem's type is exactly its statement (up to binder names).
-/

namespace Atlas.Derivations.D5

def α₀ : Rat := 1 / 137.035999

/-- Valley of stability: Z as a function of A. -/
def f (A : Rat) : Rat := A / 2 - 0.2 * A^2 / (A + 200)

/-- Critical Z²/A for fission at dials (α, s). -/
def crit (α s : Rat) : Rat := 2 * 17.8 * (1 + s) / (0.711 * α / α₀)

/-- The exact form of derive.py's test `Z²/A(Z) < crit`, where A(Z) solves f(A) = Z. -/
def fissionOk (Z c : Rat) : Bool := decide (f (Z^2 / c) < Z)

end Atlas.Derivations.D5

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.D5

open Atlas.Derivations.D5

/-- 137 <= 1/alpha0 < 138 at our alpha. -/
def z_dirac : Prop :=
  (137 : Rat) ≤ 1 / α₀ ∧ 1 / α₀ < 138

/-- With Z_cr = c/alpha and c = 1.24 cited to Zeldovich & Popov 1972: 169 <= c/alpha0 < 170. -/
def z_cr_cited : Prop :=
  ∀ (c : Rat) (hc : Atlas.Cites "zeldovich-popov1972" (c = 1.24)), (169 : Rat) ≤ c / α₀ ∧ c / α₀ < 170

/-- With the fission rule Z^2/A < 2 a_s (1+s)/(a_c alpha/alpha0) cited to Bohr & Wheeler 1939 and a_s = 17.8, a_c = 0.711 MeV cited to Rohlf 1994: every Z from 1 to 134 passes at our dials and 135 fails. The valley-of-stability A(Z) is a definition from derive.py, not proved. -/
def z_fis_cited : Prop :=
  ∀ (R : Rat → Rat → Rat → Rat → Rat) (aS aC : Rat) (hR : Atlas.Cites "bohr-wheeler1939" (∀ s' c' α s, R s' c' α s = 2 * s' * (1 + s) / (c' * α / α₀))) (hK : Atlas.Cites "rohlf1994" (aS = 17.8 ∧ aC = 0.711)), ((List.range' 1 134).all fun z => fissionOk z (R aS aC α₀ 0)) = true ∧ fissionOk 135 (R aS aC α₀ 0) = false

/-- min(169, 134) = 134, on literals: it is not chained to the two theorems above, so 'the table ends at 134' is not one chained proof. -/
def table_length_ours : Prop :=
  min 169 134 = (134 : Nat) ∧ min 137 134 = (134 : Nat)

end Atlas.Statements.D5
