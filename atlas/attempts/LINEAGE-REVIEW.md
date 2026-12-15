# Lineage review notes (second pass, 2026-12-15)

Written by Claude (first draft; field owner to check). This is a reading list for the Physicist, not a ruling. No `basis: guess` edge was upgraded here: a guess becomes `standard` or `cited` only when a field owner agrees or a checked source is attached. See `LINEAGE.md` for what the types and bases mean.

## What this pass changed

- **25 new edges** (23 family links and 2 killers), so the programs with no family-tree edge in either direction drop from 69 to 39. Lineage edges total 279. Each new edge's `note` begins "Claude, second pass 2026-12-15".
- **Two killers named:** `a.prog.kelvin-vortex-atom` killed-by the Geiger–Marsden and Rutherford nuclear atom (1909–1911), and `a.prog.ncg-sm` killed-by the 125 GeV Higgs. The second applies only to the part that predicted m_H ≈ 170 GeV.
- **The ten killer papers that sat only in `external_refs` are now checked.** That is the nine from PR 98 plus Rutherford 1911. For each one, the title and first author were matched against the arXiv abstract page or the Crossref works API. Each is now a `reg.killer.*` row in `sources/attempts-register.json` with `verified: true`, cited from its edge. Six edges moved from `standard` to `cited` because the paper itself reports the exclusion: chaplygin (Sandvik et al. 2002), cold-fusion (Lewis et al. 1989), dgp (Fang et al. 2008), opera-ftl (ICARUS 2012), technicolor (Peskin and Takeuchi 1990) and zee (He 2003). Four stay `standard` because the paper measures the effect without naming the attempt: dirac-lnh (Williams et al. 2004), kelvin-vortex-atom (Rutherford 1911), steady-state (Penzias and Wilson 1965) and nordstrom (Dyson et al. 1920, an edge that was already cited through Goenner).
- **One edge removed:** `a.prog.split-susy` reduces-to `a.prog.mssm`. By `LINEAGE.md`, reduces-to points from the general theory to the specific one it contains. Split SUSY is a corner of the MSSM's parameter space, so the edge pointed the wrong way. The correct relation, split-susy descends-from mssm (standard), was already on the file.
- **Two notes added** to guesses that had none: `thooft-ca` to `cellular-automaton-universe` and `vsl` to `varying-constants`.

## The 34 guess edges from PR 98 and PR 100, with a recommendation each

"Could be standard" means the relation is the usual textbook account and a source should be easy to attach. "Keep as guess" means it is a real judgement call.

| edge | recommendation | why |
|---|---|---|
| bh-superradiance shares-prediction fuzzy-dm | could be standard | Black-hole spin-down by ultralight bosons is the standard probe of fuzzy DM (Arvanitaki et al.). |
| causal-sets shares-prediction unimodular | could be standard | Sorkin's everpresent Λ is built on Λ being conjugate to spacetime volume, as in unimodular gravity. |
| dgp descends-from add | keep as guess | DGP shares the brane setup, not the compact dimensions. |
| einstein-aether descends-from aether | keep as guess | Conceptual revival only. |
| electric-universe killed-by solar neutrino flux | keep as guess | The proposal makes few quantitative claims. |
| fuzzball shares-prediction gravastar | could be standard | Gravitational-wave echoes are the standard shared signature of horizonless compact objects. |
| fuzzy-dm descends-from axion-dm | keep as guess | Axion-like, not the QCD axion. |
| heisenberg-spinor descends-from mie-1912 | keep as guess | Family resemblance, not documented descent. |
| higher-spin descends-from string-theory | keep as guess | The tensionless-limit link is a conjecture. |
| horava shares-prediction liv | could be standard | Hořava's z=3 scaling gives Lorentz-violating dispersion by construction. |
| invariant-set descends-from superdeterminism | keep as guess | Palmer disputes the superdeterminist label. |
| kklt descends-from bousso-polchinski | consider retargeting | KKLT builds directly on GKP (2002), which has no record yet. |
| lqg reduces-to lqc-bounce | keep as guess | Deriving LQC from full LQG is open. |
| lqg shares-prediction area-quantization | keep as guess | LQG's spectrum is not evenly spaced. |
| modular-bootstrap-spinless-2026 descends-from ads-cft | keep as guess | A reading of the result, not part of it. |
| mond shares-prediction conformal-gravity | keep as guess | Mannheim's rotation-curve fits are disputed. |
| monopoles descends-from su5 | keep as guess | Every GUT gives monopoles. |
| natural-inflation descends-from pq-axion | could be standard | Freese, Frieman and Olinto (1990) took the axion's shift symmetry for the inflaton. |
| postquantum-gravity descends-from semiclassical-gravity | keep as guess | Successor in aim only. |
| process-physics shares-prediction aether | keep as guess | The claimed signal is not accepted. |
| qbism descends-from copenhagen | keep as guess | QBists dispute it. This pass adds qbism descends-from it-from-bit (standard), which Fuchs states. |
| qssc killed-by CMB acoustic peaks | keep as guess | No single killing paper. |
| rs descends-from add | could be standard | RS (1999) presents itself as an alternative to ADD (1998). |
| schmidhuber shares-prediction muh | keep as guess | — |
| scotogenic descends-from zee | keep as guess | — |
| seesaw-2 descends-from seesaw-1 | consider dropping | The note says it is a naming lineage with a different mechanism. |
| seesaw-3 descends-from seesaw-1 | consider dropping | Same as type II. |
| sequestering descends-from unimodular | keep as guess | — |
| split-susy reduces-to mssm | removed in this pass | Wrong direction (see above). |
| thooft-ca descends-from cellular-automaton-universe | keep as guess | Note added. |
| trace-dynamics shares-prediction csl | could be standard | Adler's book presents trace dynamics as the origin of CSL-type noise. |
| twin-higgs descends-from composite-higgs | keep as guess | Non-composite twin models exist. |
| vilenkin-tunneling descends-from tryon | keep as guess | — |
| vsl descends-from varying-constants | could be standard | VSL is a varying-constant theory by definition. Note added. |

## Still open

- **Eight KILLED programs name no killer:** born-infeld, einstein-rosen-particle, einstein-uft, geometrodynamics, heisenberg-spinor, hilbert-1915, mie-1912 and schrodinger-affine. Each was abandoned because it couldn't produce spin, quanta or a mass spectrum, not excluded by one result, which is the case already accepted for einstein-uft. If the owners agree, an `abandoned` reason (or `evidence_kind: no-go-in-practice`) would let the validator stop warning about them. That would be a schema change, so it isn't made here.
- **39 programs still have no lineage edge.** Most are anomalies or test results (cdf-w, muon-g2, x17, flyby, lithium-problem, koide, bullet-cluster, antimatter-gravity), surveys (clifton-review, encyclopaedia-inflationaris, liv-review), no-go results (local-friendliness) or ideas with no clear parent in the register (backreaction, shape-dynamics, cfs, geometric-unity, heim, iit, octonions, sed). The octonion line's natural parent, Günaydin and Gürsey's octonionic quarks (1973), has no record yet and could be added as a new program. Forcing an edge on these would be weaker than leaving them without one.
