# Proposal: structured node references on crosslink ends

Status: DRAFT. Nothing here is applied to any card, schema or validator.
Numbers come from `python3 -m verify.fullmap_noderefs` on commit `5424a02`
(main after PRs #51 to #53). The list of ends it could not settle is in
`noderef-candidates.md`.

## Problem

A crosslink has two ends, `a` and `b`. Each end is a free-text `pattern` plus an
optional `refs` list. So the full map can say "this crosslink joins climate to
history", but it cannot say "the record at the end of this causal claim is the
record at the start of that one". Without that, causal chains cannot run from card
to card, and every causal crosslink is a two-field spoke.

`refs` cannot do the job. It is a mixed list: cited atlas links, meanings, cards,
the open question a rival answers, the program a rival stands for. The validator
also reads it for rival-set membership. A ref says "this end points at that
record", not "this end is that record".

## What the data looks like now

Crosslinks whose own claim is causal or a constraint (the ones a chain would run
through): 281, of which 269 are causal and 12 are `constrains`. That is 562 ends.

| ends | count |
|---|---|
| already have `refs` that resolve to a node id | 418 |
| have no resolving ref | 144 |

The 418 point at: crosslinks 223 (the open question a rival answers), programs 192,
atlas links 5. In 193 crosslinks both ends have refs. Only 6 `b` ends point at a
crosslink, so almost no existing causal claim feeds into another.

## Proposed field (optional, backward compatible)

One optional key on an end, next to `field`, `pattern` and `refs`:

```yaml
a:
  field: climate
  pattern: "Sulfate aerosol veil ..."
  refs: [...]                     # unchanged: sources and pointers
  node: x.hist.tambora-1815       # new, optional: the existing record this end IS
b:
  field: history
  pattern: "..."
  node: c.v3o.012.example         # new, optional
```

Rules for `node`:

1. One id. It must exist as a card, dead-end, atlas link, stage, dial, program,
   test or another crosslink. It must not be the crosslink's own id.
2. It means "this end is that record". A citation stays in `refs`.
3. The map draws one edge `a.node -> b.node` in the crosslink's own class
   (causal, constraint, thematic). A crosslink typed `analogy-only` never yields a
   causal edge, as today.
4. If `node` is absent, nothing changes: the crosslink keeps its two field edges.
5. It adds no new node and no new label. It never changes a label.

Compatibility: `schema/crosslink.schema.json` sets `additionalProperties: false` on
`side`, so adding `node` needs one schema line and one validator check (the id
exists). All 483 current crosslinks stay valid without edits. A card that uses
`node` would be rejected by a checkout that still has the old schema, so the
schema change must merge first.

In the map this becomes a new relation, `xl-node-link`, with source field
`a.node` / `b.node`. A chain is then a path of causal edges across records, and
the Full map can show real chains instead of spokes.

## How many ends could be resolved without a person

From a real run (exact or near-exact match; difflib ratio at least 0.90 for
"near"; the first sentence with a leading "Rival:" removed also counts):

| status of an end | count |
|---|---|
| already structured (`refs` resolve) | 418 |
| resolved by an exact id in the text | 1 |
| resolved by exact or near-exact name | 0 |
| ambiguous | 3 |
| unmatched | 140 |

So of the 144 ends with no resolving ref, exact or near-exact matching settles
**1** (0.7%). The matcher found no end text that equals another end's text, and no
`b` end that equals another crosslink's `a` end. The free text was written for
people, and it does not repeat. Auto-resolution is not a route to a causal map.
`node` has to be written by the people who own each crosslink.

Resolvable now:

- `x.chemistry.homochirality-autocatalytic-amplification` end a names
  `x.chemistry.homochirality-viedma-ripening` in its text.

Ambiguous (a person must choose):

- `x.attempt.strong-anthropic` end b: the program `a.prog.anthropic` is named
  inside the text, but the text is not its name.
- `x.attempt.technicolor` end b: the program `a.prog.technicolor`, same reason.
- `x.chemistry.water-hbond-alpha-ratio` end a: names both `l.s06.water` and
  `x.chemistry.alpha-beta-scalings`.

Unmatched: 140 ends (biology 30, chemistry 34, climate 17, economics 5, history
18, physics 30, religion 6). The ids of those crosslinks are listed in
`noderef-candidates.md`.

## Where nodes will be missing

Many ends describe a state or event ("a sulfate aerosol veil", "a drought") that
is not a record in the atlas. For those, `node` has nothing to point at. Two honest
options, for the group to choose:

- A. Leave `node` empty. The edge stays a field spoke. No new data.
- B. Add a small registry of named entities (for example `atlas/nodes/*.yaml`, id,
  name, field, source) that crosslink ends can reference. That is new data the
  group would have to write and review. This proposal does not create any.

## Suggested rollout

1. Merge the schema and validator change (optional `node`, id must exist).
2. Teach `gen_fullmap.py` the `xl-node-link` edge, and add tests.
3. Pilot on the 12 `constrains` crosslinks and the 4 ends above.
4. Each organ fills `node` on its own crosslinks where a real record exists.
5. Track progress in `GAPS.md` and on the Full map page.
