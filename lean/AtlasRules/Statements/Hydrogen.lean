import AtlasRules.Statements.D9
import AtlasRules.Interval

/-!
# Statements for d9 on intervals: what each bound theorem needs and promises

One `Prop` per bound theorem of `Measured/Hydrogen.lean`, stated in d9's own definitions (`me`,
`Inputs`, in `Statements/D9.lean`) and `Interval.around`. The hypotheses are what it needs: `h` is
what the source reports, `hQ` and `hE` are our assumption that the true values lie within one
standard error. The doc comment is the link's `shows:` line. The Lean test checks that the bound
theorem's type is exactly its statement (up to binder names).
-/

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.Hydrogen

open Atlas.Derivations.D9

/-- For every Q and E within one standard error of the values cited to Borsanyi et al. 2015 (the whole 1-sigma box, not only its corners): hydrogen is stable at x = alpha/alpha0 below 1.482 and not stable above 2.731. That Q and E lie within one standard error is an assumption written in the statement; m_e and the linear scaling in alpha are taken from derive.d9, not proved. -/
def verdict : Prop :=
  ∀ (Q₀ E₀ dQ dE Q E : Rat) (h : Atlas.Cites "borsanyi2015" (Inputs Q₀ E₀ dQ dE)) (hQ : Q ∈ Atlas.Interval.around Q₀ dQ) (hE : E ∈ Atlas.Interval.around E₀ dE) (x : Rat), (x < 1.482 → me < Q + E * x) ∧ (2.731 < x → ¬ me < Q + E * x)

end Atlas.Statements.Hydrogen
