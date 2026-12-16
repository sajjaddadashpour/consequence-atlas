# Causal chain, fourth pass (2026-12-15)

Review ledger for the second pass on tying attempts to the causal chain. It builds on PR 99 (first pass) and PR 103 (passes two and three). All text is Claude's first draft (field owner to check). No label, verdict or existing pointer was changed.

## What this pass adds

**47 `explains` pointers on 43 programs** that had none: 38 `in-record` and 9 `guess`. Programs with no pointer go from 114 to 71. The 10 programs from the second sweep are included.

| target | programs | basis |
|---|---|---|
| `s03.orbits-atoms-gravity`, as an alternative account of gravity | brans-dicke, horndeski, chameleon, conformal-gravity, einstein-aether, einstein-cartan, teleparallel, semiclassical-gravity, postquantum-gravity, gie-test, graviweak, shape-dynamics, superfluid-vacuum, dirac-lnh | in-record |
| `s03.orbits-atoms-gravity`, as a road not taken | nordstrom, whitehead, yilmaz, ngt, le-sage | in-record (each is KILLED in its record) |
| `s03.orbits-atoms-gravity`, as the quantum completion of gravity | lqg, spin-foams, asymptotic-safety, quadratic-gravity, supergravity-n8, twistor, horava, infinite-derivative-gravity, ads-cft, agravity, euclidean-qg, tensor-models | in-record |
| the same, where the record does not say "gravity" | gft, bfss, holographic-principle, quantum-causal-histories, holographic-spacetime, quantum-graphity | guess |
| `dimensions` | multifractional, sugra-11d (in-record); quantum-graphity (guess) | |
| `s00.rules` | preons, gunaydin-gursey (in-record); sugra-11d (guess) | |
| `weak-scale` | agravity | in-record |
| `strong` | s-matrix-bootstrap | guess |
| `s07g.galaxies` | conformal-gravity | in-record |
| `s02.sharp-signals` | aether | in-record |

This follows the first pass's rule: quantum-gravity programs point at the gravity stage as its possible completion. The pointer says where an attempt bears on the chain. It does not say that the attempt succeeds.

`tools/intake_programs.py` writes a program file only when none exists, so these pointers survive a re-run.

## What still has no pointer (71 programs), and why

The chain has no node for these, so forcing a pointer would mislabel them.

- **Quantum foundations (22):** bohmian, copenhagen, many-worlds, grw, csl, qbism, superdeterminism and the rest. They are about how one definite outcome arises from quantum theory. No stage or dial covers that. The first pass reached the same conclusion.
- **Black holes and information (13):** firewall, page-curve, islands, fuzzball, soft-hair, remnants, strominger-vafa and others. The chain has no stage for black holes or for unitarity.
- **Anomalies and tests (about 20):** muon-g2, cdf-w, x17, flyby, pioneer, opera-ftl, cold-fusion, lithium-problem, hubble-tension, early-de, dark-flow, antimatter-gravity and others. These are claims about data, not explanations of a stage. hubble-tension and early-de would point at an expansion-rate dial if one existed.
- **Lorentz-violation programs and surveys:** liv, liv-review, sme, dsr, rainbow-gravity, clifton-review. They might bear on `l.s01.hyperbolic-laws`, a finite signal speed, but the link is weak.
- **Other cosmologies:** steady-state, qssc, tired-light, electric-universe. There is no stage for the hot big bang itself.

## Proposals for the owners (not made here)

1. **A "definite outcomes" node.** This would be a stage or dial for "measurements have single results," between `s01.predictable-laws` and `s10.records`. It would give the 22 quantum-foundations programs a place on the chain. Records need definite outcomes, so the node sits naturally there.
2. **A black-hole / unitarity node**, so the 13 black-hole programs and the information question attach to the chain.
3. **An expansion-rate (H0) dial** for the Hubble-tension programs.

Each would be a schema and engine change, so they are left for the field owners.

## Holes in the map, second pass

The map had 25 separate pieces before this pass and has 12 after it. There are still 0 orphans. Thirteen `related` ids were added, each resting on what the record already says:

| added to | ids | why |
|---|---|---|
| `a.prog.cosmic-strings` | c.v3o.013.chirality-seed, c.v3o.014.gauge-crystallization, c.v3o.071.gauge-fitness | Each card's `novelty.known_mechanism` names Kibble-Zurek defect formation, the mechanism behind cosmic strings. The program already relates to c.v3o.011.kibble-quench. |
| `a.prog.cellular-automaton-universe` | c.v3o.021, 035, 062, 080, 093 (Wolfram CA classes in `known_mechanism`), c.v3o.024.reversible-boot (seed: "the world booted as a reversible computer"), c.v3o.028.replicator-dawn (a HighLife CA rule) | They are toy cellular-automaton universes. The program already relates to c.v3o.097 and c.v3o.098. |
| `a.prog.past-hypothesis` | c.v3o.053.noisy-reversible | `known_mechanism`: relaxation from a low-entropy start. |
| `a.prog.quantum-darwinism` | c.v3o.045.quantum-handoff | Seed: "coherent early, classical late: dephasing switched on". This is a guess: the card is about decoherence, not about redundant records. |
| `a.test.audit-48` | a.test.audit-35 | audit-48's formula uses ħ_top, which audit-35 defines. |

No card file was edited. Experiment cards are gate-checked records, so the links sit on the attempt side.

The 11 small pieces that remain are the project's own tests and cards from other fields (alignment checkers, forge readbacks, two PRR meanings, the glitch-universe and entanglement-split card families). Joining them needs their owners to say what they relate to. `docs/fullmap/GAPS.md` is regenerated.
