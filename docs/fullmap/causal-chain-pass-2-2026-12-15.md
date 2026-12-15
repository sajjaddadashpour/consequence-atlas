# Causal chain, second pass (2026-12-15)

Review ledger for the second pass on the full causality map. Everything here is Claude's first draft (`written_by: Claude (first draft, 2026-12-15; field owner to check)`, crosslinks `proposed_by: claude`). No existing label or verdict was changed. The first pass is in `causal-chain-pass-2026-12-15.md`.

## Result

| measure | before (main e1c07c0) | after |
|---|---|---|
| records on the full map | 1521 | 1546 |
| relations | 6014 | 6221 |
| orphans | 31 | 0 |
| separate pieces | 56 | 25 |
| dials | 6 | 12 |
| `explains` pointers drawn | 154 | 240 |
| lineage edges in files | 220 | 255 |
| field pairs with no relation | 31 | 15 |

A visual of the map (metro diagram of stages and dials, attempt family trees, field-pair grid) was published as a private claude.ai artifact for the owner; it is not part of the repo.

## 1. The 28 programs from PR 100

Every one now has at least one lineage edge or `explains` pointer. Lineage edges (35, on the new programs or on the older program they connect to):

- `standard` (textbook history, no checked source attached): born-infeld from mie-1912; string-theory reduces to born-infeld (D-brane action); heterotic from string-theory and reduces to e6-gut; e6-gut reduces to so10 and to trinification, shares proton decay with so10; einstein-rosen-particle from einstein-uft; geometrodynamics from einstein-rosen-particle; er-epr from einstein-rosen-particle; wheeler-dewitt from geometrodynamics; lqg, problem-of-time and hartle-hawking from wheeler-dewitt; helon from preons and lqg; hilbert-1915 from mie-1912; ikkt from string-theory; kelvin-vortex-atom from aether; many-interacting-worlds from bohmian; asymptotic-safety, quadratic-gravity and supergravity-n8 from perturbative-qg; cdt and spin-foams from regge-calculus; schrodinger-affine from einstein-uft; dsr from snyder; tensor-network-spacetime from ads-cft.
- `cited`: perturbative-qg killed by the Goroff-Sagnotti two-loop divergence (evidence_kind theorem, source reg.perturbative-qg).
- `guess` (each has a `note`): heisenberg-spinor from mie-1912; higher-spin from string-theory (tensionless limit, a conjecture); invariant-set from superdeterminism; process-physics shares the preferred-frame claim with aether; schmidhuber shares "all computable structures exist" with muh; trace-dynamics shares objective collapse with csl.

Not done: octonions, tgd, scale-relativity, sed, snyder (as child) have no parent in the tree that I could defend. Eight KILLED programs from the sweep (born-infeld, einstein-rosen-particle, geometrodynamics, heisenberg-spinor, hilbert-1915, kelvin-vortex-atom, mie-1912, schrodinger-affine) still have no `killed-by`: they were abandoned on theoretical grounds, not by one result with a source, so the validator warning stays.

`explains` on 24 of the 28 (pointer, not a causal claim). The four quantum-foundations programs (invariant-set, many-interacting-worlds, trace-dynamics, and sed except for its atom-stability pointer) bear on no stage, as the first pass found for that area.

## 2. Six new dials

The first pass listed quantities that programs explain but that had no stage or dial. They are now dials in `dials/`, each with a `plain` block and a `notes` line saying it has no atlas link yet:

| dial | what | sources (checked on arXiv) |
|---|---|---|
| `baryon-asymmetry` | matter left over after antimatter, eta / eta_ours | planck2018, hogan2000, tegmark2006 (new) |
| `fluctuation-amplitude` | size of the early density ripples, Q / Q_ours | tegmark-rees1998 (new), tegmark2006, planck2018 |
| `spatial-curvature` | Omega_k (flatness) | planck2018, freivogel2006 (new) |
| `strong-cp-angle` | theta-bar | ubaldi2010 (new) |
| `weak-scale` | Higgs vacuum value, v / v_ours | agrawal1998 (new), hogan2000 |
| `neutrino-mass` | sum of neutrino masses, eV | tegmark-vilenkin-pogosian2005 (new), planck2018 |

They are "open dials": no link has a window on them, so the engine and playground ignore them (the playground reads only the dials in `site/engine/atlas.js`). Writing a link that gives one a window is the next real step; test slate B already ran Q offline.

To carry text, `schema/dial.schema.json` now allows `notes` and `plain`, `verify/plain.py` counts dials as a plain kind, `site/build.py` copies both into `data/index.json`, and the six older dials also got a `plain` block. `verify/tests/test_graph.py` and `test_site.py` now expect 12 dials.

57 `explains` pointers attach programs to the new dials (baryogenesis family, inflation and bounce models, the axion and Nelson-Barr, hierarchy programs, seesaw models), plus test slate B to `fluctuation-amplitude`. In-record where the program's statement says it, guess otherwise.

## 3. The last 31 orphans

Experiment cards are hash-locked, so no card file was edited. The links are on the attempt side:

- All 25 Universe Starter cards and dead-ends: `related` on `a.test.p23-sweep-100` (guess: the cards are "legacy conversions from the v3 100-origin sweep"; whether that is the same sweep as p23 needs the engine owner).
- Topical program links (all guess unless said): cns to cosmological-natural-selection (named), boltzmann-brains to boltzmann-bubble, arrow-of-time to broken-time-reversal, quantum-darwinism to decoherence-dawn and watching-as-dephasing, copenhagen to measurement-first, past-hypothesis to packed-gas and echo-universe, cellular-automaton-universe to day-and-night and majority-mirror, kelvin-vortex-atom to knotted-origin and vortex-gas-genesis, it-from-bit to gas-of-bits.
- `a.test.forge-0100-alphas-r-ratio` to susy-gut and the gauge-unification question (guess: a precise strong coupling is an input to the unification test).
- `a.test.forge-0100-magic-forces` to the gauge-unification question (guess: both turn on the weak mixing angle).
- `a.test.forge-0100-failed-sn-10msun` to pbh-dm (guess: both read the black-hole mass spectrum from gravitational-wave detections).
- `a.test.f-item19` to `x.hist.lalia-536` (guess: volcanic cooling and its social effects).
- `a.test.f-anhedonia` is linked from the new crosslink `x.computing.dopamine-td-error`.
- `a.idea.maze-r20` to `a.idea.maze-r19` (named: same Maze series).

## 4. Field pairs

18 new crosslinks, one per pair, each with a verified source and a plain block. All 18 start at CONJECTURE on the owner's decision (2026-12-15). The column below is Claude's first reading; any higher label waits for a field owner to check the source.

| pair | card | Claude's first reading |
|---|---|---|
| mathematics x physics | `x.mathematics.wigner-particles-as-representations` | ESTABLISHED |
| computing x physics | `x.computing.landauer-erasure-heat` | ESTABLISHED |
| computing x mathematics | `x.computing.turing-undecidability` | ESTABLISHED |
| mathematics x philosophy | `x.mathematics.godel-incompleteness-formalism` | ESTABLISHED |
| biology x mathematics | `x.biology.turing-patterns-development` | MAINSTREAM-HYPOTHESIS |
| climate x mathematics | `x.climate.lorenz-chaos-predictability` | ESTABLISHED |
| computing x climate | `x.computing.nwp-computing-skill` | MAINSTREAM-HYPOTHESIS |
| chemistry x climate | `x.chemistry.cfc-ozone-depletion` | ESTABLISHED |
| economics x mathematics | `x.economics.nash-fixed-point-equilibrium` | ESTABLISHED |
| biology x economics | `x.biology.evolutionary-game-theory` | MAINSTREAM-HYPOTHESIS |
| chemistry x neuroscience | `x.chemistry.chemical-neurotransmission` | ESTABLISHED |
| neuroscience x physics | `x.neuroscience.hodgkin-huxley-action-potential` | ESTABLISHED |
| computing x neuroscience (was thin) | `x.computing.dopamine-td-error` | MAINSTREAM-HYPOTHESIS |
| economics x physics | `x.economics.econophysics-fat-tails` | MAINSTREAM-HYPOTHESIS |
| computing x philosophy | `x.computing.turing-test-machine-mind` | CONJECTURE |
| mathematics x religion | `x.mathematics.godel-ontological-proof-automated` | ESTABLISHED |
| computing x economics | `x.computing.nash-equilibrium-hardness` | ESTABLISHED |
| chemistry x mathematics | `x.chemistry.cayley-trees-isomers` | ESTABLISHED |

Still empty (15): biology x religion, chemistry x religion, climate x neuroscience, climate x philosophy, climate x prr, computing x religion, economics x prr, history x mathematics, history x neuroscience, mathematics x neuroscience, neuroscience x prr, neuroscience x religion, philosophy x prr, philosophy x religion, prr x religion. Most involve religion or PRR; a crosslink there should come from a real mechanism or source, not to fill a cell.
