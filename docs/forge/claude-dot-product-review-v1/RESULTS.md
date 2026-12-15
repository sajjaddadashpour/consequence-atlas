# RESULTS: review of "A Dot Product Is All You Need" (Mostaque, 2026)

Lock: `LOCK.md`, committed before any build or close reading (c1685d4). Commit under review: 4ea3faa (2026-12-07).
Values: `review.json`. Ledger: `LEDGER.yaml`. Ids: R1 R2 R3 R4 R5 R6.

## Verdicts

| id | question | verdict |
|---|---|---|
| R1 | Lean builds here with no sorry | NOT-RUN |
| R2 | no escape hatches in code | reported, not graded: 0 found (the lock set no numeric threshold; `#print axioms` not run here) |
| R3 | capstone states what the README says | SURVIVED |
| R4 | "one axiom suffices" | KILLED (7 ASSUMED premises, 1 IMPORTED) |
| R5 | every link of the chain has a Lean theorem | SURVIVED, per link only (3 links not composed) |
| R6 | scope | free massive real scalar; no interactions, spin, gauge or gravity; no numbers predicted |

## What happened

**R1, not run.** This workspace cannot reach cache.mathlib.org (HTTP 403), and building all of Mathlib on 2 cores
was not attempted. Indirect evidence, not a pass: the author's public GitHub Actions run on 71f9bdd (2026-11-27)
succeeded, and `lean/`, `scripts/check-lean.sh` and `.github/` are byte-identical between 71f9bdd and 4ea3faa.
A rerun on a machine with Mathlib's cache would close R1.

**R2.** With comments and strings removed: no `sorry`, `admit`, `axiom`, `opaque`, `implemented_by`, `extern`,
`native_decide`, `unsafe` or `partial`. 1,727 theorems, 559 definitions in one 43,934-line file.

**R3.** `DotProduct.theorem1_table1_axioms` proves the twelve von Neumann and Wightman predicates on a concrete,
defined Fock space whose Hamiltonian uses the definition ω = √(|k|² + m²). So the capstone alone checks that free
field theory satisfies the axioms; it does not start from a dot product. The wider theorem
`DotProduct.paper1_determination` (added after the 2026-11-26 release) starts earlier: from the lattice Gaussian
law with given ħ, m > 0 it proves the continuum limit, the Markov property, reflection = conditioning, a unique Fock
identification, the unitary continuation to real time, Poincaré covariance, spectrum, spacelike commutativity and
cyclicity, and contains the capstone. This corrects the reading in the 2026-11 press write-up, which listed several
of these bridges as outside Lean; that write-up was of the earlier commit.

**R4, killed.** The paper is open that it uses four "rules" (sum, product, equal values, maximum entropy). The
"one axiom" headline fails because several premises do physical work and are neither rules of inference nor derived:
1. the readings are one real scalar field sampled by Schwartz tests (why a field, why scalar);
2. invariance under rotations that mix independent copies, which is the Herschel–Maxwell condition and is what makes
   the law Gaussian;
3. maximum entropy with the constraints chosen as site and nearest-neighbour edge-difference moments on a lattice
   graph, which is where the Laplacian, and with it locality, enters;
4. the smoother-than-white-noise regime that gives ħ > 0;
5. the higher-degree no-go only covers local, invariant precisions with a polynomial symbol;
6. events are projections and their weights are invariant under unitaries fixing the state (the paper's own
   notes say the proof does not determine which objects count as events);
7. the imaginary part of the continued distance is read as physical time.

Imported: the Osterwalder–Schrader pattern (reflection positivity gives a Hilbert space; continuation gives real
time). m, ħ and the dimension D stay free.

**R5.** Every link has a Lean theorem: Gaussian from copy rotation (`gaussian_of_copyRotation`), lattice MaxEnt
(`lattice_covariance_determination`), continuum limit, reflection positivity, two-pulse no-go
(`positive_polynomial_two_pulses_force_affine`), Fock identification, continuation, Born (`born_of_event_rules`) and
Lüders. Three of them (Gaussian, MaxEnt, no-go) are standalone and are not composed into `paper1_determination`,
which takes ħ, m and the lattice Gaussian law as inputs. So the checked object is a chain with three hand-joined
seams, not one theorem from the dot product. Statuses are read from statements; nothing was built here.

## Label

- Mathematical content (free scalar QFT reconstructed and machine-checked from a lattice Gaussian law): CONJECTURE
  until someone outside the author's CI rebuilds it. If R1 passes, this is a substantial formalisation: a
  machine-checked Osterwalder–Schrader-style construction of the free field.
- Physics claim "quantum mechanics and relativity from one dot product": KILLED as worded (R4). As restated by the
  paper itself ("one geometric axiom under stated rules, for a free scalar field"), it is an honest reconstruction of
  a known theory, not a derivation of new physics and not a theory of everything.

## Next

- Rebuild with Mathlib's cache (any machine that can reach cache.mathlib.org) and run `scripts/check-lean.sh plane`.
  That turns R1 and the `#print axioms` half of R2 into measurements.
- Compose the three standalone links into one statement (a small Lean task) and the seams close.
