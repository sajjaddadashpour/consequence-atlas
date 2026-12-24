import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# Statements for d7: what each bound theorem needs and promises

The definitions the claims are stated in (moved here from `Derivations/D7.lean`, same names),
then one `Prop` per bound theorem, copied from that theorem's signature: the hypotheses
are what it needs (`Cites` hypotheses name the sources), the conclusion is what it promises,
and the doc comment is the link's `shows:` line. A reviewer reads this file; the Lean test
checks that each bound theorem's type is exactly its statement (up to binder names).
-/

namespace Atlas.Derivations.D7

def kB : Rat := 1380649 / 10^29

def e : Rat := 1602176634 / 10^28

end Atlas.Derivations.D7

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.D7

open Atlas.Derivations.D7

/-- From Landauer's bound W(T) = k_B T ln 2, cited to Landauer 1961, with the exact SI k_B and e and ln 2 between 0.693147 and 0.693148: W(300 K) is between 0.017915 and 0.017925 eV. -/
def landauer_cited : Prop :=
  ∀ (W : Rat → Rat) (ln2 : Rat) (hW : Atlas.Cites "landauer1961" (∀ T, W T = kB * T * ln2)) (hlo : 0.693147 < ln2) (hhi : ln2 < 0.693148), 0.017915 < W 300 / e ∧ W 300 / e < 0.017925

end Atlas.Statements.D7
