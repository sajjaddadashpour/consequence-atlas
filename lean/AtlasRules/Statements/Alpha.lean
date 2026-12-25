import AtlasRules.Measured.Alpha

/-!
# Statements for the measured fine-structure constant: what each bound theorem needs and promises

One `Prop` per bound theorem of `Measured/Alpha.lean`. `h` is what CODATA 2022 reports (value and
standard uncertainty); `hia` is our assumption that the true 1/α lies within a million standard
uncertainties of it. The doc comment is the link's `shows:` line. The Lean test checks that the
bound theorem's type is exactly its statement (up to binder names).
-/

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.Alpha

open Atlas Atlas.Measured.Alpha

/-- With 1/alpha = 137.035999177(21) cited to CODATA 2022, and the true 1/alpha assumed within a million standard uncertainties of it: Z_Dirac = floor(1/alpha) = 137. -/
def z_dirac : Prop :=
  ∀ {v u ia : Rat} (h : Cites "codata2022" (Codata v u)) (hia : ia ∈ Interval.around v (1000000 * u)), ia.floor = 137

end Atlas.Statements.Alpha
