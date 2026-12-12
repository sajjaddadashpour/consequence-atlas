# RESULTS — claude-why-pattern-v1

Run 2026-12-11 by Claude. Lock: commit 3c5b7d5. Raw output: output.txt.

## Verdict
P1 (locked): **no pattern beyond chance in this data** (T = 0, p = 1.0).

## What it really shows: the test had no power, because the questions are islands
Not one of the 210 pairs of questions shares a single reference: every question's answers point only
inside their own rival set. So the locked verdict is correct but **uninformative**. It says nothing
about whether "why" questions follow a pattern; it says the atlas cannot yet express the links such a
pattern would live in.

The links are missing, not absent from the physics. The same hypothesis already appears as separate,
unconnected cards under different questions:
- the QCD axion: x.attempt.pq-axion (q.physics.strong-cp) and x.attempt.axion-dm
  (q.physics.dark-matter-composition);
- the type-I seesaw's heavy neutrinos: x.attempt.seesaw-1 (q.physics.neutrino-mass-origin) and the same
  particles' decays in x.attempt.leptogenesis (q.physics.baryon-asymmetry);
- and, from claude-hubble-gap-de-v1, an answer to one question that makes another harder:
  x.physics.de-rival-evolving-w strains q.physics.hubble-tension.

## Consequence for the language (implemented on this branch)
Two new typed relations on crosslinks, neither of which passes weakness:
- `shares_mechanism`: this answer and another answer (usually to a different question) rest on the
  same physical mechanism. A test of one is evidence about the other, so a verdict change on one
  lists its partners for re-review.
- `strains`: adopting this answer makes another question harder (or easier), with the size stated.
The weakest-link report now prints unifier clusters (answers joined by shares_mechanism across two or
more questions) and the strain table.

## Re-test plan
A why-pattern test is worth re-running only when cross-question links are dense enough to have power:
pre-registered threshold for v2, at least 30 shares_mechanism or strains links touching at least 12 of
the questions. Until then, any "pattern across why-questions" claim stays NOT-TESTABLE-YET.
