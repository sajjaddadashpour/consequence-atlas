import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# Statements for d9: what each bound theorem needs and promises

The definitions the claims are stated in (moved here from `Derivations/D9.lean`, same names),
then one `Prop` per bound theorem, copied from that theorem's signature: the hypotheses
are what it needs (`Cites` hypotheses name the sources), the conclusion is what it promises,
and the doc comment is the link's `shows:` line. A reviewer reads this file; the Lean test
checks that each bound theorem's type is exactly its statement (up to binder names).
-/

namespace Atlas.Derivations.D9

def me : Rat := 938.272 / 1836.15267

def Inputs (Q E dQ dE : Rat) : Prop :=
  Q = 2.52 ∧ E = -1 ∧ 0 ≤ dQ ∧ dQ * dQ = 0.17 ^ 2 + 0.24 ^ 2 ∧ 0 ≤ dE ∧ dE * dE = 0.07 ^ 2 + 0.14 ^ 2

end Atlas.Derivations.D9

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.D9

open Atlas.Derivations.D9

/-- With E < 0: hydrogen is stable (m_e < Q + E x) exactly when x = alpha/alpha0 < (Q - m_e)/(-E), for every Q, E and x. -/
def stable_iff : Prop :=
  ∀ (Q E x : Rat) (hE : E < 0), me < Q + E * x ↔ x < (Q - me) / (-E)

/-- From Q = 2.52, E = -1.00 MeV and their combined errors, taken as one Cites borsanyi2015 hypothesis: the limit is 2.005 to 2.015 times ours, band 1.475-1.485 to 2.725-2.735. m_e is derive.py's value, a definition. Replaces the three uncited theorems central, band_low and band_high, which Lean still checks. -/
def limit_cited : Prop :=
  ∀ (Q E dQ dE : Rat) (h : Atlas.Cites "borsanyi2015" (Inputs Q E dQ dE)), (2.005 < (Q - me) / (-E) ∧ (Q - me) / (-E) < 2.015) ∧ (1.475 < (Q - dQ - me) / (-(E - dE)) ∧ (Q - dQ - me) / (-(E - dE)) < 1.485) ∧ (2.725 < (Q + dQ - me) / (-(E + dE)) ∧ (Q + dQ - me) / (-(E + dE)) < 2.735)

end Atlas.Statements.D9
