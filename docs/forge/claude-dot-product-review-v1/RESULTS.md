# RESULTS: review of "A Dot Product Is All You Need" (Mostaque, 2026)

Lock: `LOCK.md`, committed before any build or close reading (c1685d4). Commit under review: 4ea3faa (2026-12-07).
Values: `review.json`. Ledger: `LEDGER.yaml`. Ids: R1 R2 R3 R4 R5 R6.

## Verdicts

| id | question | verdict |
|---|---|---|
| R1 | Lean builds with no sorry | SURVIVED, on one outside rebuild (Board Physicist seat); not run in Claude's workspace |
| R2 | no escape hatches in code | reported, not graded: 0 found (the lock set no numeric threshold); `#print axioms` on the capstone: propext, Classical.choice, Quot.sound (outside rebuild) |
| R3 | capstone states what the README says | SURVIVED |
| R4 | "one axiom suffices" | KILLED (5 physical premises ASSUMED, 3 of them outside the paper's stated rules; 1 regime choice; 1 scope limit) |
| R5 | every link of the chain has a Lean theorem | SURVIVED, per link only (3 links not composed) |
| R6 | scope | free massive real scalar; no interactions, spin, gauge or gravity; no numbers predicted; the higher-degree no-go covers local invariant polynomial precisions only |

## What happened

**R1, passed on one outside rebuild.** This workspace cannot reach cache.mathlib.org (HTTP 403), so Claude did
not build it. In the Board's round-1 review (item 0087, 2026-12-16) the Physicist seat fetched the Mathlib cache
(d13f23b) and ran `scripts/check-lean.sh plane` at 4ea3faa: exit 0, about 27 minutes, no error, warning or `sorry`
line, and `'DotProduct.theorem1_table1_axioms' depends on axioms: [propext, Classical.choice, Quot.sound]`. That
meets the lock's R1 rule. The log is held by that seat and is not in this repository, so this rests on one seat's
report. The Mathematician seat's attempt in the same round fetched the cache but hit the script's 20-minute timeout
with no output (no error, no axiom line). Earlier indirect evidence: the author's public GitHub Actions run on 71f9bdd
(2026-11-27) succeeded, and `lean/`, `scripts/check-lean.sh` and `.github/` are byte-identical between 71f9bdd and
4ea3faa.

**R2.** With comments and strings removed: no `sorry`, `admit`, `axiom`, `opaque`, `implemented_by`, `extern`,
`native_decide`, `unsafe` or `partial`. 1,727 theorems, 559 definitions in one 43,934-line file. The `#print axioms`
half is now measured by the outside rebuild above (standard axioms only); R2 stays report-only because the lock set no
threshold for the counts.

**R3.** `DotProduct.theorem1_table1_axioms` proves the twelve von Neumann and Wightman predicates on a concrete,
defined Fock space whose Hamiltonian uses the definition ω = √(|k|² + m²). So the capstone alone checks that free
field theory satisfies the axioms; it does not start from a dot product. The wider theorem
`DotProduct.paper1_determination` (added after the 2026-11-26 release) starts earlier: from the lattice Gaussian
law with given ħ, m > 0 it proves the continuum limit, the Markov property, reflection = conditioning, a unique Fock
identification, the unitary continuation to real time, Poincaré covariance, spectrum, spacelike commutativity and
cyclicity, and contains the capstone. This corrects the reading in the 2026-11 press write-up, which listed several
of these bridges as outside Lean; that write-up was of the earlier commit.

**R4, killed.** The paper states its rules: sum, product, equal values ("equivalent descriptions receive equal
values") and maximum entropy, and its careful statement is "one geometric axiom under the stated rules, with the
lattice moments specified". The "one axiom" headline and "nothing else is assumed" still fail, because premises that
do physical work are neither rules of inference nor derived. Sorted as the round-1 reviewers asked:

Physical premises outside the stated rules (ASSUMED; the kill rests on these three alone):
1. the readings are one real scalar field sampled by Schwartz tests (why a field, why scalar);
3. the maximum-entropy constraints are chosen as site and nearest-neighbour edge-difference moments on a lattice
   graph, which is where the Laplacian, and with it locality, enters (MaxEnt itself is a stated rule and is not
   counted; Theorem 1 lists the lattice moments separately);
6. events are projections ("a sharp event is a projection P") and their weights are invariant under unitaries fixing
   the state (hypothesis `hinv` of `born_of_event_rules`, stronger than Gleason needs); the paper's own notes say the
   proof does not determine which objects count as events.

Stated rules or identifications that also do physical work (ASSUMED, but the kill does not depend on them):
2. invariance under rotations that mix independent copies. This is the paper's "equal values" rule applied to the
   doubled space of two copies; it is the Herschel–Maxwell condition and is what makes the law Gaussian;
7. the imaginary part of the continued distance is identified with physical time. Within the construction it is the
   time of the Poincaré group the continuation produces, so it is an identification by that group, not an arbitrary
   reading; that Poincaré time is physical time is not derived.

Regime choice: 4. readings smoother than white noise (r below the mean eigenvalue). Its equivalence with b > 0 (ħ > 0)
is DERIVED in Lean (`lattice_covariance_determination`, L1619); only the choice of regime is assumed.

Scope limit, not a premise of the main chain: 5. the higher-degree no-go covers only local, invariant precisions with
a polynomial symbol (moved to R6).

Osterwalder–Schrader: the steps (reflection to conditioning, a unique Fock space, unitary continuation) are proved in
Lean, not cited, so they are DERIVED (with R1's outside rebuild); only the strategy is imported. m, ħ and the
dimension D stay free.

**R5.** Every link has a Lean theorem (per link only; line numbers in `review.json`, checked by the Mathematician
seat in round 1): Gaussian from copy rotation (`gaussian_of_copyRotation`), lattice MaxEnt
(`lattice_covariance_determination`), continuum limit, reflection positivity, two-pulse no-go
(`positive_polynomial_two_pulses_force_affine`), Fock identification, continuation, Poincaré (`continuous_fockPoincare`
gives strong continuity; covariance is `unitaryWightmanField_covariant`), Born (`born_of_event_rules`, through
`existsUnique_event_weights` and `table1BornRule_holds`) and Lüders. Three of them (Gaussian, MaxEnt, no-go) are standalone and are not composed into `paper1_determination`,
which takes ħ, m and the lattice Gaussian law as inputs. So the checked object is a chain with three hand-joined
seams, not one theorem from the dot product. "Every link has a Lean theorem" must not be read as "one checked
chain"; the lock's R5 rule tests links, not composition.

## Label

- Mathematical content (free scalar QFT reconstructed and machine-checked from a lattice Gaussian law): CONJECTURE.
  With R1's outside rebuild this is a substantial formalisation, a machine-checked Osterwalder–Schrader-style
  construction of the free field, but the lock caps the label at CONJECTURE without outside peer review, the three
  seams remain, and the rebuild rests on one seat's report.
- Physics claim "quantum mechanics and relativity from one dot product": KILLED as worded (R4). As restated by the
  paper itself ("one geometric axiom under stated rules, for a free scalar field"), it is an honest reconstruction of
  a known theory, not a derivation of new physics and not a theory of everything.

## Next

- A second outside rebuild with its log committed (any machine that reaches cache.mathlib.org and allows more than
  20 minutes for `scripts/check-lean.sh plane`) would make R1 independent of one seat's report.
- Compose the three standalone links into one statement (a small Lean task) and the seams close.
