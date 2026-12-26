import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# Statements for the Silk-damping limit on the baryon-asymmetry dial

One `Prop` per bound theorem of `Derivations/Silk.lean`: the hypotheses are what it needs (`Cites`
hypotheses name the sources), the conclusion is what it promises, and the doc comment is the
link's `shows:` line. The Lean test checks that the bound theorem's type is exactly its statement
(up to binder names).
-/

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.Silk

/-- With the cut f_b < 1/2 cited to Tegmark et al. 2006 (f_b = baryons over all matter) and Omega_b h^2 = 0.0224, Omega_c h^2 = 0.120 cited to Planck 2018: scaling the baryons by x > 0 with dark matter held fixed passes exactly when x is below a limit L between 5.35 and 5.36. That x is the dial, and that dark matter stays fixed, are our assumptions. -/
def dial_cited : Prop :=
  ∀ (ok : Rat → Prop) (Ωb Ωc : Rat) (hcut : Atlas.Cites "tarw2006" (∀ f, ok f ↔ f < 1 / 2)) (hΩ : Atlas.Cites "planck2018" (Ωb = 0.0224 ∧ Ωc = 0.120)), ∃ L : Rat, (5.35 < L ∧ L < 5.36) ∧ ∀ x : Rat, 0 < x → (ok (x * Ωb / (x * Ωb + Ωc)) ↔ x < L)

end Atlas.Statements.Silk
