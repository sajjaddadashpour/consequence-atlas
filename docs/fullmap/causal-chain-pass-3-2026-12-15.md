# Causal chain, third pass (2026-12-15)

Review ledger for the third pass. All text is Claude's first draft (`written_by: Claude (first draft, 2026-12-15; field owner to check)`, crosslinks `proposed_by: claude`, label CONJECTURE per the owner's rule for new cards). Builds on pass 2 (PR 103).

## 1. Limits for the six new dials (proposals)

Six draft atlas links in `docs/proposals/links-dials-2026-12-15/` give four of the six open dials a window. They follow the batch-1 proposal format (PR 10) and are not live: the engine mirrors each locked link by hand, so going live needs a LOCKED note and engine code. See that folder's README for the table, the unit conversions and what to check.

- fluctuation-amplitude: above 0.05 (stars need gas to cool; Tegmark & Rees 1998, TARW 2006) and below 5 (planets survive stellar encounters; Tegmark & Rees 1998, which the authors call uncertain).
- baryon-asymmetry: below 5.36 (Silk damping) and above 0.0536 (disk fragmentation), from TARW 2006 Table 4 converted with Planck 2018 densities. The lower threshold was read from garbled table text, so check it.
- weak-scale: below 5 (stable nuclei; Agrawal et al. 1998).
- strong-cp-angle: below 0.19 rad (Hoyle resonance above threshold; Ubaldi 2010).
- neutrino-mass and spatial-curvature: no link, because the sources give no cut that can be used as it stands (reasons in the README).

## 2. Field pairs

Six new crosslinks, all CONJECTURE, each with a checked source and a plain block:

| pair | card |
|---|---|
| philosophy x religion | `x.philosophy.problem-of-evil-logical` (Mackie 1955) |
| neuroscience x religion | `x.neuroscience.god-helmet-suggestibility` (Granqvist et al. 2005, double-blind null) |
| chemistry x religion | `x.chemistry.shroud-radiocarbon` (Damon et al. 1989) |
| history x mathematics | `x.history.plimpton-322` (Robson 2001) |
| mathematics x neuroscience | `x.mathematics.fitzhugh-excitable-dynamics` (FitzHugh 1961) |
| history x neuroscience | `x.history.phineas-gage-frontal-lobe` (Damasio et al. 1994) |

Empty field pairs: 15 -> 9. Still empty: biology x religion, climate x neuroscience, climate x philosophy, computing x religion, and five pairs with PRR (the atlas's own toy-universe programme), which should come from PRR work rather than outside literature.

## 3. Dial notes

The four dials with proposals now name them in `notes` and in `plain.result`. The neutrino-mass and spatial-curvature notes say why there is no proposal.
