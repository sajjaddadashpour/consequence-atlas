# Paper tests (Lean with Mathlib)

A separate Lean project for testing papers under the rules in `docs/design/checking-kernel.md`. Unlike `lean/` it uses
Mathlib, so a theorem about real numbers, analytic functions or derivatives can be stated in full. Nothing in
the Atlas depends on it, and it binds no card or label.

    cd lean-papers
    lake exe cache get              # ready-built Mathlib from cache.mathlib.org (about 7 GB unpacked)
    lake build
    lake env lean Audit.lean        # only propext, Classical.choice, Quot.sound; no sorry

`PaperTests/Basics.lean` holds the kinds of step the first trial could not express: a class of analytic
functions with a member, the critical-point rule, and carrying a bound from rational to real numbers.
It does not contain any paper.

Upgrade Lean here and in `lean/` together: the two toolchain files must match.
