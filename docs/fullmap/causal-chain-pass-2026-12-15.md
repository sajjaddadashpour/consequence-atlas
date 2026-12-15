# Attempts on the causal chain: first pass (2026-12-15)

Review ledger for the `explains` pointers, the new question files, the atlas-link plain blocks and the orphan links added in this change. Everything here is a first draft for the field seats. Nothing in it changes a label or a verdict.

## What changed

- `explains` (new, optional, in `schema/attempt.schema.json`): 154 pointers from 133 attempts to the stages, dials and atlas links they offer to explain. 58 are `in-record` (the attempt's own statement already says it) and 96 are `guess` (from general knowledge of the program, not yet checked against a source). `verify` checks that every target is a stage, dial or atlas link. The full map draws them as `attempt-explains`, class thematic: a pointer, not a causal claim.
- `plain` blocks on the 24 atlas links that had none, written only from each link's own notes and cited sources. Each says `written_by: Claude (first draft ...)`.
- 43 question files in `atlas/questions/` for the rival sets that had none. The statement restates each question card; `asks` is a first reading for the field seat.
- `related` links on 136 orphan tests and ideas, plus `explains` on 10 of them. Orphans in the full map: 188 before, 31 after.

## Pointers by target

Basis in brackets. A reviewer can drop any `guess` that does not hold; promote it to `in-record` only by citing a source in the attempt file.

- **s00.rules** (17): `a.prog.anthropic` (guess), `a.prog.cellular-automaton-universe` (guess), `a.prog.cfs` (guess), `a.prog.cns` (guess), `a.prog.e8-lisi` (guess), `a.prog.einstein-uft` (guess), `a.prog.eternal-inflation` (guess), `a.prog.geometric-unity` (guess), `a.prog.landscape` (guess), `a.prog.muh` (guess), `a.prog.ncg-sm` (guess), `a.prog.simulation` (guess), `a.prog.string-net` (guess), `a.prog.string-theory` (guess), `a.prog.thooft-ca` (guess), `a.prog.weyl-1918` (guess), `a.prog.wolfram` (guess)
- **s01.predictable-laws** (2): `a.prog.chronology-protection` (guess), `a.prog.cosmic-censorship` (guess)
- **s03.orbits-atoms-gravity** (5): `a.prog.analog-gravity` (rec), `a.prog.entanglement-spacetime` (guess), `a.prog.entropic-gravity` (rec), `a.prog.induced-gravity` (rec), `a.prog.jacobson-thermo` (rec)
- **s04.stable-atoms** (2): `a.prog.proton-decay` (guess), `a.prog.yang-mills-gap` (guess)
- **s07g.galaxies** (41): `a.prog.aest` (guess), `a.prog.asymmetric-dm` (guess), `a.prog.atomic-dm` (guess), `a.prog.axion-dm` (guess), `a.prog.bullet-cluster` (rec), `a.prog.chaotic-phi2` (guess), `a.prog.cosmic-strings` (guess), `a.prog.cyclic` (guess), `a.prog.dark-photon` (guess), `a.prog.dynamical-dm` (guess), `a.prog.ekpyrotic` (guess), `a.prog.emergent-gravity-dm` (guess), `a.prog.encyclopaedia-inflationaris` (guess), `a.prog.freeze-in` (guess), `a.prog.fuzzy-dm` (rec), `a.prog.higgs-inflation` (guess), `a.prog.hot-dm` (rec), `a.prog.hybrid-inflation` (guess), `a.prog.kk-dm` (guess), `a.prog.lqc-bounce` (guess), `a.prog.macho` (rec), `a.prog.matter-bounce` (guess), `a.prog.mog` (rec), `a.prog.mond` (rec), `a.prog.natural-inflation` (guess), `a.prog.new-inflation` (guess), `a.prog.old-inflation` (guess), `a.prog.pbh-dm` (guess), `a.prog.plasma-cosmology` (rec), `a.prog.pre-big-bang` (guess), `a.prog.quark-nuggets` (guess), `a.prog.sidm` (rec), `a.prog.small-scale-lcdm` (guess), `a.prog.starobinsky` (guess), `a.prog.sterile-nu-dm` (guess), `a.prog.string-gas` (guess), `a.prog.superfluid-dm` (rec), `a.prog.teves` (guess), `a.prog.warm-dm` (rec), `a.prog.wimp` (guess), `a.test.slateb` (guess)
- **s10.records** (2): `a.prog.constructor-theory` (guess), `a.prog.quantum-darwinism` (rec)
- **s12.minds** (5): `a.idea.menu-39` (rec), `a.prog.consciousness-collapse` (rec), `a.prog.iit` (rec), `a.prog.many-minds` (rec), `a.prog.orch-or` (rec)
- **strong** (8): `a.prog.f-theory-gut` (guess), `a.prog.flipped-su5` (guess), `a.prog.ncg-sm` (guess), `a.prog.pati-salam` (guess), `a.prog.so10` (guess), `a.prog.su5` (rec), `a.prog.susy-gut` (rec), `a.prog.yang-mills-gap` (rec)
- **alpha** (14): `a.idea.maze-r17` (rec), `a.idea.menu-09` (rec), `a.prog.alpha-dipole` (rec), `a.prog.eddington` (rec), `a.prog.f-theory-gut` (guess), `a.prog.flipped-su5` (guess), `a.prog.kaluza-klein` (guess), `a.prog.ncg-sm` (guess), `a.prog.so10` (guess), `a.prog.su5` (rec), `a.prog.susy-gut` (rec), `a.prog.varying-constants` (rec), `a.prog.vsl` (guess), `a.test.p17-seeds` (rec)
- **arrow** (10): `a.idea.menu-42` (rec), `a.prog.absorber-theory` (guess), `a.prog.arrow-of-time` (rec), `a.prog.boltzmann-brains` (guess), `a.prog.ccc` (guess), `a.prog.cpt-universe` (guess), `a.prog.hartle-hawking` (guess), `a.prog.past-hypothesis` (rec), `a.prog.vilenkin-tunneling` (guess), `a.prog.weyl-curvature` (rec)
- **beta** (11): `a.prog.composite-higgs` (guess), `a.prog.eddington` (guess), `a.prog.heim` (guess), `a.prog.koide` (rec), `a.prog.mssm` (guess), `a.prog.relaxion` (guess), `a.prog.technicolor` (guess), `a.prog.varying-constants` (rec), `a.prog.yang-mills-gap` (guess), `a.test.forge-mu-settling-h2` (rec), `a.test.p17-seeds` (rec)
- **cosmological-constant** (22): `a.idea.menu-25` (rec), `a.prog.backreaction` (rec), `a.prog.bigravity` (guess), `a.prog.bousso-polchinski` (rec), `a.prog.causal-sets` (rec), `a.prog.ccbh` (guess), `a.prog.chaplygin` (guess), `a.prog.dgp` (guess), `a.prog.f-r` (guess), `a.prog.holographic-de` (rec), `a.prog.k-essence` (guess), `a.prog.kklt` (guess), `a.prog.lambda` (rec), `a.prog.landscape` (rec), `a.prog.massive-gravity` (rec), `a.prog.phantom` (rec), `a.prog.quintessence` (guess), `a.prog.sequestering` (rec), `a.prog.swampland` (guess), `a.prog.unimodular` (rec), `a.prog.weinberg-lambda` (rec), `a.test.forge-0100-cardinal-lambda` (rec)
- **dimensions** (8): `a.prog.add` (rec), `a.prog.causal-sets` (guess), `a.prog.cdt` (guess), `a.prog.kaluza-klein` (guess), `a.prog.rs` (rec), `a.prog.string-gas` (rec), `a.prog.string-theory` (guess), `a.prog.ued` (rec)
- **l.s01.hyperbolic-laws** (3): `a.prog.chronology-protection` (guess), `a.prog.cosmic-censorship` (guess), `a.prog.problem-of-time` (guess)
- **l.s07g.lambda-galaxies** (1): `a.prog.weinberg-lambda` (rec)
- **l.s08.pp-chain** (1): `a.prog.solar-nu-oscillation` (guess)
- **l.s10.past-traces** (1): `a.prog.past-hypothesis` (guess)
- **l.s11.lambda-lifetime** (1): `a.idea.menu-36` (rec)

## Gaps the mapping exposed

These programs have no stage or dial to point at, so they stay unlinked to the chain for now. Each is a candidate for a new stage or dial, which is a team decision, not part of this change.

- **Matter outlives antimatter.** Leptogenesis, electroweak and GUT baryogenesis, Affleck-Dine, the Sakharov conditions and asymmetric dark matter explain why there is matter at all. No stage says 'matter exists'; s04 (stable atoms) silently assumes it.
- **Initial conditions.** Inflation, bounces and no-boundary proposals are linked to s07g (seeds of galaxies) and the arrow dial, but the chain has no stage or dial for flatness, horizon size or the fluctuation amplitude Q (test slate B tried Q as a dial).
- **Strong CP angle.** Peccei-Quinn axion, Nelson-Barr and the massless up quark explain why the strong CP angle is near zero. The `strong` dial is a change of coupling, not that angle.
- **Neutrino masses and the weak scale.** Seesaw models and 0nubb, and most of the hierarchy programs, act on quantities with no dial. The hierarchy programs point at `beta` only as guesses (the weak scale sets the electron mass through the Higgs).
- **Black-hole information and quantum foundations.** Page curve, islands, firewall, many-worlds, Bohm and others bear on no stage. That is honest: the chain is about which universes allow carers, and these programs do not move a dial.

## Orphan links

`named`: the record's own text names the target or its series label (a T-number, a menu item, D3, B1). `guess`: chosen from the topic, to be confirmed.

| attempt | related to | basis | why |
|---|---|---|---|
| `a.idea.f-shared-copy-decay-def` | `a.test.f-d3-copy-decay` | named | names D3 |
| `a.idea.f-shared-copy-decay-def` | `a.test.f-b1-qbeta` | named | names B1 |
| `a.idea.maze-r17` | `a.prog.varying-constants` | named | claims a drift of the fine-structure constant |
| `a.idea.maze-r19` | `x.attempt.dark-matter-composition-question` | named | claims a dark-matter state |
| `a.idea.menu-01` | `x.physics.negative-numass-question` | named | mirror partner vs real negative mass; neutrino mass sum |
| `a.idea.menu-09` | `a.test.forge-settling-laws` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-18` | `a.test.forge-two-arrow-consciousness` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-26` | `a.test.forge-settling-laws` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-29` | `a.test.forge-self-prediction` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-30` | `a.test.forge-fading-channel` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-31` | `a.test.forge-stillness-curve` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-32` | `a.test.forge-real-market` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-33` | `a.test.forge-descent-regimes` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-35` | `a.test.forge-stars-partner` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-36` | `a.test.forge-stars-partner` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-37` | `a.idea.menu-01` | guess | same mirror-partner neutrino-mass decision |
| `a.idea.menu-38` | `x.biology.element-ranks-sun-crust` | guess | element ledger; that crosslink ranks elements |
| `a.idea.menu-40` | `a.test.audit-17` | guess | loop holonomy; audit-17 covers the torus and winding language |
| `a.idea.menu-41` | `prr.a1-directional-alphabet` | named | pure plus-or-minus-one fields are the A1 alphabet |
| `a.idea.menu-44` | `a.test.forge-three-layers` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-45` | `a.test.forge-three-layers` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.idea.menu-46` | `a.test.forge-three-layers` | guess | program-steers-sensor follows up the three-layers sensor result |
| `a.idea.menu-47` | `a.test.forge-three-layers` | named | the menu item names this run (T-number, menu 28, three layers, two arrows or settling) |
| `a.test.align-v2` | `a.test.align-v1` | named | next version of the same alignment-checker series |
| `a.test.align-v3` | `a.test.align-v2` | named | next version of the same alignment-checker series |
| `a.test.align-v4` | `a.test.align-v3` | named | next version of the same alignment-checker series |
| `a.test.align-v5` | `a.test.align-v4` | named | next version of the same alignment-checker series |
| `a.test.align-v6` | `a.test.align-v5` | named | next version of the same alignment-checker series |
| `a.test.audit-01` | `prr.a1-directional-alphabet` | named | the audited statement is this PRR meaning's own wording |
| `a.test.audit-02` | `prr.a2-no-absolute-nothing` | named | the audited statement is this PRR meaning's own wording |
| `a.test.audit-03` | `prr.d1-potential` | named | the audited statement is this PRR meaning's own wording |
| `a.test.audit-04` | `prr.d2-mirroring` | named | the audited statement is this PRR meaning's own wording |
| `a.test.audit-05` | `prr.d2-mirroring` | named | the audited statement is this PRR meaning's own wording |
| `a.test.audit-06` | `prr.d3-relative-persistence` | named | the audited statement is this PRR meaning's own wording |
| `a.test.audit-07` | `prr.d4-sustaining-chain` | named | the audited statement is this PRR meaning's own wording |
| `a.test.audit-08` | `prr.d5-prism` | named | the audited statement is this PRR meaning's own wording |
| `a.test.audit-09` | `prr.d5-prism` | guess | the audited statement is this PRR meaning's own wording |
| `a.test.audit-10` | `prr.d6-local-i` | named | the audited statement is this PRR meaning's own wording |
| `a.test.audit-11` | `prr.d1-potential` | guess | the audited statement is this PRR meaning's own wording |
| `a.test.audit-12` | `a.test.p17-seeds` | named | both test the earlier public PRR seeds |
| `a.test.audit-13` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-14` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-15` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-16` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-17` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-18` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-19` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-20` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-21` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-22` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-23` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-24` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-25` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-26` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-27` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-28` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-29` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-30` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-31` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-32` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-33` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-34` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-35` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-36` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-37` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-38` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-39` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-40` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-40` | `a.test.audit-50` | guess | overall reading of the scaffold built on the audit-50 starting claim |
| `a.test.audit-41` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-42` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-43` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.audit-44` | `x.prr.su3-y-confinement-challenge` | guess | colour and confinement claims, which that crosslink challenges |
| `a.test.audit-45` | `x.prr.su3-y-confinement-challenge` | guess | colour and confinement claims, which that crosslink challenges |
| `a.test.audit-46` | `x.prr.su3-y-confinement-challenge` | guess | colour and confinement claims, which that crosslink challenges |
| `a.test.audit-47` | `x.prr.su3-y-confinement-challenge` | guess | colour and confinement claims, which that crosslink challenges |
| `a.test.audit-48` | `a.test.p01-linking-energy` | named | same keV linking-energy formula |
| `a.test.audit-49` | `a.test.p01-linking-energy` | named | same keV linking-energy formula |
| `a.test.audit-50` | `prr.a1-directional-alphabet` | guess | the 'two statements' the scaffold rests on (read as A1 and A2) |
| `a.test.audit-50` | `prr.a2-no-absolute-nothing` | guess | the 'two statements' the scaffold rests on (read as A1 and A2) |
| `a.test.audit-51` | `a.test.audit-40` | guess | a step of the PRR scaffold; audit-40 is the audit's overall reading of the scaffold |
| `a.test.f-c4b-dna-ph` | `a.test.forge-0100-dna-bone-clock` | named | both are the Chemist C4 DNA decay clock |
| `a.test.f-life-index` | `x.biology.element-ranks-sun-crust` | guess | element abundance in the body |
| `a.test.f-manuscript-copy-loss` | `a.idea.f-shared-copy-decay-def` | guess | copy-loss law of the shared copy-vs-decay definition |
| `a.test.f-olson-states` | `a.test.f-olson-score` | named | same Olson claim on US states |
| `a.test.f-projection-chain` | `a.prog.holographic-principle` | guess | information as a projection to a lower-dimensional layer |
| `a.test.f-tb5` | `a.test.f-b5` | named | T-B5 is the follow-up of B5 |
| `a.test.forge-0100-cardinal-lambda` | `x.physics.dark-energy-question` | named | dark-energy scale |
| `a.test.forge-0100-dna-bone-clock` | `a.test.f-d3-copy-decay` | named | 'item 1 falsifier': room item 1 is D3 copy-vs-decay |
| `a.test.forge-1920-kl-wcurve` | `a.test.f-zollman` | named | anomaly-weight w-curve from the Zollman rerun |
| `a.test.forge-1935-forgetting` | `a.test.f-zollman` | named | transfer to the Zollman engine |
| `a.test.forge-ca-readback` | `a.test.forge-patternogenesis` | named | readback horizon |
| `a.test.forge-cmb-readback` | `a.test.forge-patternogenesis` | named | readback horizon |
| `a.test.forge-contrast-tagging` | `a.test.forge-patternogenesis` | guess | same information-readback series |
| `a.test.forge-mu-settling-h2` | `a.test.forge-settling-laws` | named | settling law |
| `a.test.forge-mu-settling-h2` | `x.chemistry.mu-variation-molecules` | named | mu measured with molecules |
| `a.test.forge-nonlinear-arrows` | `a.test.forge-two-arrow-consciousness` | guess | follow-up run (T13-T15, T34) of the two-arrow programme |
| `a.test.forge-present-binding` | `a.test.forge-two-arrow-consciousness` | guess | follow-up run (T13-T15, T34) of the two-arrow programme |
| `a.test.forge-real-market` | `a.test.forge-two-arrow-consciousness` | named | uses the two-arrow score |
| `a.test.forge-self-prediction` | `a.test.forge-two-arrow-consciousness` | guess | follow-up run (T13-T15, T34) of the two-arrow programme |
| `a.test.forge-sign-flip-exchange` | `x.physics.dark-energy-question` | named | dark matter to dark energy exchange |
| `a.test.forge-stars-partner` | `x.physics.dark-energy-question` | named | dark component next to Lambda |
| `a.test.forge-stillness-curve` | `a.test.forge-two-arrow-consciousness` | guess | follow-up run (T13-T15, T34) of the two-arrow programme |
| `a.test.forge-switch-on-laws` | `a.test.forge-settling-laws` | named | compared against smooth settling |
| `a.test.forge-three-layers` | `x.cross.awareness-measure-question` | guess | a test of a consciousness measure |
| `a.test.maze-r10` | `prr.d2-mirroring` | named | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r11` | `prr.d1-potential` | named | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r12` | `prr.d5-prism` | guess | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r13` | `prr.d3-relative-persistence` | guess | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r14` | `a.test.maze-r13` | named | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r15` | `prr.d2-mirroring` | guess | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r16` | `prr.d3-relative-persistence` | guess | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r18` | `a.test.p11-gravity-region` | guess | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r2` | `prr.a2-no-absolute-nothing` | named | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r3` | `prr.d2-mirroring` | named | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r4` | `prr.a1-directional-alphabet` | named | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r5` | `prr.d5-prism` | named | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r6` | `prr.d4-sustaining-chain` | named | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r7` | `prr.d3-relative-persistence` | guess | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r8` | `prr.a1-directional-alphabet` | named | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.maze-r9` | `prr.d2-mirroring` | named | the route's own starting meaning (A1/A2/D1-D5) or sibling route |
| `a.test.p09-gamma-cosmo` | `x.physics.cosmic-birefringence-question` | guess | CMB polarisation |
| `a.test.p10-photon-region` | `prr.a1-directional-alphabet` | named | PRR alphabet |
| `a.test.p10-photon-region` | `prr.d2-mirroring` | named | PRR mirroring |
| `a.test.p11-gravity-region` | `a.prog.antimatter-gravity` | named | antigravity for antimatter |
| `a.test.p11-gravity-region` | `a.prog.dirac-lnh` | named | Dirac's varying G |
| `a.test.p12-toy-universe` | `prr.d2-mirroring` | named | PRR mirroring |
| `a.test.p12-toy-universe` | `prr.d3-relative-persistence` | named | leak and reading (D3) |
| `a.test.p13-attention-coupling` | `a.prog.consciousness-collapse` | guess | attention acting on a quantum system |
| `a.test.p14-graded` | `a.prog.iit` | guess | graded integration |
| `a.test.p15-pin-friction` | `a.prog.consciousness-collapse` | guess | consciousness pinning a quantum phase |
| `a.test.p18-feedback` | `a.test.p12-toy-universe` | guess | same R-series PRR toy universes |
| `a.test.p19-cont` | `a.test.p12-toy-universe` | guess | same R-series PRR toy universes |
| `a.test.p21-energy-axiom` | `a.prog.qm-reconstruction` | named | selects quantum theory among GPTs |
| `a.test.p21-energy-axiom` | `a.test.p20-engine-uniqueness` | guess | same PRR-picks-quantum-theory question |
| `a.test.p23-sweep-100` | `prr.a1-directional-alphabet` | named | lists the PRR fundamentals swept |
| `a.test.p23-sweep-100` | `prr.a2-no-absolute-nothing` | named | lists the PRR fundamentals swept |
| `a.test.p23-sweep-100` | `prr.d2-mirroring` | named | lists the PRR fundamentals swept |
| `a.test.p23-sweep-100` | `prr.d3-relative-persistence` | named | lists the PRR fundamentals swept |
| `a.test.p24-starter-v2-core` | `a.test.p23-sweep-100` | named | Universe Starter v2 after the 100-run sweep |
| `a.test.pnp-v2` | `a.test.pnp-v1` | named | next version of the same truth-matrix series |
| `a.test.pnp-v3` | `a.test.pnp-v2` | named | next version of the same truth-matrix series |
| `a.test.pnp-v4` | `a.test.pnp-v3` | named | next version of the same truth-matrix series |
| `a.test.pnp-v4` | `x.hist.treewidth-loops-hardness` | guess | v4 tests loopiness, the treewidth hypothesis that crosslink states |
| `a.test.pnp-v5` | `a.test.pnp-v4` | named | next version of the same truth-matrix series |
| `a.test.pnp-v5` | `x.hist.missing-records-recoverability` | named | that crosslink reports the truth-matrix v5 result |
| `a.test.sat-scale-v1` | `a.test.pnp-v1` | named | same area (complexity of the past); asks whether true records make the past easy |
| `a.test.slateb` | `a.test.slatec` | guess | same test-slate series |
| `a.test.slated` | `a.test.slatec` | guess | same test-slate series |

## Still orphaned (31)

- 25 Universe Starter cards and dead-ends (`cards/`, `dead-ends/`). These are engine run records; linking them should come from the engine (parent or nearest fields), not by hand.
- 5 tests with no fitting hub yet: `a.test.f-item19` (Nile floods vs eruptions), `a.test.f-anhedonia`, `a.test.forge-0100-alphas-r-ratio` (a measurement of the strong coupling; measuring a dial is not explaining it), `a.test.forge-0100-failed-sn-10msun`, `a.test.forge-0100-magic-forces`.
- `a.idea.maze-r20` (hybrid-chamber power claim): nothing on the atlas bears on it.
