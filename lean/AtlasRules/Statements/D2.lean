import AtlasRules.Derivations.Common

/-!
# Statements for d2: what each bound theorem needs and promises

The definitions the claims are stated in (moved here from `Derivations/D2.lean`, same names),
then one `Prop` per bound theorem, copied from that theorem's signature: the hypotheses
are what it needs (`Cites` hypotheses name the sources), the conclusion is what it promises,
and the doc comment is the link's `shows:` line. A reviewer reads this file; the Lean test
checks that each bound theorem's type is exactly its statement (up to binder names).
-/

namespace Atlas.Derivations.D2

end Atlas.Derivations.D2

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.D2

open Atlas.Derivations.D2

/-- n = 3: given e' = -e/2 and e'' = e/4, u = r e solves the radial equation pointwise with energy -1/4. An ODE identity only: not that u(0) = 0, that u is normalizable, or that -1/4 is the lowest energy. -/
def n3_eigenfunction : Prop :=
  ∀ (r e e' e'' : Rat) (hr : r ≠ 0) (h1 : e' = -e / 2) (h2 : e'' = e / 4), -(2 * e' + r * e'') - (r * e) / r = -(1/4) * (r * e)

/-- n = 3: the scaled energy A t^2 - B t is bounded below (A > 0). -/
def n3_bounded : Prop :=
  ∀ (A B t : Rat) (hA : 0 < A), -(B^2) / (4 * A) ≤ A * t^2 - B * t

/-- n = 5: the scaled energy A t^2 - B t^3 has no lower bound, so there is no ground state. The integral scalings behind it are assumed, and the numerical eigenvalues in derived.json are not checked. -/
def n5_collapse : Prop :=
  ∀ (A B M : Rat) (hA : 0 < A) (hB : 0 < B), ∃ t, 0 < t ∧ A * t^2 - B * t^3 < -M

/-- n = 4: a one-line ring identity, A t^2 - B t^2 = (A - B) t^2 (kinetic and potential scale alike). -/
def n4_critical : Prop :=
  ∀ (A B t : Rat), A * t^2 - B * t^2 = (A - B) * t^2

end Atlas.Statements.D2
