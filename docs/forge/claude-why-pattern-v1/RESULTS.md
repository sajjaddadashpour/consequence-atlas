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

## Consequence for the language (on this branch)
Two new typed relations on crosslinks, neither of which passes weakness:
- `shares_mechanism`: this answer and another answer (usually to a different question) rest on the
  same physical mechanism. A test of one is evidence about the other, so after a verdict change on
  one its partners deserve re-review; the report lists the clusters, and that re-review is by hand.
- `strains`: adopting this answer makes another question harder, easier or mixed (the sign depends on
  the dataset), with the size stated.
The weakest-link report now prints unifier clusters (answers joined by shares_mechanism across two or
more questions) and lists the strains. It does not compute joint consistency.

## Re-test plan
A why-pattern test is worth re-running only when cross-question links are dense enough to have power:
pre-registered threshold for v2, at least 30 shares_mechanism or strains links touching at least 12 of
the questions. That threshold is a judgement, not the result of a power calculation. The v2 lock will
also carry a power guard: when fewer pairs of questions share a link than a floor fixed in that lock
(derived from a simulated power calculation), the verdict is NOT-TESTABLE rather than "no pattern".
Until then, any "pattern across why-questions" claim stays NOT-TESTABLE-YET.

## Notes added in round 2 (Board 0007)
- output.txt was produced on the data frozen at 5adaa42 plus this forge's own commits. test.py reads the
  working tree, so at e45e033 and later it prints a reference-set maximum of 22, not 20, because that
  commit added two refs to the quantum-gravity question card. The verdict (0 of 210 pairs share a
  reference) is unchanged. To reproduce output.txt byte for byte, run test.py on a checkout of d2a2aec.
- The clock times in both LOCK.md files ("~19:55 CST", "~19:58 CST") are wrong: the commit that
  contains them, 3c5b7d5, is dated 19:27 -0600. The lock files are left as committed; rely on the git
  order (3c5b7d5 holds only LOCK.md files, and test.py first appears after it), not on those times.
- The LOCK's attribution "Sajjad's proposal, 2026-12-10" is not sourced in this packet; treat it as
  unverified.
