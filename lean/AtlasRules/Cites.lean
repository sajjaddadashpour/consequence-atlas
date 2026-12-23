import Lean.Expr

/-!
# Borrowed facts carry their source

`Cites src P` is the proposition `P`, taken from the source with id `src` in `sources/sources.json`.
It is `P` itself in a labelled wrapper (`Cites.iff`), so it adds nothing to what Lean trusts. What it
adds is visibility: a theorem that uses an imported number takes it as a `Cites` hypothesis, so
the sources the theorem rests on are written in its type. `citesOf` reads them back out of a type,
the way `#print axioms` lists the axioms a proof uses; the Lean workflow compares that list with
the `inputs` an atlas link declares for the theorem.
-/

namespace Atlas

/-- `P`, taken from source `src`. -/
structure Cites (src : String) (P : Prop) : Prop where
  holds : P

theorem Cites.iff {src : String} {P : Prop} : Cites src P ↔ P := ⟨Cites.holds, Cites.mk⟩

/-- Citing the same fact from a second source says no more and no less. -/
theorem Cites.same_content {s t : String} {P : Prop} : Cites s P ↔ Cites t P :=
  Cites.iff.trans Cites.iff.symm

open Lean in
/-- The source ids of every `Cites` written anywhere in an expression (a theorem's type), with
repeats. A `Cites` whose source is not a string literal is reported as `?`. -/
def citesOf : Expr → List String
  | .app (.app (.const n _) s) p =>
      (if n == ``Atlas.Cites then [match s with | .lit (.strVal v) => v | _ => "?"] else citesOf s) ++ citesOf p
  | .app f a => citesOf f ++ citesOf a
  | .forallE _ t b _ => citesOf t ++ citesOf b
  | .lam _ t b _ => citesOf t ++ citesOf b
  | .letE _ t v b _ => citesOf t ++ citesOf v ++ citesOf b
  | .mdata _ e => citesOf e
  | .proj _ _ e => citesOf e
  | _ => []

end Atlas
