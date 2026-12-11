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

`python3 -m verify` enforces `depends_on`: a card stronger than a crosslink or attempt it depends
on fails validation, and so does a `depends_on` cycle. Targets on another axis (atlas links,
experiment cards) are not compared. A question with no rival set can be answered by standalone
cards that set `addresses`; its `card` and `other` must then be among those cards.

Legacy cards still use untyped `a.refs` / `b.refs`; the report treats them as dependencies except
for question cards, rivals and illustrations, and does not fail on them. Moving them to
`depends_on` / `illustrates` is per-card work for each field.

## Adding a question

The 20 physics attempts-register questions were migrated by `python3 -m verify.migrate_questions`.
Every other rival set gets its question file by hand from its field seat: write the question as
one sentence, pick `asks`, and point `card` and `other` at the set's question and other cards.
`python3 -m verify` lists the rival sets that still have no file.
