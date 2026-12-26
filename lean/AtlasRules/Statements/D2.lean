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

/-- n = 3: the energy density u'^2 - u^2/r + u^2/4 is at least the derivative of u^2/r - u^2/2, for every u. Integrated for any state whose edge terms vanish, no energy lies below -1/4. The derivative rules enter as hypotheses; the integration step is standard and not in Lean. -/
def n3_floor : Prop :=
  ∀ (r u u' p q : Rat) (hr : r ≠ 0) (hp : p = 2 * u * u' / r - u^2 / r^2) (hq : q = 2 * u * u'), p - q / 2 ≤ u'^2 - u^2 / r + u^2 / 4

/-- n = 4, pull g/r^2 with g at most 1 (the critical value in test units): the energy density u'^2 + (3/4) u^2/r^2 - g u^2/r^2 is at least the derivative of u^2/(2r), for every u. Integrated for any state whose edge terms vanish, no energy is negative, so nothing is bound. The derivative rule enters as a hypothesis; the integration step is standard and not in Lean. -/
def n4_floor : Prop :=
  ∀ (g r u u' p : Rat) (hr : r ≠ 0) (hg : g ≤ 1) (hp : p = u * u' / r - u^2 / (2 * r^2)), p ≤ u'^2 + (3/4) * u^2 / r^2 - g * u^2 / r^2

/-- n = 4: for any trial state, squeezing it either never gives a negative energy or gives energies below every bound, so no lowest negative level exists at any strength of the pull. The integral scalings behind A and B are assumed. -/
def n4_no_ground : Prop :=
  ∀ (A B : Rat), (∀ t : Rat, 0 ≤ A * t^2 - B * t^2) ∨ (∀ M : Rat, ∃ t, 0 < t ∧ A * t^2 - B * t^2 < -M)

end Atlas.Statements.D2
