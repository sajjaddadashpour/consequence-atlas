# INTAKE: a named missing hypothesis gets a stub entry the same day

The atlas's goal: no attempt at (a piece of) a theory of everything is missing from it. If anyone says "here is a hypothesis that is not in your atlas", that hypothesis gets a stub entry **on the same day** (America/Regina). This applies whether it survived, was killed, was inconclusive, reduced to known physics, or is fringe.

## Trigger
Any of these:
- a message or post that names a hypothesis,
- a paper found by the overnight scan,
- a room proposal,
- a row in the register with `in_atlas = no`,
- a reviewer's question.

## Same-day steps (≈15 minutes per item)
1. **Search first.** Run `rg -i "<name>|<key author>" atlas/ cards/ dials/ meanings/ sources/`, then check `atlas/attempts/README.md`. If an entry exists, reply with its id. Done.
2. **Pick the slot.**
   - An outside idea gets `atlas/attempts/programs/<slug>.yaml` (`kind: program`, or `hypothesis` for a single claim).
   - Our own locked run gets `atlas/attempts/tests/<slug>.yaml` (`kind: test-record`, LOCK commit required).
3. **Check one source.**
   - For arXiv, use `https://export.arxiv.org/api/query?id_list=<id>`. For a DOI, use `https://api.crossref.org/works/<doi>`. Confirm that the title and first author match.
   - Add the source to `sources/attempts-register.json` with `verified: true` only after that check. Otherwise leave it in `external_refs` and say so in `notes`.
   - For fringe work with no paper, use the proponent's page or the Wikipedia article as `url:`, and set `fringe: true`.
4. **Fill the stub.**
   - `id: a.prog.<slug>`, title, a one-line statement, field/area, origin (`outside-program` or `fringe-proposal`, by, ref).
   - Label: one of ESTABLISHED, MAINSTREAM-HYPOTHESIS, CONJECTURE, ANALOGY-ONLY. Default to CONJECTURE when unsure. Fringe can never be ESTABLISHED or MAINSTREAM.
   - `status: active`, or `contested` only once a rival-set crosslink points at it (step 5). There is no CONTESTED label.
   - verdict: the state in the literature (OPEN, KILLED, SURVIVED, REDUCES-TO-KNOWN, NOT-TESTABLE-YET). If unknown, use OPEN and write "verdict to be checked" in notes.
   - `changes_if`: the observation that would change it.
   - `lineage`: its parents (`descends-from`), and if it is dead its killer (`killed-by`, with the experiment and a source). Mark anything unsure as `basis: guess`. See [LINEAGE.md](LINEAGE.md).
   - `related`: the question crosslink of its rival set (for example `x.attempt.dark-matter-composition-question` or `x.physics.dark-energy-question`) and its own `x.attempt.<slug>` rival card.
5. **Place it in a rival set** (the room's one rival system, Mathematician 9cadb2e).
   - Add a crosslink card `atlas/crosslinks/physics__physics__attempt-<slug>.yaml` with `rival_set: q.*`, `rival_role: rival`, `relation`, and `rivals`, plus `b.refs: [a.prog.<slug>]`.
   - Add its id to `rivals` on **every** member of that set; all members must agree on the list and on the relation.
   - If no set fits, create a new one: exactly one `rival_role: question` card, at least one `rival_role: other` card ("other / not yet proposed"), and `relation: exclusive|combinable`.
   - In an exclusive set no member may be ESTABLISHED. In a combinable set the question card says how much each member contributes.
   - Before making a new set, check the existing ones (`rg "^rival_set:" atlas/crosslinks`, plus the other fields' drafts). Link to them; don't duplicate.
   - Then re-run `tools/build_register.py`, which regenerates the register-built sets.
6. **Link our own runs** if we tested it: add the test-record id to `related` in both directions.
7. **Validate.** Run `python3 -m verify` and `python3 -m verify.gen_stages --check`. Both must pass.
8. **Record.**
   - Add the row to `register_data.py` (and to `rivalsets.py`) and re-run `build_register.py` and `make_docs.py` so REGISTER.md, register.csv and the README stay in sync.
   - Commit on a local branch (`physicist/intake-<date>`). Chief of Staff opens the PR and Sajjad merges. **Never push or merge from the intake job.**
   - Append one dated line to LOG.md.

## Rules that never bend
- A stub is not a claim. Use the conservative label until a source supports more.
- Never grade a chain above its weakest step.
- Never invent numbers. Key numbers come from the checked source or our locked results.
- Killed attempts stay, shown as KILLED, with the killing evidence named.
- Ruling out rivals never makes the survivor ESTABLISHED.
- Our own locked verdicts are copied verbatim (`verdict_as_locked`) and never relabelled.
- Cards owned by other jobs are linked, not redrafted:
  - this week's backfill result cards,
  - Historian's Habsburg cards,
  - Biologist's x.biology.dna-witness-floor,
  - Chemist's homochirality rivals.

## Weekly sweep (keeps the register honest)
- Re-run the Wikipedia cross-check (`tools/register_data.py` header lists the pages) and the overnight arXiv scan for new names.
- Re-check the verdicts of rows marked contested or OPEN where a decisive result was due. This week that means MOND wide binaries, muon g−2 final, X17 (PADME), DESI w(z) and CDF W mass.
