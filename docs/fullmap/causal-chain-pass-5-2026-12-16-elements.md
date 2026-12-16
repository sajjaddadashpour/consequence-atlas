# Causal chain, fifth pass: from quarks to chemistry (2026-12-16)

Review ledger for the elements and chemistry pass. Sajjad found that the chain said almost nothing about how the elements were made, and asked for that part, with the quarks and their status, as the first step towards explaining the whole chain from zero. Background reading was an explainer from Grok, used only as a checklist of topics: every fact below comes from a primary source listed in `sources/sources.json`. All text is Claude's first draft (field owner to check). No existing label, verdict or window was changed.

## The chain, before and after

Before, the chain went from "non-relativistic, stable atoms" straight to "hydrogen, carbon and oxygen nuclei can hold together", then to stars, fusion and chemistry. It tested whether nuclei are stable, not where they come from, and fusion had no link into chemistry.

After (new stages in bold; order is the yaml `order`):

| order | stage | what it records |
|---|---|---|
| 4 | s03.orbits-atoms-gravity | unchanged |
| 5 | **s03q.quarks** | six quarks, three colours; all observed, none alone |
| 6 | **s03n.nucleons** | quarks locked into protons and neutrons (confinement) |
| 7 | s04.stable-atoms | unchanged |
| 8 | s05.hydrogen-table | now also requires s03n.nucleons |
| 9 | **s05a.first-elements** | hydrogen and helium in the first minutes (Big Bang nucleosynthesis) |
| 10 | **s05b.atoms-table** | neutral atoms (recombination) and the periodic table (electron shells) |
| 11-13 | s07g, s07, s08 | unchanged |
| 14 | **s08a.heavy-elements** | beyond iron: the s-process and r-process; radioactive decay |
| 15 | s06.chemistry | now also requires s05b.atoms-table |
| 16 | s09.planets | unchanged requirements; gains the radioactive-heat link |

## New links (12)

All are `IMPORTED` with `condition: "true"`: each records a step that happened in our universe and carries no dial window. In the site engine, the eight links into new stages are `OPEN` (dial dependence not modelled); the four links into existing stages are `PASS` as "mechanism, not a gate", like `l.s10.landauer`, so no existing stage changes status for any dial setting.

| link | from -> to | sources | engine |
|---|---|---|---|
| l.s03q.six-quarks | laws -> quarks | pdg2024-quark-summary, breidenbach1969-dis, rochester-butler1947, aubert1974-j, herb1977-upsilon, cdf1995-top, d0-1995-top | OPEN |
| l.s03q.three-colours | laws -> quarks | greenberg1964-color, pdg2024-quark-summary | OPEN |
| l.s03n.confinement | quarks -> nucleons | gross-wilczek1973, politzer1973, durr2008-hadron-masses, borsanyi2015 | OPEN |
| l.s05.nuclear-force | nucleons -> nuclei | epelbaum-hammer-meissner2009 | PASS |
| l.s05a.bbn | nuclei -> first elements | fields2020-bbn, planck2018, macdonald-mullan2009, harnik-kribs-perez2006, hall-pinner-ruderman2014 | OPEN |
| l.s05b.recombination | first elements -> atoms and table | peebles1968-recombination, planck2018 | OPEN |
| l.s05b.shells | stable atoms -> atoms and table | pauli1925-exclusion, pauli1940-spin-statistics, pyykko2012-relativistic-chemistry | OPEN |
| l.s08a.s-process | fusion -> heavy elements | kappeler2011-s-process, burbidge1957-b2fh | OPEN |
| l.s08a.r-process | fusion -> heavy elements | cowan2021-r-process, kasen2017-kilonova, abbott2017-gw170817-grb, burbidge1957-b2fh | OPEN |
| l.s06.stardust | fusion -> chemistry | mcguire2022-molecule-census, zinner1998-presolar | PASS |
| l.s06.shells-bonds | atoms and table -> chemistry | pauli1925-exclusion, pyykko2012-relativistic-chemistry | PASS |
| l.s09.radiogenic-heat | heavy elements -> planets | kamland2011-geoneutrinos | PASS |

`l.s06.stardust` closes the fusion -> chemistry gap that `verify/tests/test_graph.py` flagged as real.

## Quark status

From the PDG 2024 quark summary table (u, d, s: MS-bar masses at 2 GeV; c, b: at their own mass; t: direct measurement). "Status" is what has been observed, not what any theory predicts.

| quark | charge | mass | first evidence | status |
|---|---|---|---|---|
| up | +2/3 | 2.16 MeV | electron-proton scattering, SLAC (Breidenbach et al. 1969) | observed inside hadrons; in every proton and neutron |
| down | -1/3 | 4.70 MeV | same experiments | observed inside hadrons; in every proton and neutron |
| strange | -1/3 | 93.5 MeV | kaons in cosmic rays (Rochester and Butler 1947) | observed inside hadrons; decays |
| charm | +2/3 | 1.2730 GeV | J/psi (Aubert et al. 1974) | observed inside hadrons; decays |
| bottom | -1/3 | 4.183 GeV | Upsilon (Herb et al. 1977) | observed inside hadrons; decays |
| top | +2/3 | 172.57 GeV | Tevatron (CDF and D0 1995) | observed through its decays; decays before it can form a hadron |

Colour: three, from several independent measurements (the R ratio in electron-positron collisions, neutral-pion decay, W decays) and from anomaly cancellation (Greenberg 1964 introduced it; PDG review). Confinement: computed by lattice QCD (Durr et al. 2008), not proved; the proof is the Yang-Mills mass gap problem (`a.prog.yang-mills-gap`). Open: why three generations, why the masses span about five orders of magnitude.

## Attempts tied to the new stages (4 `explains` pointers, all in-record)

- `a.prog.preons` -> `s03q.quarks` (fewer building blocks behind the quark list)
- `a.prog.ckm-cp-violation` -> `s03q.quarks` (how the quarks mix)
- `a.prog.yang-mills-gap` -> `l.s03n.confinement` (the proof that confinement must happen)
- `a.prog.lithium-problem` -> `l.s05a.bbn` (lithium-7 comes out about three times too high)

## Dial ties

See `docs/proposals/chain-elements-2026-12-16/README.md`. No new window is drafted: every cut found in the papers is either already live (weak-scale < 5) or outside the dial range (MacDonald and Mullan's diproton result). The next real window is a BBN code run across baryon-asymmetry.

## How the sources were checked

21 new source records. Each identifier was opened this session: arXiv abstract pages for the arXiv ids, the Crossref record for the DOIs, and the PDG 2024 quark summary table for the masses. The KamLAND heat figures (20.0 TW from uranium and thorium, 4 TW from potassium, 44.2 TW total) were read from the abstract on the Duke scholars record. The Hall, Pinner and Ruderman factors were read from the arXiv abstract only. Big Bang neutron-to-proton ratios (about 1 per 6 at freeze-out, 1 per 7 when deuterium survives), the 3000 K recombination temperature and the "ten millionths of a second" confinement time are textbook values stated in the stage and link notes without a page reference; a field owner should check them against Fields et al. 2020 and Planck 2018.

## Guesses and open points

- Engine status for the new stages is `OPEN` in every universe, including ours. That is the honest reading of "not modelled", but it makes the Lab show five more open stages.
- `s07.stars` does not require `s05a.first-elements`, though stars burn the hydrogen made in the first minutes. Adding that requirement would change no verdict at the current dials but changes the meaning of the stage, so it is left to the Physicist.
- Radioactive decay is folded into `s08a.heavy-elements` and the planet-heat link rather than given its own stage.
- The dial ties marked "guess" in the proposal file (heavy-element rates, alpha-decay sensitivity) have no paper behind them.

## What the chain still lacks (next passes)

Sajjad's aim is to explain the whole chain from zero, including the mathematics. Gaps found while doing this pass, roughly in chain order:

1. **Before the rules.** The front page's "Math, or zero" end is unmapped. The atlas has many mathematics crosslinks; none is tied to `s00.rules` or `s01.predictable-laws`. A first step is a stage or end-record for "why these mathematical structures" with the math cards pointing at it.
2. **The particle content.** Quarks now have a stage, but leptons (electron, neutrinos) and the Higgs mechanism do not. Neutrino mass is an open dial with no stage.
3. **Matter over antimatter.** The baryon-asymmetry dial has no stage; it belongs between the quark soup and the nucleons.
4. **Inflation and the starting state.** The fluctuation-amplitude dial and the flatness dial come from here; no stage records it.
5. **Dark matter's nature.** `s07g.galaxies` uses dark-matter clumps without a record of what dark matter is.
6. **Quantum measurement, black holes and the Hubble tension.** Pass four found 71 programs with no chain node for these.
7. **Planets to life.** Geology, climate and the origin of life are joined by CONJECTURE links only; the atlas's chemistry-biology rival sets (origin of life, homochirality, the genetic code) could be pointed at `s11.life`.
