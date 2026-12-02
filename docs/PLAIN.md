# Plain-English layer

Every record (experiment card, dead-end, atlas link, cross-field link) may carry a `plain` block. It is written for a curious non-specialist. It is the first thing a reader of the site sees. The technical record sits below it, in a collapsed "Technical record" section.

The block is optional while legacy records are filled in. `python3 -m verify` warns, once per record kind, how many have none. `python3 -m verify.plain_report --missing` lists them.

## Fields (schema/plain.schema.json)

```yaml
plain:
  summary: One plain line for lists and search (20-220 chars, no line breaks).
  says: What this card says, in everyday words.            # up to 600 chars
  evidence: How it was tested, or what the evidence is.     # kind of evidence + who supplied it
  result: What came out. Say "nothing yet" if untested.
  would_change_mind: What would make us drop or change it.   # mirrors breaks_if
  why_matters: Why it matters to the whole picture.          # or "little so far"
  written_by: Optional. Role or person who wrote it.
```

Aim for 3 to 6 sentences across the five body fields. No jargon, or explain it in the same sentence.

## Honesty rules

1. Say only what the record and its cited sources say. No new facts, figures or sources.
2. Never read stronger than the label. The site adds a fixed status sentence from the label ("This is a guess we have not confirmed", and so on). Do not repeat or contradict it in `plain`.
3. If a source was not opened, or a step is assumed, say so in `evidence`.
4. Disputed numbers stay separate. Do not merge them into one range.
5. A killed, failed or analogy-only record says plainly what it is.
6. If the plain text and the technical record disagree, the technical record is right and the plain text is a bug.

`verify` lints the text (warnings only): strong words ("proves", "confirmed") on weaker labels unless negated; another label's name; numbers that do not appear in the record (rounding of a record number is allowed, integers up to 10 are ignored). A warning is a prompt for the reviewer, not a verdict.

## Link type (cross-field links only, optional)

`link_type` says in one word how a relates to b. The site shows it in plain words.

| value | shown as | meaning |
|---|---|---|
| `causes` | something in A produces something in B | a physical mechanism running in time (claim=cause, support=mechanism) |
| `constrains` | something in A limits what is possible in B | a limit or bound, not a cause (claim may be pattern or cause). Needs a stated mechanism or bound |
| `entails` | B follows mathematically from A | a theorem from assumptions, e.g. Noether; no process in time (claim=pattern, support=mathematics) |
| `same-mathematics` | A and B follow the same mathematics | same equations or universality class; neither follows from the other (claim=pattern) |
| `analogy-only` | A and B resemble each other | no shared mechanism or mathematics (support=analogy, label ANALOGY-ONLY) |
| `co-occurs` | A and B happen together in the record; no mechanism shown | a dated coincidence, for example a drought proxy lining up in time with a collapse; no mechanism or bound is shown (claim=pattern) |

`constrains` needs a stated mechanism or a bound (for example a crop yield falling below a subsistence threshold, or Landauer's limit). It does not produce anything, so it must not be treated as a cause: `claim` may be `pattern` or `cause`. A source that only shows two things lining up in time does not constrain anything: use `co-occurs`, or leave the link untyped. Do not default undated or unexplained coincidences to `constrains`.

`verify` warns when a link has none, and when the value contradicts `claim`, `support` or `label`. A `co-occurs` tag with `claim: cause` is a warning, not an error. Count links per field pair: `python3 -m verify.plain_report --pairs`.

## What the site does with it

- Card page: type and label, the title (the summary), the status sentence(s), the five plain sections, then the technical record.
- Lists and search: the summary is the main line and the id is small. Search also reads the plain text. A filter shows records with or without plain text.
- Records without a plain block show a readable title (from the id slug for experiment cards) and a note that the summary is not written yet. Their technical record opens by default.
