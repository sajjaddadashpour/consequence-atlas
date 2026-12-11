# Atlas rules in Lean (first step of the checker language)

A small Lean 4 project (core Lean, no Mathlib) that states the Atlas's proof rules formally,
proves what they promise, runs on the real cards, and checks the arithmetic and algebra of the
in-repo derivations (`atlas/derivations/`). It builds in a few seconds.

    cd lean && lake build                      # rules, proofs, derivations, and the atlas-check binary
    lake env lean Audit.lean                   # axioms behind each headline theorem
    python3 -m verify.export_lean_input /tmp/records.json && .lake/build/bin/atlas-check /tmp/records.json
    python3 -m pytest -q verify/tests/test_lean_rules.py   # Lean and verify.weakest_link must agree

CI: `.github/workflows/lean.yml` builds the project, runs the axiom audit, and runs the agreement
test. A proof that does not check fails the build.

## What is proved (no gaps; only Lean's standard axioms)

| File | Statement |
|---|---|
| `Labels.lean` | The label vocabularies of `schema/label.schema.json` and `dependency_cap`. The strength axis is a total order. Anything off the strength axis caps a dependent at CONJECTURE or not at all. |
| `WeakestLink.lean` | **`weakest_link`**: if every edge passes the local check, a claim is no stronger than anything beneath it at any depth. **`no_cycle`**: a level certificate rules out `depends_on` cycles. **`answered_needs_established`** and **`unbacked_irrelevant`**: a question is answered only by an ESTABLISHED answer, and ruling rivals out never changes its status. |
| `Check.lean` | The checker `atlas-check` runs, line for line like `verify.weakest_link.analyse`. **`Check.sound`**: when it reports no flag, the global weakest-link promise holds for every chain in the real graph. |

On the repository today (main at 5adaa42) the Lean checker and `verify.weakest_link` give the same
answer: 6 flags (all on legacy untyped refs, which are report-only), 0 dead dependencies, 250
question-hub refs skipped, 33 uncapped and 2 capped cross-axis refs, 5 typed cards, the same status
for all 21 questions, and a valid level certificate (no cycle) for typed `depends_on`.

## The derivations

The three files in `atlas/derivations/` hold ten derivations. Each Lean file names what it
**assumes** (standard calculus that Mathlib would prove), what it **imports** (inputs cited on the
link) and what it **checks**. An irrational input (ln 2, π, a square root) enters as a number with
rational bounds, written as a hypothesis.

| | Checked by Lean | Still assumed or imported |
|---|---|---|
| d1 orbits | For every L ≠ 0: where V′ = 0, how many such points, and the sign of V″ there, for n = 1…5 (n = 5: r = 3/L², a maximum) | derivative rules and the second-derivative test |
| d2 ground states | −1/4 is an exact n = 3 eigenvalue; scaling: n = 3 bounded below, n = 5 has no ground state, n = 4 is the critical case | e′ = −e/2, the integral scalings; **not checked**: the numerical eigenvalues in `derived.json`, and that −1/4 is the lowest |
| d3 atomic scales | the αβ scalings for every value of the constants; three `derived.json` rows to 1e-12 | the Bohr formulas |
| d5 table end | Z_Dirac = 137, Z_cr = 169, Z_fis = 134 exactly, so L = 134; the exact form of derive.py's fission test | the Z_cr rule and liquid-drop coefficients |
| d6 star window | 0.233, 0.330, 0.503 and 6.94e-5 | each paper's condition and constant |
| d7 Landauer | 0.0179 eV | ln 2 between 0.693147 and 0.693148 |
| d9 hydrogen | the stability rule, 2.01 × ours (0.01466), band 1.48–2.73 | Q, E and their errors |
| d10 Λ galaxies | 411, 2.17, 189, and the old 57.5 | the bound's form, δ, z, Ω_m |
| d11 Λ < 0 lifetime | 14.51, 17.53, x ≥ −7.09, x ≥ −53.9 | the Friedmann solution; π between 3.14159 and 3.14160 |
| us27 arrow of time | not here: it is a simulation run, approved by reproduction (the gate), not by proof | |

Small finding: README d10's old value "125 / 2.17 ≈ 57.5" holds with the unrounded ratio
0.685/0.315 = 2.1746; 125/2.17 itself is 57.6. The number is right; the displayed divisor is rounded.

## What a machine can approve today, and what it cannot

**Can, without a person:** that labels obey the weakest-link and question rules across the whole
graph (proved sound, and cross-checked against the Python validator on every CI run); that a
derivation's numbers and algebra follow from its declared inputs (nine of ten here).

**Cannot yet:** that an imported input is true or correctly cited (that stays with the sources
check and the reviewing seats); calculus steps (assumed until Mathlib is added); numerical results
such as eigenvalue scans and simulations (need verified numerics, or reproduction by the gate);
and whether a formal statement says what the card means in words.

## Proposed next steps

1. **Bind DERIVED to Lean.** A link labelled DERIVED names its Lean theorem (`lean: D5.z_fis_ours`);
   the validator requires that the theorem exists, uses only standard axioms, and that each of its
   hypotheses matches an IMPORTED or ASSUMED source on the link. Then "DERIVED" means "checked by a
   machine from the listed inputs".
2. **Add Mathlib** to prove the calculus hypotheses (d1, d2, d11) and the irrational bounds (ln 2, π).
3. **Type the six legacy refs** so the weakest-link flags become enforced errors or go away.
4. **Verified numerics** (interval arithmetic) for results like d2's eigenvalues.

Why core Lean first: it builds in seconds with no large download, and it makes every outside fact
an explicit hypothesis, which matches the Atlas's own IMPORTED / ASSUMED / DERIVED labels.
