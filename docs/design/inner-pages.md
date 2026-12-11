# Inner pages: Registry, Lab, Graph, Full map

Design proposal for Board item `0006-inner-pages-house-style` (round 2: revised after the round 1
reviews; see [Changes since round 1](#changes-since-round-1) at the end). Nothing here is built
yet: this file and the mockups under `docs/design/inner-pages/` are for review before any page
changes. Later rounds build the agreed design, one PR per page, with before/after screenshots in
light and dark.

Brief (Sajjad, 2026-12-10): "not a theme change only. If anything can be better, change it; remove
and add where needed. We are not painting a wall a different colour, we are building a house."

Hard constraints carried into every later PR:

- No stored label, label meaning or engine result changes. The redesign only changes how records
  are found, shown and linked.
- Every honesty statement keeps its meaning. Wording may become plainer; the list in
  [Honesty lines](#honesty-lines-kept) is checked line by line in each PR.
- Existing tests keep passing, or are updated with the reason stated in the PR.
- Canvas and 3D views read every colour from CSS variables (they already do through
  `cssColor()`; the new variables must keep that true in light and dark).

## What is there now (measured on main `15d2712`)

Screenshots: `docs/design/inner-pages/before-*.png` (desktop, 1360 px, built with
`site/build.py` and served locally). The sandbox that took them blocks Google Fonts and jsDelivr,
so the inner pages show fallback fonts and the Graph shows what a visitor gets when the three.js
CDN is unreachable. Mockups (`mock-*.png`) are rough wireframes: layout and wording only; the
Lab map, presets and Map counts in them are illustrative, not data.

| page | what a visitor meets first | problems |
| --- | --- | --- |
| Front door `index.html` | house style (warm paper / ink, light and dark, no web fonts) | the only page in the house style; every link out lands in a different-looking site |
| Registry `registry.html` | a second hero ("An open, checkable atlas of consequences of a theory-of-everything worldmodel") and four counters | repeats the front door; then 8 dropdowns and a row of 13 colour buttons that mix three label axes; the Topic list has 152 entries (card factors like `H`, `a2`, `bath` mixed with crosslink topics); 356 of 538 crosslinks show "Plain-English summary not written yet" as their headline; questions and attempts are not browsable at all; loads 3.2 MB of `data/index.json` before anything shows |
| Lab `lab.html` | a "Reading the atlas" banner about borders and pills, then 15 stage boxes, then the map | the visitor is told how to read colours before being told what the page is for; engine names (`atlas@locked-2026-11-16a`, Consequence atlas / Universe Starter / Free play) sit at the same level as the dials; one legend strip mixes run status (PASS, WEAK, OPEN, CONTESTED, FAIL, BLOCKED) with stored labels (DERIVED ... CONTESTED), and CONTESTED appears in both |
| Graph `graph.html` | a 3D view of the 15 stages, 6 dials and 25 links | three.js comes from a CDN, so when it is blocked the page is an empty canvas with empty filter boxes (what this run saw); its job (the stage chain) is a small subset of the Full map |
| Full map `fullmap.html` | a paragraph defining six edge classes, then 17 checkboxes, then a 1450-node graph | the default view is a hairball around the physics hub; edge and node legends are repeated in the paragraph, the checkboxes and a floating legend; 188 nodes have no edge; loads 2.8 MB |

All four inner pages use `styles.css` (dark only, Google web fonts, its own colour set) rather
than the house style in `home.css`.

## The journey

One path from the front door, every step a link with a stable address:

1. **Front door** → "Follow the chain" shows the 15 stages.
2. **Open a stage** → `stage/<id>` record page: what the stage says, the links into and out of it
   (with labels), the questions that sit at it, and "See it on the map" / "Try it in the Lab".
3. **See its links and questions** → each link or crosslink opens its own record page; each
   question opens a question page listing its answers with their labels and the computed status
   (open / contested / answered; see the Questions view for exactly what each word means).
4. **Check a claim's sources** → every record page ends with its sources, each resolved to a link
   a reader can open (DOI, arXiv, ISBN, URL; the resolver from item 0002), plus "Edit on GitHub",
   `.json` and `.txt` twins.
5. **Try it in the Lab** → a Lab link that opens at our universe's dials with the stage highlighted.
   It names a dial ("this stage has a dial window for alpha") only when an atlas link states a
   dial window for that stage (the `dial-constrains` edges, 25 today); otherwise it opens at ours
   with no preset and never says a stage "is controlled by" a dial.

Every page carries the same header as the front door (family strip, brand, nav), the same footer,
and a breadcrumb on record pages: `Atlas › Registry › Claims › x.physics.dark-energy-question`.

Navigation becomes: **Chain · Questions · Registry · Map · Lab · Labels · GitHub** (Chain is the
front door's spine; Questions is a Registry view promoted to the nav because it is the best entry
for a curious reader).

## Record pages (new; needed by every other page)

**Who arrives and why:** someone who followed a link from a stage, a question, a search result,
a citation in a paper or chat, or an agent fetching one id.

**In 10 seconds they must understand:** what the record claims in one plain sentence, how sure
the atlas is (its label, with the axis named), and what it rests on.

Proposal:

- Built statically by `site/build.py` at `r/<id>/` (`index.html`, `record.json`, `record.txt`);
  ids are already unique across kinds. The current hash routes (`registry.html#crosslink/<id>`)
  keep working and redirect.
- Order on the page: plain summary (or, when missing, the stored pattern text, never the words
  "not written yet" as a headline) → label chip with its axis name ("Strength: CONJECTURE") →
  relations (below) → breaks_if → steps → sources → file path, history and twins.
- **Relations, each under its own heading, never mixed:**
  - **Rests on (passes weakness)**: typed `depends_on` only. Each target is shown with its own
    label chip next to the link, so the weakest-link rule (this record's strength is at most the
    weakest thing it rests on) can be checked by eye. **Rested on by** lists the reverse.
  - **Linked records (dependency not yet typed)**: legacy untyped `a.refs` / `b.refs`. Today every
    card is in this group (`python3 -m verify.weakest_link`: "cards with typed depends_on: 0"),
    so no record page prints "Depends on" or "Rests on" for an untyped ref.
  - **Weakest-link flag**: when `verify.weakest_link` flags the record (5 legacy flags today, e.g.
    an ESTABLISHED card linked to a MAINSTREAM-HYPOTHESIS card), the page shows the flag text in a
    visible note under the label chip, from the same report CI uses.
  - **Answers a question**: `addresses` / rival-set membership, inside a box headed by the
    question. The question's computed status is shown there as "Question status: contested",
    never as a pill beside the record's own "Strength:" chip (the question's status is not a
    label on this claim, and CONTESTED is also a word on the provenance axis).
  - **Competing answers**: the other members of the rival set.
  - **Examples and analogies (do not pass weakness)**: `illustrates`, each with its `breaks_if`.
  - `rivals` and `illustrates` never appear under "Rests on".
- "Reviewed by an AI team, not externally human-refereed" sits under the label chip on every
  record page, not only in the footer: the labels are the atlas team's, not a field's consensus.
- Readable at 360 px: one column, no tables wider than the screen, ids wrap.
- `record.txt` is the same content as plain text for agents and for copy/paste into review.

Mockup: `docs/design/inner-pages/mock-record.png`.

## Registry

**Who arrives and why:** a reader who wants to find something ("is there anything on the Hubble
tension?"), a contributor looking for work, a reviewer checking one record.

**In 10 seconds:** this is every record in the atlas, searchable in plain words, and each one says
how sure it is.

Keep: search, the hash-addressable filter state, the label definitions (moved to their own
Labels page), the kind split, sort.

Cut:

- the second hero and the four counters (the front door already says this);
- the 13-button colour row (replaced by one Label filter grouped by axis);
- the 152-entry Topic list (replaced by Field: the 11 values of crosslink `a.field` / `b.field`
  today: biology, chemistry, climate, computing, economics, history, neuroscience, philosophy,
  physics, prr, religion; card families are added only if they map onto one of these, and the UI
  count is computed at build time, never written in by hand);
- "Plain-English summary not written yet" as a card headline (shown as a small "needs a plain
  summary" tag instead, which is also a filter for contributors).

Add:

- **Views as tabs:** Questions · Claims (crosslinks) · Chain links · Experiments (cards and
  dead-ends) · Attempts · Sources. Questions is first.
- **Questions view** from `atlas/questions/`: one row per question with `asks`, the statement,
  the number of answers, the **strongest answer label**, and the computed status from
  `verify.weakest_link.question_status`, so the site and CI can never disagree. Today that is 20
  question files (all physics): 2 contested, 18 open, 0 answered.
  - The status footnote states the rule exactly as the code computes it: *open* = no answer at
    MAINSTREAM-HYPOTHESIS or above (this includes "no answers recorded" and "answers recorded, all
    CONJECTURE or weaker", which is why the row also shows the answer count and the strongest
    label); *contested* = two or more answers at MAINSTREAM-HYPOTHESIS or above; *answered* =
    exactly one answer at MAINSTREAM-HYPOTHESIS or above, and it is ESTABLISHED.
  - The line "Labels are the atlas team's (an AI team), not externally human-refereed and not a
    field's consensus" sits at the top of the Questions view.
  - The 43 rival sets that have no question file yet (on `15d2712`: 22 history, 10 chemistry, 5
    physics, 2 biology, 3 religion, 1 philosophy; counted by `make validate`) are shown **in the same list**, in the same table, marked "question file not written
    yet" with their set id, not under a collapsed heading, so the view does not read as a
    physics-only atlas.
- **Filters:** Field · Label (grouped: Strength / Provenance / Experiment ladder) · Stage ·
  Question · Needs a plain summary. Each filter shows its count.
- **Sources view:** each source with its resolved link and the records that cite it.
- **Paged results** with a smaller first payload: `data/index.json` split per view so the first
  screen needs well under 1 MB.

Mockup: `docs/design/inner-pages/mock-registry.png`.

## Graph and Full map: one Map with two modes

Decision proposed: **merge** them into `map.html` with modes, because their jobs overlap (the
Graph's 15 stages and 25 links are a subset of the Full map's nodes and edges) and two pages with
two legends and two control sets confuse more than they help.

**Who arrives and why:** someone who wants the shape of the whole thing, or where one record sits.

**In 10 seconds:** the atlas is a branching chain of stages from rules to minds, with fields
hanging off it; each mode's legend names what its colours mean. No page says "colour is how sure
each relation is": in neither mode is colour the strength label.

- **Chain mode (default):** the 15 stages drawn as the DAG they are, in 2D (s07 Stars requires
  s03, s04 and s07g; s11 Life requires four stages), not a straight spine, so no one reads "each
  stage depends only on the one before". The 25 atlas links between stages are coloured by
  **provenance** (DERIVED, IMPORTED, DERIVED-UNDER-ASSUMPTION, CONJECTURE, CONTESTED), and the
  legend is headed "Provenance: where the link comes from". Dials are small markers on the stages
  for which an atlas link states a dial window.
  - Gaps mode stays. Ghost edges (where no link is recorded) are drawn **dashed, in their own
    muted colour**, with their own legend entry "no link recorded", and the legend says "Ghost
    edges are not links".
  - 3D stays as an optional, low-priority "3D" toggle in this mode, lazy-loaded only when asked,
    with three.js vendored into the site so it never depends on a CDN; it is dropped if the
    vendored build is not small (the 2D Chain mode shows the same data).
- **Everything mode:** the current Full map, but opened on one field or one record (from a `#id`
  link) rather than on the whole hairball.
  - Colour is **edge class** and the legend is headed "Edge class: what kind of relation the file
    states" (causal, constraint, mathematical, evidential, thematic, provenance). The legend is
    also the filter (click a class to hide it).
  - Strength is a **second channel**, never the hue: line style (solid ESTABLISHED, long dash
    MAINSTREAM-HYPOTHESIS, short dash CONJECTURE, dotted ANALOGY-ONLY) plus the label chip in the
    side panel. The legend says plainly that most causal-class edges are CONJECTURE (on `15d2712`:
    of 274 crosslinks classed causal, 210 CONJECTURE, 57 MAINSTREAM-HYPOTHESIS, 7 ESTABLISHED;
    computed at build time, not typed in).
  - The coverage paragraph stays, in plain words: one typed link adds several edges (hub edges
    that place a crosslink's two ends in their fields, plus record-to-record edges), most edges
    are thematic, and rivals are not drawn to each other (each rival answer gets an edge to its
    question hub). The legend shows **distinct typed links next to edge counts** for each class.
  - Ghost edges never appear in Everything mode. "No edge is inferred" becomes, for the merged
    page: "Every solid edge is stated in a file. Dashed grey lines (Chain mode, Gaps) mark where
    no link is recorded."
- **Shared:** one side panel (the record summary with a link to its record page), one search, one
  "Copy link". Each mode has exactly one legend, with the axis named in its heading; the two
  legends never share a heading, so a reused hue cannot be read as the same meaning. Orphans and
  empty field pairs stay as the list below the map (they are the missing parts of the map, which
  is honest and useful to contributors).
- `graph.html` and `fullmap.html` redirect to the matching mode, keeping their hash state.

Delete: the duplicate legends (paragraph + checkboxes + floating box become one legend-filter),
the empty "Honesty label / Node type" headings that render when data fails to load (replaced by
an explicit "Could not load the map data" message with a link to the Registry).

Mockup: `docs/design/inner-pages/mock-map.png`.

## Lab

**Who arrives and why:** someone who clicked "Open the Lab" or "Try it in the Lab" and wants to
change a constant and see what happens.

**In 10 seconds:** you are changing the dials of a universe; the grid shows, for each stage of the
chain, whether its physical preconditions (as the locked rules encode them) are still met; this is
a consequence table of necessary conditions, not a simulation and not a prediction.

No text on the page says a stage "works" or asks "what still works". PASS means "no physical
precondition the locked rules encode has failed"; it never means the stage happens. At our own
dials the engine returns PASS for s00-s10 and OPEN for s11 Life, s12 Minds and s13 Carers ("not
settled by physics"), and Life is never PASS anywhere in the dial ranges. The status legend says
this in one line.

Keep: the two-dial map, the stage list with status borders, all dials, Compare to ours, Copy
link, Save run, My runs, the engine choice, every honesty line.

Change:

- **Explain first, then controls:** a short intro above the map, replacing the banner about
  borders and pills. Draft: "Move a dial and the grid shows which stages' physical preconditions
  the locked rules still meet. The locked rules are a hand-coded table of thresholds from cited
  papers (Barnes, Adams, Tegmark and others), with frozen tables for other numbers of dimensions.
  It is a consequence table of necessary conditions, not a simulation of a universe. The ring is
  our universe. Locked evaluation of necessary conditions, not a prediction."
- **"Held fixed" strip**, always visible directly under the map (not in Details), built from the
  engine, not typed in: Newton's G and the single time dimension are fixed (`LOCKED_NOT_DIALS`);
  proton mass is fixed when beta (m_e/m_p) varies; and the map varies two dials while the other
  four sit at the values on the board (named). These are the scope of every status on the page,
  not jargon. The sensitivity caveat ("Holds only while the other dials stay at the values on this
  board ... A change of status is not a range that unconditionally breaks a stage") stays beside
  any sensitivity readout.
- **Guided presets** as buttons above the dials, stored in `site/presets.json`, owned by Physicist
  (CODEOWNERS), rule first and values second:
  - Each preset records its **rule** ("alpha x 0.5", "beta x 10", "n = 4", "arrow = 0") and the
    dial values that rule gives. The rule is fixed before anyone looks at the map; no value is
    chosen because it lands in a dramatic region.
  - The file stores **dial values only**, never an outcome ("kills stars"). The status always
    comes live from the engine, so an engine change cannot leave a stale claim.
  - "Our universe" is not a literal in the file: it reads `OURS` from `engine/atlas.js` (which
    equals `ours` in `dials/*.yaml`). A preset resets every dial it does not name to ours, so a
    preset link is reproducible.
  - A test (`site/check-presets.mjs`, run by `make validate`) fails if a preset names a dial that
    is not in `dials/`, sets a value outside that dial's `range`, leaves a non-named dial off ours,
    or carries any field other than name, rule and values.
  - Names describe the dial change in the dial's own terms (round 1 names were inaccurate):
    *Our universe*; *Fine-structure constant halved* (alpha x 0.5); *Electron/proton mass ratio
    x 10 (proton mass fixed)* (beta x 10); *4 space + 1 time dimensions (n = 4)*, with a note that
    the engine's n != 3 result comes from frozen tables for orbit stability and hydrogen (one
    mechanism, not a full 4+1 physics study); *Equilibrium start (no low-entropy past), arrow =
    0*, with a note that the laws stay time-symmetric as in ours and what is removed is the
    low-entropy past (arrow = 2, irreversible laws, is a different setting).
  - No preset is named by an outcome ("no stars", "no chemistry"): such names would be results
    someone searched for. If wanted later, they appear as "dial settings where the engine
    currently reports X", computed by a script at build time, clearly labelled as computed.
- **One legend per axis:** "Run status (computed now)" for the borders and "Stored label (from the
  records)" for the pills, each with its own heading, so CONTESTED appearing on both axes is
  explained rather than confusing.
- **Engine jargon into Details:** the engine version string `atlas@locked-...` and coverage move
  into a "Details" disclosure under the map. The sample line stays visible and stays **computed
  from the grid** as today ("Locked sample N" for the stored sample, 41x41; "Live sample N" for
  the live map, 15x15); it is never a fixed string.
- **The two engines stay visibly different kinds of thing.** The engine selector may move into
  Details, but the lattice section always carries a visible one-line label: "Universe Starter: a
  toy lattice simulation, not the map above. Its frames show mechanisms; they never predict
  chemistry or life." Its beta is a gauge coupling and is labelled differently from the atlas's
  beta (m_e/m_p), as MODELS.md requires. Free play keeps its exploration banners.
- **Cosmological constant and dimensions panel** (today's "more views"): kept, with its lambda
  thresholds (189, -7.09, t = 36.7/sqrt|x| Gyr) and the dimension table and their caveats, placed
  under the two-dial map as "More views". Nothing in it is removed.
- **Phone:** dials first under the map, stage list collapsible, map square and full width.

Mockup: `docs/design/inner-pages/mock-lab.png`.

## Labels (split out of the Registry)

`labels.html`: the three axes (Strength, Provenance, Experiment ladder) as three short sections,
each label with one plain sentence, its colour chip and a link to the Registry filtered by it.
The front door's "Labels" link already points here in spirit (`registry.html#labels`).

## House style

All inner pages move from `styles.css` to the family house style of `home.css`: warm paper by
day and ink by night (both, following `prefers-color-scheme`), one serif for headings, system sans
for reading, `--mono` for ids, no web fonts. `styles.css` keeps only what the Lab and Map need
(canvas layout), with every colour as a variable defined in light and dark. The label palettes
stay distinct per axis, as on the front door (strength: one hue, darker is stronger).

## Honesty lines kept

The **meaning** of each line is the contract; the quoted wording is today's and may become plainer.
Each line gets a stable id. The first build PR adds `site/honesty-lines.json` (id, meaning, today's
wording, pages it must appear on, and a short required phrase) and `site/check-honesty.mjs`, run
by `make validate` in the style of `check-models.mjs`: it builds the site and fails if any listed
id's required phrase is missing from a page it must appear on. A PR that rewords a line updates
the phrase in the same PR, with the reason, so dropping a line can never pass silently.

| id | meaning (today's wording, source) | pages |
| --- | --- | --- |
| `toy-mechanisms` | "Toy simulations show mechanisms. They never predict chemistry or life." (registry.html) | Registry Experiments, Lab lattice section, card pages |
| `cards-conjecture` | Experiment cards stay CONJECTURE until the gate checker reruns and signs them; above CONJECTURE needs a `gate` signature; agents cannot promote their own cards | Experiments view, card pages |
| `prototype-unsigned` | "unsigned prototype check, not a label" (app.js, playground.js, llms.txt); the 98 gate-prototype cards stay CONJECTURE | card pages, llms.txt |
| `dial-no-label` | "Setting a dial ... does not change a label" | Lab, Registry |
| `status-not-label` | "A status is not a label. Opening this does not promote a link." (atlas-shell.js) | Lab, stage pages |
| `live-no-promote` | "Live verdicts never promote cards"; "Live · not a promotion" (playground.js, engine-views.js, lab.html) | Lab |
| `locked-not-prediction` | "Locked evaluation, not a prediction" (plus "of necessary conditions"); "relative consequences under the stated assumptions, not a history of our universe" | Lab, Map |
| `pass-not-works` | PASS = no encoded physical precondition failed; it never means the stage happens (new, plainer statement of what the engine already returns) | Lab |
| `sample-computed` | "Locked sample N" / "Live sample N", built from the grid; the ring is our universe when the other dials are at ours; colour is stage status under the locked rules, not a prediction (atlas-shell.js) | Lab |
| `held-fixed` | G and one time dimension fixed; proton mass fixed when beta varies; the other four dials at board values | Lab |
| `sensitivity-conditional` | "Holds only while the other dials stay at the values on this board ... A change of status is not a range that unconditionally breaks a stage." (models/atlas.js, atlas-shell.js) | Lab |
| `free-play` | "Free play. Exploration. Values may leave the locked ranges. This is not a claim." and the off-lock "Example data only — not a claim" banners (playground.js) | Lab |
| `example-no-verdict` | "Example data" stamp; a model with `example: true` never shows an engine verdict (MODELS.md, views.js) | Lab, views |
| `starter-not-card` | Starter frames come from the pinned Universe Starter and are not the card beside them; the Starter is a toy lattice simulation, not the map; its beta is a different symbol (lab.html, engine-views.js, MODELS.md) | Lab |
| `edge-not-claim` | "An edge is not a claim"; "Live runs do not add or promote links"; "Nothing here changes a label" | Map |
| `solid-edges-stated` | Every solid edge is stated in a file; dashed lines mark where no link is recorded (replaces "No edge is inferred", scoped) | Map |
| `ghost-not-link` | "Ghost edges are not links"; "no link recorded" | Map (Chain, Gaps) |
| `colour-axis-named` | Each legend names its axis (provenance or edge class); colour is never the strength label | Map |
| `untyped-not-dependency` | "Linked records (dependency not yet typed)" for untyped refs; weakest-link flags shown | record pages |
| `ai-reviewed` | Reviewed by an AI team, not externally human-refereed; labels are not a field's consensus | every footer, Questions view, record pages |
| `gate-count` | the computed count of gate signatures and of legacy cards (null arm not run) | Experiments view header |

## Settled in round 1

Both reviewers agreed on the five open questions; the proposal now states them as decisions:

1. Graph and Full map merge into `map.html` with Chain and Everything modes; `graph.html` and
   `fullmap.html` redirect with their hash state (including `graph.html#...` states).
2. Static record pages at `r/<id>/` with `.json` and `.txt` twins; hash routes redirect.
3. Questions is in the main nav.
4. Presets live in `site/presets.json`, owned by Physicist, with the rules and tests in the Lab
   section.
5. 3D is optional and low priority: lazy-loaded with vendored three.js, dropped if the build is
   not small.

## Build order (later rounds, one PR each)

1. House style + header/footer on all inner pages; record pages and Labels page.
2. Registry (views, filters, Questions, Sources, split payload).
3. Map (merge, modes, redirects, vendored three.js).
4. Lab (intro, presets, legends, details, phone layout).

Each build PR also measures and states the first-screen payload (target well under 1 MB) rather
than assuming it.

## Changes since round 1

Physicist (changes) and Mathematician (approve with three precision points):

- Lab intro is about physical preconditions, never "what still works"; PASS is defined; the
  locked rules are named as a consequence table of necessary conditions (Physicist 1).
- "Held fixed" strip under the map; the sensitivity caveat kept; the Universe Starter keeps a
  visible "toy simulation, not the map" label and its own beta label; the lambda and dimensions
  panel is kept (Physicist 1, 4, 5).
- Honesty lines: completed (free play, example data, sensitivity, status-not-label, live not a
  promotion, Starter, ghost edges, unsigned prototype), sample size computed, each line given an id
  with a build test that fails if one is dropped (Physicist 2).
- Map: a legend per mode with the axis named, never "colour is how sure"; strength as line style
  in Everything mode; hub-edge coverage paragraph and distinct typed-link counts kept; ghost edges
  dashed with their own legend entry and "No edge is inferred" scoped; Chain mode drawn as a DAG
  (Physicist 3).
- Record pages: "Linked records (dependency not yet typed)" for untyped refs and weakest-link flags
  shown (Physicist 3); typed `depends_on` with each target's label, and `rivals` / `illustrates`
  under their own headings, never under "Rests on"; question status inside the question box, not
  beside the Strength chip (Mathematician 1, 2).
- Presets: rule first, values only, `OURS` read from the engine, a check script, names in the
  dial's own terms, no outcome-named presets; "Try it in the Lab" names a dial only where a link
  states a dial window (Physicist 4).
- Questions view: the status footnote matches `question_status` exactly (Mathematician 3); answer
  count and strongest label shown; the 43 rival sets without a question file in the same list; the
  AI-team line on the view (Physicist, Registry notes).
- Field filter: 11 values from the data, computed, not "about 15" (Physicist, Registry notes).

Not changed: no engine, label or label-meaning change is proposed. The mockups under
`docs/design/inner-pages/` are round 1 wireframes for layout only; where they differ from this text
(the "colour is how sure" line, the straight Chain spine, the "contested" pill beside the Strength
chip, the round 1 preset names) this text governs, and the build PRs carry real screenshots.
