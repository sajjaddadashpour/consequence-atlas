# Checking kernel: what gets checked first, and how

Status: step 1 built (read-only ranking). Steps 3 to 5 are proposals that wait on the owner.

## The problem

Records go live at once; checking lags far behind. On main at e2f551d (Dec 19, 2026) 53 of 1,712
records carry a `confirmed` entry. 309 records have something resting on them; 303 of those are
not confirmed. The heaviest unconfirmed record (`l.s01.hyperbolic-laws`) has 58 records resting on
it. The checks that do happen land on records little else rests on.

## The kernel's three answers for each record

1. **Weight**: how many records rest on it, directly or through other records. Edges, as
   `verify/weakest_link.py` reads them, plus chain order:
   - a crosslink's typed `depends_on`; without one, its legacy `a.refs` + `b.refs` minus `rivals`
     and `illustrates`;
   - an atlas link from stage F rests on every link that leads into F;
   - question hubs (question records and rival_role=question crosslinks) are neither end of an
     edge: they ask, they do not claim.
2. **Route**: which check fits it. The route says how to check; it never says a check happened.

   | Route | For | Today's rule |
   |---|---|---|
   | proof | math and logic | DERIVED link with a Lean file for its `derive.*` source; crosslink with support=mathematics or link_type=same-mathematics |
   | proof+source | a derivation with outside inputs | DERIVED-UNDER-ASSUMPTION link; a mathematics crosslink that also cites papers |
   | source | measured facts, published results | IMPORTED link; crosslink, program or hypothesis citing an outside source |
   | model | our own bench, simulations, derivations | experiment card, test-record attempt, DERIVED link whose derivation has no Lean file, a crosslink whose only sources are ours (`derive.*`, `bench.*`, internal records, files in this repo) |
   | review | judgement calls | ANALOGY-ONLY or analogy support, ASSUMED / CONJECTURE / CONTESTED links, records with nothing outside to check against |
3. **Lane**: two kinds of record jump the weight order.
   - *High and unchecked*: created above CONJECTURE (the label in the commit that added the file),
     or an attempt whose verdict is SURVIVED. This is the gap the Dec 18 review found (a crosslink
     entering at ESTABLISHED in Grok's PR 136; records that SURVIVED only on our own models).
   - *Changed since checked*: edited, other than its `confirmed` list, after the commit that added
     its newest confirmation. Edits in that commit are part of the check.

   Lanes need git history. CI checks out one commit, so there the report skips the lanes and says
   so; run it in a full clone.

Order: lane, then weight (heaviest first), then the higher label, then uncited first.

```
python3 tools/garden_queue.py --by-weight --limit 50       # markdown
python3 tools/garden_queue.py --by-weight --json           # machine output
```

The ranked queue is a list of gaps. It stays in the repo tools and the Board, never on the site.

## Rules the kernel keeps

- It only reads. It never writes a label or a `confirmed` entry, and confirming never raises a
  label (verify/teams.py, schema/confirmation.schema.json).
- A route is a suggestion of method. The record is checked only when a gardener has run that check
  and added a `confirmed` entry.

## Next steps (proposals, each waits on the owner's yes)

3. **Mark kind on `confirmed`**: a `how` field, one of proved, sourced, modelled, with its evidence
   (Lean theorem name; source page and short quote; rerun script). Cards would show Proved,
   Sourced, Modelled by us, or Not checked yet. Old confirmations stay valid. A chain is only as
   checked as its least-checked link: the weakest-link rule of `lean/AtlasRules/WeakestLink.lean`
   applied to marks.
4. **Bind DERIVED links to Lean** (next step 1 in `lean/README.md`): a DERIVED link names its
   theorem; the validator checks it exists and that its hypotheses match the link's sources. The
   routes above already point each derivation at its Lean file.
5. **Show the mark on each card**: the site's "Checked by" line would add which kind of check.

Then the Lean job can become a required check on main.

## What step 1 does not do

- It does not decide whether a claim is true, and it does not check anything itself.
- Weights use the legacy untyped refs for 643 of 648 crosslinks, so they will shift as fields type
  their `depends_on`.
- "Created above CONJECTURE" reads the label from the file's first commit; a record moved between
  paths without history counts from the move.
