# Inner pages: Registry, Lab, Graph, Full map

Design proposal for Board item `0006-inner-pages-house-style` (round 1). Nothing here is built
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
   (open / contested / answered).
4. **Check a claim's sources** → every record page ends with its sources, each resolved to a link
   a reader can open (DOI, arXiv, ISBN, URL; the resolver from item 0002), plus "Edit on GitHub",
   `.json` and `.txt` twins.
5. **Try it in the Lab** → a Lab link that opens with the relevant dial preset and the stage
   highlighted.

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
  what it depends on / what depends on it (typed `depends_on`, `addresses`, `rivals`,
  `illustrates`, untyped refs shown as "linked") → breaks_if → steps → sources → file path,
  history and twins.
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
- the 152-entry Topic list (replaced by Field, built from `a.field` / `b.field` and card
  families, about 15 values);
- "Plain-English summary not written yet" as a card headline (shown as a small "needs a plain
  summary" tag instead, which is also a filter for contributors).

Add:

- **Views as tabs:** Questions · Claims (crosslinks) · Chain links · Experiments (cards and
  dead-ends) · Attempts · Sources. Questions is first.
- **Questions view** from `atlas/questions/`: one row per question with `asks`, the statement,
  number of answers and the computed status (open / contested / answered) from
  `verify.weakest_link`, so the site and CI can never disagree. The 43 rival sets without a
  question file are listed under "Questions still to be written" with their set id.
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

**In 10 seconds:** the atlas is a chain from rules to minds, with fields hanging off it; colour is
how sure each relation is.

- **Chain mode (default):** the stage spine left to right in 2D, the 25 links between stages
  coloured by label, dials as small markers on the stages they gate. Gaps mode stays (it shows
  weak and missing steps). 3D stays as a "3D" toggle in this mode, loaded only when asked, with
  three.js vendored into the site so it never depends on a CDN.
- **Everything mode:** the current Full map, but opened on one field or one record (from a
  `#id` link) rather than on the whole hairball; the six edge classes stay, explained once in a
  legend that is also the filter (click a class to hide it).
- **Shared:** one side panel (the record summary with a link to its record page), one search, one
  "Copy link", one legend. Orphans and empty field pairs stay as the list below the map (they are
  the missing parts of the map, which is honest and useful to contributors).
- `graph.html` and `fullmap.html` redirect to the matching mode, keeping their hash state.

Delete: the duplicate legends (paragraph + checkboxes + floating box become one legend-filter),
the empty "Honesty label / Node type" headings that render when data fails to load (replaced by
an explicit "Could not load the map data" message with a link to the Registry).

Mockup: `docs/design/inner-pages/mock-map.png`.

## Lab

**Who arrives and why:** someone who clicked "Open the Lab" or "Try it in the Lab" and wants to
change a constant and see what happens.

**In 10 seconds:** you are changing the rules of a universe; the grid shows which stages of the
chain still work under the locked rules; this is a consequence map, not a prediction.

Keep: the two-dial map, the stage list with status borders, all dials, Compare to ours, Copy
link, Save run, My runs, the engine choice, every honesty line.

Change:

- **Explain first, then controls:** a two-sentence intro above the map ("Move a dial ... The ring
  is our universe ... locked evaluation, not a prediction"), replacing the banner about borders
  and pills.
- **Guided presets** as buttons above the dials: *Our universe*, *Weaker electromagnetism*,
  *Heavier electrons*, *Four space dimensions*, *No arrow of time*. A preset only sets dial values
  and lets the engine compute; each preset's text describes the dial change, never the outcome.
  Which presets to offer (and their exact dial values) is for Physicist to set in the build PR.
- **One legend per axis:** "Run status (computed now)" for the borders and "Stored label (from the
  records)" for the pills, each with its own heading, so CONTESTED appearing on both axes is
  explained rather than confusing.
- **Engine jargon into Details:** the engine selector, `atlas@locked-...`, coverage and sample
  size move into a "Details" disclosure under the map. The "Locked sample 41x41 ..." line stays
  visible (it is an honesty line).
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

Each build PR lists these and where each now appears (wording may get plainer; meaning may not
change):

- "Toy simulations show mechanisms. They never predict chemistry or life."
- Experiment cards stay CONJECTURE until the gate checker reruns and signs them; a label above
  CONJECTURE needs a `gate` signature; agents cannot promote their own cards.
- "Setting a dial ... does not change a label" (Lab and Registry).
- "Locked evaluation, not a prediction"; "The map is relative consequences under the stated
  assumptions, not a history of our universe."
- "Locked sample 41x41. The ring is our universe when the other dials are at ours. Colour is stage
  status under the locked rules, not a prediction."
- Map: "No edge is inferred"; "An edge is not a claim"; "Live runs do not add or promote links";
  "Nothing here changes a label"; "Ghost edges are not links."
- Reviewed by an AI team, not externally human-refereed (front door; repeated in every footer).
- 0 gate signatures and 70 legacy cards (null arm not run): shown on the Experiments view header.

## Open questions for reviewers

1. Merge Graph and Full map (proposed) or keep two pages with distinct jobs?
2. Static record pages at `r/<id>/` (proposed) or keep hash routes only?
3. Questions in the main nav (proposed) or only as a Registry tab?
4. Lab presets: are the five above the right ones, and should they live in a data file Physicist
   owns (`site/presets.json`) rather than in code?
5. Should the 3D view survive at all, given the Chain mode in 2D shows the same thing?

## Build order (later rounds, one PR each)

1. House style + header/footer on all inner pages; record pages and Labels page.
2. Registry (views, filters, Questions, Sources, split payload).
3. Map (merge, modes, redirects, vendored three.js).
4. Lab (intro, presets, legends, details, phone layout).
