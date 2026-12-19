# Checking kernel: what gets checked first, and how

Status (Dec 19, 2026): the owner approved all five choices. Steps 1, 3 and 4 are merged (#142, #145,
#144); step 5 is #146. The long-term direction is at the end.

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

## Steps 3 to 5 (approved Dec 19, 2026)

3. **Mark kind on `confirmed`** (#145): `how` (proved, sourced, modelled) with its evidence.
4. **DERIVED links name their Lean theorems** (#144): `lean:` on the link; the validator checks
   each name is declared and each input is cited; CI has Lean print each theorem's axioms.
5. **The mark on each card** (#146): Proved, Sourced, Modelled by us, or Not checked yet.

Then the Lean job can become a required check on main (a repository setting, the owner's).

## What step 1 does not do

- It does not decide whether a claim is true, and it does not check anything itself.
- Weights use the legacy untyped refs for 643 of 648 crosslinks, so they will shift as fields type
  their `depends_on`.
- "Created above CONJECTURE" reads the label from the file's first commit; a record moved between
  paths without history counts from the move.

## Long-term direction: grow Lean into the kernel

The owner's aim (Dec 19, 2026): grow Lean, slowly and logically, until it can hold more kinds of
reasoning, so the Atlas can reason across physics, history and morality while knowing which parts
are proved and which are borrowed.

The plan keeps Lean's core small and trusted and adds each new kind of reasoning as a small logic
**embedded in Lean and proved sound inside it**. Nothing new is trusted: each layer is ordinary
Lean definitions plus theorems about them, and the axiom audit (`lean/Audit.lean`) still allows
only Lean's three standard axioms. What grows is what can be written down and checked, not what
is taken on faith.

| Layer | What it lets a claim say | What is proved about it | Atlas records it serves |
|---|---|---|---|
| core (exists) | exact math and logic | everything, by Lean | DERIVED links, label rules |
| borrowed | "this rests on source S" | a theorem's type lists every source it rests on; nothing is borrowed silently | IMPORTED links, the `inputs` of a binding |
| measured | "1/alpha lies in 137.035999177 ± 0.000000021 (CODATA 2022)" | interval arithmetic is sound: a value inside its inputs' intervals lands inside the computed interval | constants, the bench's bands, d5/d6/d9 inputs |
| defeasible | "on present evidence, X; withdrawn if Y" | adding a defeater can withdraw a conclusion but never touches the proved or borrowed layers beneath it | history, philosophy and ethics crosslinks, rival sets |

Each step is one pull request for the science-and-language channel, in this order. A later step
starts only after the one before it merges.

1. **Borrowed facts carry their source in the proof.** A small Lean type `Cites src P` (a
   proposition `P` taken from source id `src`) and a command that lists the sources a theorem
   rests on, read from its type, the way `#print axioms` lists axioms. Rewrite one derivation
   (d9: Q and E from `borsanyi2015`) so its imported numbers enter as `Cites` hypotheses. Then the
   validator compares a link's `inputs` with the sources Lean reports, instead of a reviewer
   matching them by eye. Proved: a theorem with no `Cites` in its type rests on no source.
2. **Measurements as checkable intervals.** `Interval` over rationals with add, sub, mul, div and
   inverse, each with its soundness theorem; a measured value is a `Cites src (x in I)`. Restate
   d9's error band and d5's Z_Dirac on intervals, so the band is computed and proved, not quoted.
   This also gives the bench's alpha check (#138, #140) a proved counterpart: "Wyler's value is
   outside the measured interval" becomes a Lean theorem.
3. **Each theorem names its layer.** The checker reports, per bound link, whether it rests only on
   the core, on cited sources, or on measured intervals; the kernel's mark for a chain is the
   weakest layer anywhere beneath it (the weakest-link rule of `WeakestLink.lean`, applied to
   layers instead of labels, and proved the same way).
4. **Defeasible reasoning.** An argument framework in Lean (arguments, an attack relation, the
   grounded extension as a least fixed point). Proved: the grounded extension exists and is
   unique; strict arguments (core, borrowed, measured) are never attacked, so withdrawing a
   defeasible conclusion leaves everything strict in place. Start with one rival set whose
   `breaks_if` fields name the defeaters, from history or philosophy.
5. **Ethics, last and smallest.** Only after step 4 has run on history: moral claims as defeasible
   arguments whose premises are tagged as values (borrowed from a named tradition or person),
   never as facts. Lean then shows which conclusions follow from which stated values; it never
   says which values are right.

What stays out of every layer: no new axioms; no layer raises a label; and the queue of what is
weak or unchecked stays off the public site.
