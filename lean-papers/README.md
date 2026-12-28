# Paper tests (Lean with Mathlib)

A separate Lean project for testing papers under the rules in `docs/design/checking-kernel.md`. Unlike `lean/` it uses
Mathlib, so a theorem about real numbers, analytic functions or derivatives can be stated in full. No label
depends on it.

    cd lean-papers
    lake exe cache get              # ready-built Mathlib from cache.mathlib.org (about 7 GB unpacked)
    lake build
    lake env lean Audit.lean        # only propext, Classical.choice, Quot.sound; no sorry

`PaperTests/Basics.lean` holds the kinds of step the first trial could not express: a class of analytic
functions with a member, the critical-point rule, and carrying a bound from rational to real numbers.
It does not contain any paper.

`PaperTests/Outside/` holds the claims taken from outside papers into the Atlas, one file per paper, and `intake/` the
record of each: the claim in plain words, the paper's own words, the premises, the theorems and who read it, plus any claim of the paper that was refused or disagrees with the card. Cards made
this way pass the gate first:

    python3 tools/paper_gate.py --paper-text DIR    # DIR/<arxiv id>/ holds the paper's LaTeX, for the quotes

`checks/` holds exact calculations of our own that back a card.

Upgrade Lean here and in `lean/` together: the two toolchain files must match.
