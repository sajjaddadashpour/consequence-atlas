import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# Statements for d10: what each bound theorem needs and promises

The definitions the claims are stated in (moved here from `Derivations/D10.lean`, same names),
then one `Prop` per bound theorem, copied from that theorem's signature: the hypotheses
are what it needs (`Cites` hypotheses name the sources), the conclusion is what it promises,
and the doc comment is the link's `shows:` line. A reviewer reads this file; the Lean test
checks that each bound theorem's type is exactly its statement (up to binder names).
-/

namespace Atlas.Derivations.D10

def bound : Rat := 500 / 729 * 1.686^3 * (1 + 4)^3

def ratioOurs : Rat := 0.685 / 0.315

end Atlas.Derivations.D10

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.D10

open Atlas.Derivations.D10

/-- From the bound's form (500/729) delta^3 (1+z)^3 and delta = 1.686, cited to MSW 1998, and z = 4, cited to Weinberg 1987: the bound is between 410.5 and 411.5 times rho_m0. -/
def bound_cited : Prop :=
  ∀ (B : Rat → Rat → Rat) (δ z : Rat) (hB : Atlas.Cites "msw1998" ((∀ d w, B d w = 500 / 729 * d^3 * (1 + w)^3) ∧ δ = 1.686)) (hz : Atlas.Cites "weinberg1987" (z = 4)), 410.5 < B δ z ∧ B δ z < 411.5

/-- From Omega_m = 0.315 and Omega_Lambda = 0.685, cited to Planck 2018: our rho_Lambda / rho_m0 is between 2.165 and 2.175. -/
def ours_cited : Prop :=
  ∀ (Ωm ΩΛ : Rat) (h : Atlas.Cites "planck2018" (Ωm = 0.315 ∧ ΩΛ = 0.685)), 2.165 < ΩΛ / Ωm ∧ ΩΛ / Ωm < 2.175

/-- From the same three cited inputs: the bound in units of our cosmological constant is between 188.5 and 189.5. -/
def dial_cited : Prop :=
  ∀ (B : Rat → Rat → Rat) (δ z Ωm ΩΛ : Rat) (hB : Atlas.Cites "msw1998" ((∀ d w, B d w = 500 / 729 * d^3 * (1 + w)^3) ∧ δ = 1.686)) (hz : Atlas.Cites "weinberg1987" (z = 4)) (hΩ : Atlas.Cites "planck2018" (Ωm = 0.315 ∧ ΩΛ = 0.685)), 188.5 < B δ z / (ΩΛ / Ωm) ∧ B δ z / (ΩΛ / Ωm) < 189.5

end Atlas.Statements.D10
