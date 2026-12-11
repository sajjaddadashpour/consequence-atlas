import AtlasRules
import Lean

/-!
# Axiom audit of every declaration in the rule set

Walks every declaration that a module under `AtlasRules` defines (public or private, any namespace;
no hand-written list) and fails, with an error, if any of them:

- is itself declared as an axiom,
- is marked unsafe, or is opaque (this catches `opaque` and `partial` definitions, whose bodies the
  kernel cannot unfold),
- has its code replaced by `implemented_by` or `extern`,
- rests on any axiom other than Lean's three standard ones (propext, Classical.choice, Quot.sound).
  A `sorry` shows up here as `sorryAx`, and a compiler-trusted decision as `Lean.ofReduceBool`.

On success it prints one line that `verify/tests/test_lean_rules.py` reads:
`audit ok: <declarations> declarations, <theorems> theorems, axioms within [...]`.

Run: `lake env lean Audit.lean` (exits non-zero on any finding).
-/

open Lean Elab Command

def standardAxioms : List Name := [``propext, ``Classical.choice, ``Quot.sound]

#eval show CommandElabM Unit from do
  let env ← getEnv
  let mut decls := 0
  let mut theorems := 0
  let mut bad : Array String := #[]
  for i in [0:env.header.moduleNames.size] do
    let mod := env.header.moduleNames[i]!
    unless (`AtlasRules).isPrefixOf mod do continue
    for info in env.header.moduleData[i]!.constants do
      let n := info.name
      decls := decls + 1
      if info matches .thmInfo _ then theorems := theorems + 1
      if info matches .axiomInfo _ then bad := bad.push s!"{n}: declared as an axiom"
      if info.isUnsafe then bad := bad.push s!"{n}: unsafe"
      if info matches .opaqueInfo _ then bad := bad.push s!"{n}: opaque (or partial)"
      if (Compiler.implementedByAttr.getParam? env n).isSome then
        bad := bad.push s!"{n}: code replaced by implemented_by"
      if isExtern env n then bad := bad.push s!"{n}: extern"
      let used ← collectAxioms n
      for a in used do
        unless standardAxioms.contains a do bad := bad.push s!"{n}: rests on {a}"
  if decls == 0 then throwError "audit found no AtlasRules declarations"
  unless bad.isEmpty do
    throwError "audit failed:\n{String.intercalate "\n" bad.toList}"
  logInfo m!"audit ok: {decls} declarations, {theorems} theorems, axioms within {standardAxioms}"
