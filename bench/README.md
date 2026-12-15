# bench: a test bench for candidate theories of everything

The atlas lists about 280 attempts at a theory of everything, and many of them died. Each death
taught something specific: gravitational waves travel at the speed of light, protons live longer
than 1.6e34 years, matter is chiral, inflation must give n_s just below 1. The bench turns those
lessons into tests, describes candidates by the pieces they are built from, and screens any
combination of pieces against every test at once.

**What it can do.** Say quickly that a candidate, or a combination of known ideas, already
contradicts a measurement or theorem we have recorded, and say which one. Screen millions of
combinations in under a second. Show which goals (deriving alpha, explaining three generations,
explaining the cosmological constant) no combination reaches.

**What it cannot do.** It cannot invent a new idea, and passing every test is not evidence that a
candidate is right. A real theory of everything would need a new ingredient that nobody has
written down yet; the bench's job is to tell such an ingredient, once someone proposes it, which
of a hundred years of lessons it must respect. Most checks are only as good as the property values
someone typed in, and those values are marked `cited`, `standard` or `guess`.

Drafted by Claude (first draft, 2026-12-15; field owner to check). Every ledger entry starts at
label CONJECTURE until a field owner raises it.

## Layout

```
bench/ledger/*.yaml            constraints: hard tests (c.*) and targets (t.*), each with sources and a plain block
bench/ingredients/catalog.yaml pieces from past attempts, by slot, with the properties they set
bench/candidates/*.yaml        calibration candidates (past attempts) and your own proposals
bench/candidates/excluded-edges.yaml  killed-by edges not used for calibration, with reasons
bench/schema/*.json            schemas for the three file kinds
bench/REPORT.md                generated: calibration, the full combination run, lessons per ingredient
```

## Commands

```
python3 -m bench check          # schema, references, plain-text lint, calibration (exit 1 on problems)
python3 -m bench calibrate      # past attempts: do killed ones fail for the recorded reason?
python3 -m bench generate       # every combination of ingredients, screened
python3 -m bench screen my.yaml # screen your own candidate file
python3 -m bench sample 1000    # random combinations with gate-assigned seeds (for catalogs too big to enumerate)
python3 -m bench report         # rewrite REPORT.md
python3 -m bench lock           # hash of ledger + catalog + candidates
```

`make validate` runs `bench check`; `verify/tests/test_bench.py` checks calibration, the pruning
logic against brute force, and that REPORT.md is current.

## How a check works

A candidate is a flat set of properties such as `gravity.ppn_gamma: 1.0` or
`higgs.light_scalar_125: true`. Each constraint reads some of them and gives PASS, FAIL,
UNDECIDED (the candidate does not say), NOT-APPLICABLE (its `applies_if` guard is false, for
example no proton decay at all) or OUT-OF-SCOPE (the candidate does not claim that sector).
A FAIL needs every input set, so adding more detail later cannot rescue a failed candidate.

- `numeric` constraints compare a number the candidate gives with a measured bound.
  `bound_basis` says whether the bound is exactly what the source states (`cited`), a wider
  band around it (`generous`), or a placeholder to check (`guess`).
- `structural` constraints read a yes/no property. For these, calibration tests the bookkeeping,
  not new physics: the candidate's description already says, for example, that it has no light
  Higgs.

## Calibration

Every killed-by lineage edge on an atlas program is either reproduced by a calibration candidate
(the candidate must fail the constraint mapped to that edge's exact `experiment` text) or listed in
`excluded-edges.yaml` with a reason. Surviving attempts (the core theory, Starobinsky inflation,
flipped SU(5), string theory, loop quantum gravity, asymptotic safety, Bohmian mechanics,
Brans-Dicke) must have no hard failure. `bench check` fails if either rule breaks.

## Reuse of the locked-run machinery

The atlas's own locked tests record a lock commit before results. The bench mirrors that: every
report carries the lock hash of the ledger, catalog and candidates, and `--expect-lock HASH`
refuses to run if anything changed. Sampled runs draw their seeds with `verify.gate.seeds`, the
gate checker's seed rule, so a sample is reproducible from the lock hash and cannot be chosen by
whoever runs it. The 171 own test records are mostly outside physics (alignment, history, PRR
audits), so none of them is a ledger constraint yet; the PRR audit verdicts are a natural next
calibration set for an in-house candidate.

## Adding things

- A new constraint: add it to the right `ledger/*.yaml`, with sources that are in `sources/`,
  `derived_from` pointing at the killed attempts and rival sets it comes from, and a plain block.
- A new ingredient: add it to `catalog.yaml` with `from_attempts`, `basis`, and `value_notes` for
  any number that is not obvious. Set `generate: false` if it should only be used for calibration.
- A new candidate: list ingredients and any `properties` overrides in a file under `candidates/`,
  with `role: proposal`, and run `python3 -m bench screen` on it.
