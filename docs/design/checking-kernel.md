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
   *Built* in `lean/AtlasRules/Interval.lean` and `Measured/`, with one change: `Cites` covers the
   value and uncertainty the source reports, and "x lies within k uncertainties" is a separate,
   visible hypothesis, because the source does not promise it.
3. **Each theorem names its layer.** The checker reports, per bound link, whether it rests only on
   the core, on cited sources, or on measured intervals; the kernel's mark for a chain is the
   weakest layer anywhere beneath it (the weakest-link rule of `WeakestLink.lean`, applied to
   layers instead of labels, and proved the same way).

   *Built (Dec 24):* `lean/AtlasRules/Layers.lean` defines `Layer` (core, borrowed, measured,
   strongest first), `weakest` with its laws, and **`weakest_layer`**: if each record's mark is no
   stronger than its own layer and no stronger than the mark of anything it rests on, then it is
   no stronger than the layer of anything beneath it, at any depth. **`layerOf`** reads a
   theorem's layer from its hypotheses only: measured if one puts a value in a range from
   `Interval` outside any `Cites` (the PR 168 convention: a source reports v and u, "within k·u"
   is our assumption), borrowed if one is a `Cites`, otherwise core. A range in the conclusion
   assumes nothing. Each `lean:` entry declares `layer:`, and the Lean workflow requires it to
   equal `layerOf`. The kernel's `chain_layers` gives every record with a bound theorem at or
   beneath it the weakest layer there, plus how many records beneath have no theorem at all (no
   layer covers those, so a chain mark is never read as "all proved"). A test checks these marks
   against the local condition of `weakest_layer` on the real graph. The layer shows in the
   gardener queue only, not on the site, and it never raises a label.

   *Review fixes (Dec 25):* the layer reads hypotheses only, so a measured number written into a
   definition passed unseen: d5's `z_dirac` (α written in as 1/137.035999) and d6's `coulomb`
   (2.62e-12, no source named) both read core. table-length now binds `Measured.Alpha.z_dirac`,
   which cites CODATA 2022 and reads measured, and lists codata2022 among its sources;
   star-mass-window binds `D6.coulomb_cited`, which cites Adams 2019 eq. (24), the source the
   coulomb-barrier link already checked. Numbers that stay definitions (`α₀`, `β₀`, `me`, `kB`, `e`)
   are flagged instead of hidden: `numbersOf` finds every `Rat`-valued definition a theorem's
   type reaches, each `lean:` entry lists them under `numbers:` (checked by the Lean workflow), and
   the queue's layer column says "uses α₀ as defined". Today 10 of 27 entries list one.
4. **Defeasible reasoning.** An argument framework in Lean (arguments, an attack relation, the
   grounded extension as a least fixed point). Proved: the grounded extension exists and is
   unique; strict arguments (core, borrowed, measured) are never attacked, so withdrawing a
   defeasible conclusion leaves everything strict in place. Start with one rival set whose
   `breaks_if` fields name the defeaters, from history or philosophy.

   *Built (Dec 25):* `lean/AtlasRules/Defeasible.lean` defines an argument framework and its
   grounded extension (`AF.In`, an inductive predicate, so it exists by construction), and proves
   it is the least fixed point and the only one (`in_iff_defended`, `in_least`, `in_unique`). An
   unattacked argument always stands (`unattacked_in`): proved, borrowed and measured results
   enter that way, and nothing in a rival set attacks them. A rival set becomes a framework
   (`RivalSet.af`): a rival is attacked by its own `breaks_if` test once the test is met (status
   `killed`), every member of an exclusive set attacks every other, and the other branch attacks
   itself (it is never a conclusion, only a standing objection). Proved for every rival set: in an
   exclusive set no member ever stands, whatever tests are met, so ruling rivals out never
   confirms a survivor by elimination; a met test defeats its rival; an exclusive rival whose test
   is not met is open; in a combinable set a rival is undefeated exactly while its test is not
   met, so meeting a test withdraws a conclusion that stood (`combinable_withdrawn`); the other
   branch never stands. The first set, `Defeasible/Tiwanaku.lean` (why Tiwanaku collapsed;
   exclusive), copies the records word for word, and a Lean test checks the copy against the
   atlas. Lean then derives the `contested` status the cards carry (`today`: every member open),
   and shows that if the no-drought reading's test were met, the drought reading still would not
   stand (`if_redated`). The kernel's `rival_standing` computes the same grounded extension for
   all 65 rival sets, and a test checks it against these theorems on the whole atlas. The
   standing ("undefeated", "defeated", "open") appears in the gardener queue's JSON only. It is
   not a label and never raises one: "undefeated" means no recorded test is met and nothing it
   competes with stands against it.
5. **Ethics, last and smallest.** Only after step 4 has run on history: moral claims as defeasible
   arguments whose premises are tagged as values (borrowed from a named tradition or person),
   never as facts. Lean then shows which conclusions follow from which stated values; it never
   says which values are right.

   *Built (Dec 25), method only:* the atlas has no ethics records yet, so this step adds the
   method and no atlas content. `lean/AtlasRules/Ethics.lean` adds **`Values who P`** (a value held
   by a named tradition or person, a labelled wrapper like `Cites`) and **`valuesOf`**, which
   reads the holders out of a theorem's type; the Lean workflow requires every theorem bound to an
   atlas link to rest on no value, so a value can never pass as a fact. Moral arguments (`Ethic`)
   are for or against a claim and rest on named values; a reader states which values they accept.
   Proved: an argument stands when the reader accepts its values and every argument against it
   uses a value the reader rejects (`follows_from_values`); nothing stands on a rejected value
   (`stands_needs_values`); when the reader accepts values on both sides, nothing on that claim
   stands, so Lean never breaks the tie (`accepted_conflict_open`); and renaming the values one to
   one changes no standing (`rename_invariant`), so no value is privileged by its name or holder.
   A test runs the theorems on two made-up traditions. The first real use should be an existing
   philosophy or religion rival set whose answers rest on stated values, chosen by its field seat.

### Needs and promises: statements kept apart from proofs (applies to every step)

Today a bound theorem's meaning is carried by its `shows:` line, free English that a reviewer
compares with the Lean by eye. That is the formalization gap named below, and it should close
before any pass counts. The fix borrows a pattern from two recent systems, as a lesson only, with
no code or dependency taken from either:

- Anthropic's Rattle (research preview, Dec 17, 2026, Apache-2.0, not maintained) gives every
  function a contract: `requires` (what callers must provide) and `ensures` (what it promises),
  checked by a separate proof checker, AnTT ([repo](https://github.com/anthropics/rattle)).
- A statement-file pattern reported for a Lean release this month: the theorem to be proved sits
  in its own file, and "proved" counts only if the proof proves exactly that statement on Lean's
  three standard axioms.

For the Atlas this means:

1. **Each bound claim gets a statement, in its own file, apart from its proof.** Under
   `lean/AtlasRules/Statements/`, one short `def ... : Prop` per claim, with the plain-English
   sentence above it as its doc comment. *Needs* are the hypotheses (the `Cites` inputs from step 1,
   and later the measured intervals from step 2); *promises* are the conclusion. The statement is
   all a reviewer has to read, and it is short.
2. **The proof must prove exactly that statement.** The theorem is declared as
   `theorem t : Statements.X := ...`, and the Lean test checks that each bound theorem's type is
   literally its statement constant, not something weaker that happens to typecheck, and that
   `#print axioms` shows only the three standard axioms. A link's `lean:` entry names the statement
   next to the theorem, and `shows:` is generated from the statement's doc comment rather than
   written by hand.
3. **A statement changes only by review.** Editing a statement file sends every link bound to it
   back to Not checked yet (the "changed since checked" lane), even if the proof still builds.
   A proof can be rewritten freely; the promise cannot drift without a reviewer seeing it.
4. **The same shape for source checks.** A Sourced mark already records the source, where and a
   quote. Its "promise" is the claim's own sentence; the check passes only when the quote states
   that sentence, not a nearby one.

This adds no new trust: statements are ordinary Lean definitions, and the checker stays Lean's
kernel plus the existing audit. Build order: after step 1 lands for all eight bound derivations,
one PR that moves their statements into `Statements/` and adds the exact-match test, then every
later step writes its statements that way from the start.

### Where this is going: a kernel test for a new paper

The owner's end goal (Dec 19, 2026): take a new paper that has not been peer reviewed, for
example a fresh arXiv preprint or one written by an AI, run it through the kernel, and get a
pass that carries the same weight a Lean check carries for a mathematical proof.

**What a pass can certify, and what it cannot.** A Lean check does not say a theorem is true
in the world. It says every step follows from the stated axioms and definitions. A kernel pass
must mean the same kind of thing, and no more:

- every step of the paper's argument follows from premises the kernel lists explicitly;
- every borrowed fact is named (`Cites src P`) and checked against that source;
- every measurement is an interval with its source, and every number computed from it is
  proved to land where the paper says (step 2);
- every modelling choice is listed as a premise of the authors' own, not hidden in a step;
- every interpretive claim is defeasible and shows what would withdraw it (step 4).

A pass does **not** certify that the premises are true, that the cited source is right, or that
the paper's own new measurements are sound. Those are listed in the pass, not settled by it. The
output of a pass is therefore two things: "the argument is valid", and the exact list of what a
reader must accept to accept the result, with the weakest layer it rests on.

**The one gap to keep visible.** Lean has the same gap: it checks the formal statement, not
whether the formal statement says what the English says. For a paper, that gap is the
extraction step, turning its text into claims, steps and premises. A model (Claude or Grok) can
do the extraction, but its output is untrusted until a second reader confirms that each extracted
premise and step matches the paper, and the pass names who confirmed it. Without that, a pass
would only certify the extraction, not the paper.

**How it would run, using the layers above.**

1. Intake: split the paper into an Atlas-shaped chain (claims, steps, `depends_on`), with each
   node pointing to the place in the paper it comes from.
2. Route each node: math and logic to a Lean theorem; a cited fact to `Cites` plus a source check
   (arXiv public API); a number to an interval check; a modelling choice to a named premise; an
   interpretation to the defeasible layer.
3. Verdict: **pass** only if every derivation step is proved, every citation is sourced, every
   number sits in its interval and no node is left unchecked. Otherwise the kernel reports which
   nodes failed or are unchecked, ranked by how much of the result rests on them.

**The standard is the strictest one (owner, Dec 19).** There is no partial pass and no pass by
sampling: every node must be checked, every derivation must be a Lean theorem built on the three
standard axioms only, every source check must record the page or section and a quote, every
number must be proved inside its interval, and the extraction must be confirmed by a reader other
than the one who made it. Anything less is reported as "not passed", with the list of what is
missing.

### Rules for a paper test, version 2 (Dec 25, 2026)

A first trial ran on two papers: one its authors had withdrawn, one published. The withdrawn paper
failed. The published one did not pass, and on a literal reading it failed too, because a
mistyped factor was printed twice. Version 1 asked whether a later line repeats an error, which
does not separate a typing slip from a broken proof. Version 2 is fixed before the next pair of papers is
chosen, and is to be judged on that pair, not on the first.

1. **Check as printed.** Every node is stated as printed. A false one is REFUTED in Lean and always
   listed, however small.
2. **Correct, then follow the paper's own argument.** For each REFUTED node, replace the printed statement with a
   corrected one, change nothing else, and re-check every node that depends on it.
   - *Where a correction comes from.* A derived statement is corrected to one proved in Lean from the nodes it
     rests on. A misprinted borrowed formula cannot be derived, so it is corrected to what its named source
     says, recording the page and a quote; until that is done the node is unchecked.
   - *Who decides.* The first reader picks the correction and the dependencies, and the second reader
     confirms both. Lean then checks what follows from them. The outcome is only as good as those choices.
   - **slip**: every later step that depends on it is proved from the corrected statements.
   - **break**: a step the result needs is shown false, or shown not to follow, from the corrected
     statements (a counterexample in Lean). A new proof by the reader does not turn a break into a slip.
   - **undecided**: anything else, such as a later step that is unproved or cannot be expressed. Failing to
     prove a step is not a break.
3. **Verdict.**
   - **FAIL**: at least one break.
   - **PASS**: every node proved as printed, or borrowed with its source confirmed, and the extraction
     confirmed by a second reader. This is unchanged: a paper with slips does not pass.
   - **NOT PASSED**: everything else: no break, but there are slips, undecided corrections, or nodes that are
     unchecked or cannot be expressed.
4. **The claim is reported apart from the proof.** A FAIL says the printed argument does not reach
   the result. Whether the result is true is a separate line: proved another way, shown false, or not known.
5. **Say what caught each error.** Record whether the reader saw it before any Lean check or a check showed
   it first. In the first trial the reader saw 24 of 25 first, so a pass would have rested mostly
   on the reader. A pass must state this count.
6. **Blind readers.** The rules are written down first. Each paper is read by someone who is not told whether
   it is flawed, with authors hidden, and a second such reader confirms the nodes without seeing
   how the first one classed the errors.
7. **Sealed choice.** When a test uses papers whose answer is known, someone who neither reads nor judges them picks
   them, and which one is flawed stays sealed until the verdicts are written.
8. **Rounded numbers** are true if they are the correct rounding to the digits printed.

**What still blocks any pass.** This project is core Lean over the rationals. It has no real or complex
numbers, functions or derivatives, so a theorem of analysis cannot be stated in it. The proposed next step is a separate Lean
project for paper tests that uses Mathlib. The kernel here stays core Lean, small and
quick to build; the trusted part (Lean's own checker and its three standard axioms) is the same in both.

Steps 1 to 3 of the plan are enough for a first trial on a mathematical-physics preprint; step 4
is needed for papers that argue by interpretation. A pass never raises a label in the Atlas and
never stands in for review: it tells reviewers exactly where to look.

What stays out of every layer: no new axioms; no layer raises a label; and the queue of what is
weak or unchecked stays off the public site.

## Growing the Atlas from outside papers (Dec 26, 2026)

The owner asked for outside papers to feed the Atlas, with the kernel as the gate and each batch as training for a
better one. The gate works on **claims, not papers**: a card may take the part of a paper that was checked and leave the
rest. That is not a pass for the paper, which keeps the strict rules above.

1. Pick the paper from title and abstract, by a rule written down beforehand.
2. Write each claim in one plain sentence with every premise it needs, the paper's own words, and a Lean statement
   built from the paper's definitions. Prove it.
3. Blind readers, who did not write the claims, compare sentence, premises, quote and Lean statement, then the whole
   card. Some of what they get has errors planted in it, so each batch also measures the reading.
4. `tools/paper_gate.py` lets the card in only if it says exactly what was proved, prints every premise, cites the paper,
   enters at CONJECTURE, and has not changed since it was read.

Two rules came from running the first batch: each claim lists all its own premises (a later claim must not lean on an
earlier one's), and the whole card is read and sealed, not only its technical sentence. The gate is for entry. A
card's label moves only by the Atlas's usual review.

**Disagreements are shown.** Each record lists the claims of the paper that were tried and refused, or that disagree
with the card, in the paper's own words. The card must print each one in its notes, and in its plain text if it
contradicts what the card says. An empty list is a statement that the reader looked and found none. The gate runs on
every pull request (`paper-gate` in the Validate workflow). For a card already let in, it skips only the entry label
and the whole-card seal, so a later edit still cannot drop a disagreement.

**Measured numbers (second batch).** Proof does not reach a measurement, so the gate has two more routes. A *sourced*
claim may use only numbers that stand in the quoted sentence, and must say what was not checked, such as the raw data.
A *modelled* claim is recomputed by a script in `lean-papers/checks/` from what the paper prints or from standard
constants; the gate reruns it every time. Neither shows that the measurement is right, and the card says so.

The readers were also tested on errors that nobody planted: formulas and numbers that authors published and later
corrected themselves. Each passage goes to one reader as first published and to another as corrected, so the test
measures false alarms as well as misses.

**A referee first (third batch).** Before any claim is taken, a reader who has seen no draft reads the whole paper as a
referee: which results hold, which are overstated, and where the paper disagrees with itself. The claims are chosen
after that. In the third batch this kept two overstated conclusions off the cards. The second readers then judged a list
of sentences before they saw the card, some of them wrong on purpose, and only then read the card. They are asked for
two things that no program can check: every statement of the paper that disagrees with the card, and whether each
sentence can be understood alone.

## Claims that outrun their sources (Dec 29, 2026)

The owner asked for four checks suggested by the checks of the heaviest claims, where every error sat between a proof
and the world: in a source, a condition or the wording. They extend the paper gate and the validator
(`verify/reach.py`); there is no second kernel.

1. **What was measured.** A claim from a paper names what it is about and what the source measured. A test record may do
   the same (`measures`); if the two differ and no bridge is given, its verdict cannot be SURVIVED or KILLED.
2. **Scope.** Each limit the source states (where, who, when, condition, certainty) must be carried by the claim or by a
   printed premise. "None" is refused when the quote itself says "if", "may" or "mice".
3. **Wording.** Two readers each see one text, the claim or the quote, and say how strong a tie it states: describes,
   no link, linked, may cause, causes. The claim may not be stronger. `python3 -m verify.reach` also lists records whose
   words disagree with their own recorded result; it is a work list and stops nothing.
4. **Known errors stay caught.** `verify/tests/fixtures/reach_bugs.yaml` holds real corrected errors, before and after.

**What they are worth.** The known errors shaped the checks, so passing them says little. Two outside sets were scored:

| Set, labelled by its own authors | Errors flagged | Fair ones flagged |
|---|---|---|
| Press releases that overstate the paper, words only (122 and 345) | 34% | 10% |
| The same set, a sample read text by text, then compared (30 and 30) | 21 | 2 |
| Claims an abstract contradicts or supports, SciFact, words only (265 and 508) | 31% | 19% |

The press releases are the test set of Wright and Augenstein 2021 (arXiv:2108.13493), built on Sumner et al. 2014 and
Bratton et al. 2019. A first word screen that also looked for hedges, sample words, absolutes and place names flagged 41%
of the overstated and 41% of the fair ones: chance. Those signals were dropped, and the strength ladder was written on
that set's 100 training pairs before the test pairs were scored.

Limits: the hand-read sample had one reader (Claude), who saw claims and sources shuffled together, not two readers.
"Describes" was placed below the other steps after scoring; leaving such pairs out gives 18 and 1. Only strength was
tested on unseen errors; the rules for scope and measured quantity were not, because no labelled set was found. No
program here knows that a region is wider than a country, or that a quote is the wrong passage. Readers still find that.
