# Dial ties for the elements and chemistry stages (proposal notes, Claude first draft, 2026-12-16)

The elements and chemistry pass (see `docs/fullmap/causal-chain-pass-5-2026-12-16-elements.md`) added five stages and twelve links. Every new link has `condition: "true"`: it records a step that happened in our universe and carries **no dial window**. This file lists which dials each step depends on, what the papers read this session say, and why **no new window is drafted**. A window needs a cut a paper actually states, inside the dial's range; none of the ties below gives one that is not already live.

| step | dial | what the source says | basis | window? |
|---|---|---|---|---|
| quarks (`l.s03q.six-quarks`) | weak-scale | up and down masses come from the Higgs field; raising up, down or the weak scale alone by about 1.4, 1.3 or 5 times hits a catastrophic edge (Hall, Pinner and Ruderman 2014, abstract) | cited | no: the weak-scale edge is already live as `l.s05.weak-scale-nuclei` (weak-scale < 5, Agrawal et al. 1998); the atlas has no quark-mass dial |
| confinement (`l.s03n.confinement`) | strong | the strong coupling sets the confinement scale and so the proton mass | standard | no: nucleus-level effects are already gated by `l.s05.carbon-nuclei` and `l.s08.pp-chain` |
| confinement | alpha, weak-scale | the neutron-proton mass gap depends on alpha and the quark masses (Borsanyi et al. 2015) | cited | no: already gated by `l.s05.hydrogen-stable` |
| first elements (`l.s05a.bbn`) | baryon-asymmetry | sets the deuterium and helium amounts (Fields, Olive, Yeh and Young 2020) | cited | no: no paper read gives a value where the chain breaks |
| first elements | strong | a bound diproton does not burn all hydrogen in the first minutes; substantial hydrogen survives for coupling increases up to about 50 percent (MacDonald and Mullan 2009). In the atlas's units (s = G^2 - 1) that is s < 1.25, beyond the dial's range (top 0.6) | cited | no: the cut lies outside the range, so it would always pass |
| first elements | weak-scale | with no weak force at all, light elements and stars still form (Harnik, Kribs and Perez 2006); raising the weak scale pushes towards an all-helium universe (Hall, Pinner and Ruderman 2014) | cited | no: same edge as the live weak-scale < 5 |
| neutral atoms (`l.s05b.recombination`) | alpha, beta | set the hydrogen binding energy and so the temperature of recombination | standard | no: not worked out in the atlas |
| shells (`l.s05b.shells`) | alpha, dimensions | relativistic shifts grow with alpha; shells need 3 space dimensions | standard | no: already gated by `l.s05.table-length` and `l.s03.hydrogen-ground-state` |
| heavy elements (`l.s08a.*`) | strong, weak-scale | neutron-capture and beta-decay rates depend on both | guess | no paper read |
| decay heat (`l.s09.radiogenic-heat`) | alpha | alpha-decay half-lives are very sensitive to the electric force (Gamow tunnelling) | guess | no paper read |

## Next step for a real window

The most promising is **baryon-asymmetry on the first elements**: a run of a public BBN code (for example PRIMAT or AlterBBN) across the dial's range, with the helium and deuterium yields recorded, would give a derived window (`derive.*`) instead of an imported one. That is a calculation, not a paper lookup, so it belongs in a separate PR with its own lock note.
