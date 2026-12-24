import AtlasRules.Derivations.Common

/-!
# Statements for d3: what each bound theorem needs and promises

The definitions the claims are stated in (moved here from `Derivations/D3.lean`, same names),
then one `Prop` per bound theorem, copied from that theorem's signature: the hypotheses
are what it needs (`Cites` hypotheses name the sources), the conclusion is what it promises,
and the doc comment is the link's `shows:` line. A reviewer reads this file; the Lean test
checks that each bound theorem's type is exactly its statement (up to binder names).
-/

namespace Atlas.Derivations.D3

def a0 (hbar c mp α β : Rat) : Rat := hbar / (β * mp * c * α)

def Ry (c mp α β : Rat) : Rat := β * mp * c^2 * α^2 / 2

/-- Rows of `derived.json` (D3), recomputed exactly: a0_rel = α₀/α and Ry_rel = (α/α₀)². -/
def α₀ : Rat := 1 / 137.035999

/-- `a` is within `ε` of `b`. -/
def near (a b ε : Rat) : Prop := a - b < ε ∧ b - a < ε

instance (a b ε : Rat) : Decidable (near a b ε) := inferInstanceAs (Decidable (_ ∧ _))

end Atlas.Derivations.D3

-- Hypothesis names are kept for the reader even where the statement never refers to them.
set_option linter.unusedVariables false

namespace Atlas.Statements.D3

open Atlas.Derivations.D3

/-- Bohr radius ratio a0(alpha, beta) / a0(alpha0, beta0) = (alpha0 beta0) / (alpha beta), for every value of the constants. The Bohr formula itself is a definition, not proved. -/
def size_scaling : Prop :=
  ∀ (hbar c mp α β α₀ β₀ : Rat) (hh : hbar ≠ 0) (hc : c ≠ 0) (hm : mp ≠ 0) (ha : α ≠ 0) (hb : β ≠ 0) (ha₀ : α₀ ≠ 0) (hb₀ : β₀ ≠ 0), a0 hbar c mp α β / a0 hbar c mp α₀ β₀ = (α₀ * β₀) / (α * β)

/-- Rydberg ratio = (alpha^2 beta) / (alpha0^2 beta0), for every value of the constants (Bohr formula as a definition). -/
def rydberg_scaling : Prop :=
  ∀ (c mp α β α₀ β₀ : Rat) (hc : c ≠ 0) (hm : mp ≠ 0) (ha₀ : α₀ ≠ 0) (hb₀ : β₀ ≠ 0), Ry c mp α β / Ry c mp α₀ β₀ = (α^2 * β) / (α₀^2 * β₀)

/-- Ground-state speed hbar / (m_e a0) = alpha c. -/
def speed : Prop :=
  ∀ (hbar c mp α β : Rat) (hh : hbar ≠ 0) (hc : c ≠ 0) (hm : mp ≠ 0) (hb : β ≠ 0) (ha : α ≠ 0), hbar / (β * mp * a0 hbar c mp α β) = α * c

end Atlas.Statements.D3
