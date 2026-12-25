# Atlas rules in Lean (first step of the checker language)

A small Lean 4 project (core Lean, no Mathlib) that states the Atlas's proof rules formally,
proves what they promise, runs on the real cards, and checks the arithmetic and algebra of the
in-repo derivations (`atlas/derivations/`). It builds in a few seconds.

    cd lean && lake build                      # rules, proofs, derivations, and the atlas-check binary
    lake env lean Audit.lean                   # audit of every declaration (fails on any finding)
    python3 -m verify.export_lean_input /tmp/records.json && .lake/build/bin/atlas-check /tmp/records.json
    python3 -m pytest -q verify/tests/test_lean_rules.py   # Lean and verify.weakest_link must agree

CI: `.github/workflows/lean.yml` builds the project, runs the axiom audit, and runs the agreement
tests. A proof that does not check, or any `sorry` (the lakefile turns every warning into an error),
fails the build and turns that CI job red. The job is not a required check on main today, so a red
job warns but does not block a merge until the owner makes it required.

**Guards.** Three independent ones, each tested by planting the error it should catch:
- `lake build` with `warningAsError`: a `sorry` or `admit` fails the build.
- `Audit.lean` walks every declaration in every `AtlasRules` module (public or private; no
  hand-written list) and fails on a declared axiom, `unsafe`, `opaque` or `partial`,
  `implemented_by`, `extern`, or any axiom beyond propext, Classical.choice and Quot.sound
  (this catches `native_decide` and `decide +native`). The test checks it audited at least every
  `theorem` in the sources.
- `test_no_escape_hatch_in_rules` searches code (comments and strings removed) for those words at
  word boundaries, anywhere in a file.

## What is proved (no gaps; only Lean's standard axioms)

| File | Statement |
|---|---|
| `Labels.lean` | The label vocabularies of `schema/label.schema.json` and `dependency_cap`. `≤` is a total order on the strength axis (`le_total`, `le_antisymm`, `le_trans`; these hold for any injective rank). **`strength_order`** pins the order itself (ANALOGY-ONLY < CONJECTURE < MAINSTREAM-HYPOTHESIS < ESTABLISHED) and **`cap_table`** pins every row of the cap table to its label string, so a re-ordering fails the build. Anything off the strength axis caps a dependent at CONJECTURE or not at all. |
| `Cites.lean` | **`Cites src P`**: the proposition `P`, taken from source `src` (an id in `sources/sources.json`). It is `P` in a labelled wrapper (**`Cites.iff`**), so nothing new is trusted; what it adds is that a theorem using an imported number names the source in its own type. **`citesOf`** reads those source ids back out of a theorem's type, the way `#print axioms` lists axioms. The Lean workflow requires every source a bound theorem cites to be among the `inputs` its atlas link declares. First use: d9's `limit_cited`. |
| `Interval.lean` | **Measurements as ranges.** `Interval` over rationals with add, neg, sub, mul, inv, div and pow, each proved sound (`mem_add` … `mem_pow`). `Formula.range` computes the range of a whole formula from its inputs' ranges, and **`Formula.range_sound`** proves the true value lies inside it. Dividing by a range that contains zero gives no range (`div_across_zero`), so nothing can pass on it. **`LandsIn.sound`** turns "the result lies in this band" into a check Lean computes. |
| `Layers.lean` | **Which layer a result rests on**: `Layer` is core, borrowed or measured, strongest first. **`layerOf`** reads it from a theorem's hypotheses (a range from `Interval` outside any `Cites` is measured, a `Cites` is borrowed, otherwise core; the conclusion is never read). **`weakest_layer`**: local checks, record by record and edge by edge, bound a record's mark by the layer of anything beneath it at any depth. A link's `lean:` entry declares `layer:`, and the Lean workflow requires it to equal `layerOf`. A number written into a definition (`α₀`, `β₀`, `me`) is not a hypothesis and does not lower the layer; **`numbersOf`** finds those, at any depth, and the entry lists them under `numbers:`, also checked. |
| `Statements/*.lean` | **Needs and promises.** One `def … : Prop` per bound theorem, apart from its proof: the hypotheses are what it needs (`Cites` hypotheses name the sources), the conclusion is what it promises, and the doc comment is the link's `shows:` line. The definitions the claims are stated in (`me`, `dV`, `bound`, …) live here too, under their old names. A link's `lean:` entry names its `statement`; the Lean workflow requires the theorem's type to equal the statement exactly (Lean `Expr` equality, binder names aside) and `shows:` to equal its doc comment. Editing a statement sends every link bound to it back to the gardener queue (`changed since checked`), even if the proof still builds. |
| `WeakestLink.lean` | **`weakest_link`**: if every edge passes the local check, a checked crosslink is no stronger than the **cap** of anything it rests on, along any chain of checked crosslinks, at any depth. A chain stops at the first record that is not a checked crosslink (a link, card, attempt, example or unlabelled record has no dependencies here, as in Python), and a target with no cap (a DERIVED or IMPORTED link, a REPRODUCED card, the uncapped cross-axis refs) limits nothing. **`no_cycle`**: a level certificate rules out `depends_on` cycles. **`answered_needs_established`** and **`unbacked_irrelevant`**: a question is answered only by an ESTABLISHED answer, and ruling rivals out never changes its status. |
| `Check.lean` | The checker `atlas-check` runs, line for line like `verify.weakest_link.analyse`. **`Check.sound`** is conditional: *if* it reports no flag, the promise above holds for every such chain in the graph it read. Today it reports 6 flags, so `Check.sound` does not yet apply to the real graph; and only 5 of 546 crosslinks have typed `depends_on`. The program also checks, on every run, that the proved `flags` list and the printed report agree edge by edge (`proved_flags_match_report`). |
| `Defeasible.lean`, `Defeasible/*.lean` | **What stands on present evidence.** An argument framework and its grounded extension `AF.In`, proved to be the least fixed point and the only one (`in_least`, `in_unique`). An unattacked argument always stands (`unattacked_in`), so a defeater can never withdraw a proved, borrowed or measured result. `RivalSet.af` turns an atlas rival set into a framework: each rival's `breaks_if` test attacks it once met (`killed`), exclusive members attack one another, and the other branch attacks itself. Proved for every rival set: **`exclusive_nothing_stands`** (no win by elimination), `met_beaten`, `exclusive_unmet_open`, **`combinable_stands_iff`** and `combinable_withdrawn` (meeting a test withdraws a conclusion), `other_never_stands`. `Defeasible/Tiwanaku.lean` is the first set, copied word for word; the Lean workflow checks every copy against the atlas. |
| `Ethics.lean` | **Which conclusions follow from which stated values.** `Values who P`: `P` held as a value by a named tradition or person, a labelled wrapper like `Cites`; **`valuesOf`** reads the holders from a theorem's type, and the Lean workflow requires every bound theorem to rest on no value. Moral arguments rest on named values and a reader states which values they accept: **`follows_from_values`**, `stands_needs_values`, **`accepted_conflict_open`** (Lean never breaks a tie between accepted values), **`rename_invariant`** (no value is privileged by its name or holder). No atlas content yet. |

On the repository today (main at 5adaa42) the Lean checker and `verify.weakest_link` give the same
answer: 6 flags (all on legacy untyped refs, which are report-only), 0 dead dependencies, 250
question-hub refs skipped, 33 uncapped and 2 capped cross-axis refs, 5 typed cards, the same status
for all 21 questions, and a valid level certificate (no cycle) for typed `depends_on`.

Beyond the real cards, the tests run every target kind × label × dependent strength (typed and
legacy refs) and compare Lean's flags and dead dependencies, edge by edge, with
`verify.validate.dependency_cap`, the function the Python validator uses. They also cover legacy refs
skipped as rivals or illustrations, dead targets at every strength, and duplicate ids.

Duplicate ids: Lean and `verify.weakest_link` use the last record with an id; `verify.validate`'s
`depends_on` rule uses the first. One id is duplicated today (`cosmological-constant`, not a
crosslink, so no effect). Making duplicate ids an error is left to a separate item.

## The derivations

The three files in `atlas/derivations/` hold ten derivations. Each Lean file names what it
**assumes** (standard calculus that Mathlib would prove), what it **imports** (inputs cited on the
link) and what it **checks**. An irrational input (ln 2, π, a square root) enters as a number with
rational bounds, written as a hypothesis.

**Model rules are definitions, not hypotheses.** d1's derivative tables `dV` and `d2V`, d5's
liquid-drop `crit` (17.8, 0.711) and the valley-of-stability `f`, d3's `a0` and `Ry`, and d7's kB and
e are written as Lean definitions. Lean checks what follows from them, not the definitions
themselves: a typo in one would be "proved" correctly. They were checked by hand in Board 0042
round 1 (d1's tables for n = 1…5, d7's exact SI values). So a Lean check here is **machine-checked
arithmetic and algebra given reviewed definitions**, not machine-verified physics. Making these
hypotheses tied to the link's sources is part of next step 1.

| | Checked by Lean | Still assumed or imported |
|---|---|---|
| d1 orbits | where V′ = 0, how many such points, and the sign of V″ there: n = 3 and n = 5 (r = 3/L², a maximum) for every L ≠ 0; n = 2 for L > 0; n = 4 for L² ≠ 2 (at L² = 2, V is identically 0); n = 1 at L = 1 only | the derivative tables `dV`, `d2V` (definitions) and the second-derivative test |
| d2 ground states | the n = 3 radial equation holds pointwise for u = r·e^(−r/2) with energy −1/4 (an ODE identity, not the eigenvalue condition); scaling: n = 3 bounded below, n = 5 has no ground state; n = 4 is a one-line ring identity, and no lowest negative level exists at any pull; the floor under the energies, pointwise in r: −1/4 for n = 3, 0 for n = 4 at or under critical pull | e′ = −e/2, e″ = e/4, the integral scalings; **not checked**: u(0) = 0 and that u is normalizable, the numerical eigenvalues in `derived.json`, and integrating the floor inequality (edge terms vanish), which is what makes −1/4 the lowest |
| d3 atomic scales | the αβ scalings for every value of the constants; three `derived.json` rows to 1e-12 | the Bohr formulas |
| d5 table end | 137 ≤ 1/α < 138 and the Z_cr bound; the fission test decided for Z = 1…135 in its right-hand form, and that form is exact for an A with f(A) = Z | the Z_cr rule and liquid-drop coefficients (definitions); **not in Lean**: that such an A exists for every Z (true, f is strictly increasing from 0, but not stated), and `table_length_ours` is `min 169 134` on literals, not chained to the other two, so "L = 134" is not one chained proof |
| d6 star window | 0.233, 0.330, 0.503 and 6.94e-5 | each paper's condition and constant |
| d7 Landauer | 0.0179 eV | ln 2 between 0.693147 and 0.693148 |
| d9 hydrogen | the stability rule, 2.01 × ours (0.01466), band 1.48–2.73 | Q, E and their errors |
| d10 Λ galaxies | 411, 2.17, 189, and the old 57.5 | the bound's form, δ, z, Ω_m |
| d11 Λ < 0 lifetime | 14.51, 17.53, x ≥ −7.09, x ≥ −53.9 | the Friedmann solution; π between 3.14159 and 3.14160 |
| us27 arrow of time | not here: it is a simulation run, approved by reproduction (the gate), not by proof | |

## Measured numbers

`AtlasRules/Measured/` uses the ranges on real cards. A source is cited for what it reports: a value
and a standard uncertainty. "The true value lies within k uncertainties" is more than the source
says, so where a theorem needs it, it is a separate hypothesis with k in the statement. A formula
being *outside* the range needs no such assumption.

| | Checked by Lean | Still assumed or imported |
|---|---|---|
| `Hydrogen.verdict` (d9) | the card's rule over the whole 1σ box: stable for every allowed Q and E below 1.482 × our α, unstable for every one above 2.731 × | Q, E and errors (`borsanyi2015`); Q and E within 1σ; linear scaling; mₑ |
| `Alpha.z_dirac` (d5) | ⌊1/α⌋ = 137 anywhere within a million uncertainties of CODATA 2022 | the CODATA value; that Z_Dirac is ⌊1/α⌋ |
| `Alpha.eddington_outside`, `wyler_outside`, `pi_sum_outside` | 136 and 137, Wyler's formula, and 4π³ + π² + π miss CODATA 2022 by more than 1,000,000, 3,800 and 14,000 uncertainties | the CODATA value; π between 3.14159265 and 3.14159266; Wyler's formula as published (not cited) |
| `Alpha.bench_band_from_sources`, `wyler_fails_bench` | the bench's `c.alpha-value` band is exactly five uncertainties around four measurements, and rejects Wyler | the four measurements; the choice of five |
| `Alpha.cesium_rubidium_conflict` | no value is within four uncertainties of both the cesium and the rubidium result | the two measurements |

`test_bench_alpha_band_is_the_one_lean_proves` fails if the bench's band and Lean's ever differ.
`Alpha.z_dirac` is not bound to the d5 link yet: the link does not list `codata2022` as a source.

Small finding: README d10's old value "125 / 2.17 ≈ 57.5" holds with the unrounded ratio
0.685/0.315 = 2.1746; 125/2.17 itself is 57.6. The number is right; the displayed divisor is rounded.

## What a machine can approve today, and what it cannot

**Can, without a person:** that the checker implements the weakest-link and question rules the
proofs describe (the rule is proved; the implementation is cross-checked against the Python
validator on the real cards and on every cap rule, on every CI run); that a derivation's numbers and
algebra follow from its declared inputs and definitions (nine of ten here).

**Enforcement is still `python3 -m verify`.** A mis-graded typed record fails Validate; the Lean
lane reports the same flag but does not block, because its tests check that Lean and Python agree.
The Lean lane is a second implementation plus proofs about the rule, not the gate.

**Cannot yet:** that an imported input is true or correctly cited (that stays with the sources
check and the reviewing seats); calculus steps (assumed until Mathlib is added); numerical results
such as eigenvalue scans and simulations (need verified numerics, or reproduction by the gate);
and whether a formal statement says what the card means in words.

## Proposed next steps

1. **Bind DERIVED to Lean.** *Started.* A DERIVED or DERIVED-UNDER-ASSUMPTION link names the
   theorems that check it, each with what it shows and its `inputs` (the link's source ids whose
   content enters as a definition or hypothesis):
   `lean: [{theorem: Atlas.Derivations.D5.z_fis_ours, shows: "...", inputs: [derive.d5, rohlf1994]}]`.
   `python3 -m verify` requires each theorem to be declared and each input to be one of the link's
   sources; `test_bound_theorems_build_on_standard_axioms_only` has Lean print each theorem's axioms
   and fails on anything beyond the standard three, and `test_bound_theorems_cite_exactly_their_declared_inputs`
   requires the sources a theorem cites through `Cites` to be exactly its declared non-`derive.*`
   inputs, in both directions. Nine links are bound (d1, d2, d3, d5, d6, d7, d9, d10, and Silk damping); every
   bound theorem that rests on a source (d5, d6, d7, d9, d10) now takes it as a `Cites`
   hypothesis, and d1, d2 and d3 rest on none. So the match of a hypothesis to its source is
   checked by machine. What a reviewer still reads is whether the cited proposition says what the
   source says, and the values that stay definitions from derive.py (α₀, mₑ, β₀, the valley of
   stability); the model rules above are still definitions, not hypotheses. A binding never raises a label or marks a link
   checked; `l.s01a.toy-arrow` (us27, a simulation) stays unbound.
2. **Add Mathlib** to prove the calculus hypotheses (d1, d2, d11) and the irrational bounds (ln 2, π).
3. **Type the six legacy refs** so the weakest-link flags become enforced errors or go away.
4. **Verified numerics** for results like d2's eigenvalues. Interval arithmetic for formulas is in
   `Interval.lean`; an eigenvalue scan also needs a proved bound on the integration error.

Why core Lean first: it builds in seconds with no large download, and it keeps outside facts
visible as hypotheses or named definitions, which matches the Atlas's own IMPORTED / ASSUMED /
DERIVED labels.
