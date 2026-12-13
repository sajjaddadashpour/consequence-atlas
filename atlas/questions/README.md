# atlas/questions/

One file per open question: `<q-id>.yaml`, schema `schema/question.schema.json`.

A question is a hub, not a claim. It has **no label**. Its answers are crosslinks that point at it
(through `rival_set`, or `addresses` for a single answer) and each answer keeps its own label.
`python3 -m verify.weakest_link` computes each question's status from its answers:

- **contested**: two or more answers at MAINSTREAM-HYPOTHESIS or above;
- **answered**: exactly one such answer, and it is ESTABLISHED;
- **open**: anything else. Ruling rivals out never answers a question by itself.

`asks` says what kind of question it is: `how` (mechanism), `why` (origin, initial conditions,
fine-tuning or purpose), `what` (which thing or cause), `whether` (yes/no), `where-it-stops`
(ceilings and collapse) or `what-persists` (lock-in and selection). Answers to a `why` question
never lift an answer to a `how` question.

## Link kinds on crosslinks

| field | meaning | passes weakness? |
| --- | --- | --- |
| `depends_on` | this claim needs that record to hold | yes |
| `addresses` / `rival_set` | this card answers that question | no |
| `rivals` | competing answers to the same question | no |
| `illustrates` (each with `breaks_if`) | an example of a pattern found elsewhere | no, and never cited as support |
| `shares_mechanism` (each with `mechanism`, `breaks_if`) | this answer and another (usually to a different question) rest on one mechanism, e.g. the QCD axion for strong CP and dark matter | no; the report lists each cluster (re-review of partners after a verdict change is by hand) |
| `strains` (each with `question`, `effect`, `size`, `breaks_if`) | adopting this answer makes another question harder, easier or mixed (sign depends on the dataset) | no; the report lists the strains (no joint-consistency computation) |

A strain or mechanism that applies to a whole family of answers (every GUT rival and the SU(5) monopole strain, say) is recorded once, on a representative card, and says so in its text; the other members do not repeat it.

The last two are the cross-question layer. Without them no two questions share any evidence (forge
claude-why-pattern-v1), so patterns across questions cannot even be tested. `python3 -m verify.weakest_link`
prints unifier clusters (answers joined by `shares_mechanism` across two or more questions) and strains.

`python3 -m verify` enforces `depends_on`: a card stronger than a crosslink or attempt it depends
on fails validation, and so does a `depends_on` cycle. Targets on another axis are mapped onto the
strength axis where their label says how sure they are:

| target | label | effect on the card that depends on it |
| --- | --- | --- |
| atlas link | CONJECTURE, DERIVED-UNDER-ASSUMPTION, CONTESTED, ASSUMED | caps it at CONJECTURE (error if stronger) |
| atlas link | DERIVED, IMPORTED | no cap (these say where a link comes from, not how strong it is) |
| experiment card | CONJECTURE | caps it at CONJECTURE (error if stronger) |
| experiment card | FAILED, DEAD-END, INERT-BY-CONSTRUCTION | warning: a failed run cannot support a positive claim |
| experiment card | REPRODUCED | no cap (a toy reproduction shows a mechanism; it is not a strength) |
| stage, source, dial, other kinds | any | no cap |

The uncapped rows are the one escape hatch left. `python3 -m verify.weakest_link` (run in CI after
Validate) prints how many uncapped cross-axis refs there are, so the number stays visible.

A question with no rival set can be answered by standalone cards that set `addresses`; its `card`
and `other` must then be among those cards. A standalone card may not address a question that has a
rival set: it would change the question's status without the rival-set checks, so it must join the
set instead (validation error).

Legacy cards still use untyped `a.refs` / `b.refs`; the report treats them as dependencies except
for question cards, rivals and illustrations, and does not fail on them. Moving them to
`depends_on` / `illustrates` is per-card work for each field.

## Adding a question

The 20 physics attempts-register questions were migrated by `python3 -m verify.migrate_questions`.
Every other rival set gets its question file by hand from its field seat: write the question as
one sentence, pick `asks`, and point `card` and `other` at the set's question and other cards.
`python3 -m verify` lists the rival sets that still have no file.
