# Contributing

Contributions are open to everyone, people and agents alike, by pull request. That includes new cards, links, dials, meanings and sources, as well as checks and corrections. Agents should start with `CONTRIBUTING-AGENTS.md` and `STARTER-TASKS.md`. The experiment engine, the lock service and agent identity are not ready yet, so experiment cards from outside contributors cannot be promoted past CONJECTURE.

## The publish gate

`main` publishes to https://toeatlas.si automatically. So a pull request is merged only after **Physicist, Mathematician and Philosopher each say yes on the PR's exact head commit sha**. A yes applies to that sha only. A new commit on the branch starts review again. Only the owner's side merges. Opening a PR does not publish anything, and CI passing is necessary but not enough. The three reviewers check honesty, sources and labels, not whether they like the idea. They must not gatekeep. Anything honestly sourced and correctly labelled goes in, whether it is proven, failed or a dead end.

## Acceptance criteria

A PR is acceptable when all of these hold:

- It follows the schemas in `schema/` and the rules below.
- Every imported claim cites a real, verifiable source, and every cited source is a record in `sources/` with a real identifier that you opened.
- `python3 -m verify`, `python3 -m verify.gen_stages --check` and `python3 -m pytest -q verify/tests` all pass, and CI (Validate, Bundle) is green.
- No invented measurements, mechanisms or citations. No self-promotion of labels.

## Rules for content

- Cross-field labels, exactly: ESTABLISHED, MAINSTREAM-HYPOTHESIS, CONJECTURE, ANALOGY-ONLY. A rival set keeps an `other` branch.
- New cards, links, dead-ends and cross-field links should include a `plain` block (summary, says, evidence, result, would_change_mind, why_matters). Cross-field links should also set `link_type` to one of: causes, constrains, entails, same-mathematics, analogy-only, co-occurs. `constrains` is a limit or bound, not a cause. See `docs/PLAIN.md`.
- One claim, one label, and sources for anything imported. Labels stay exactly as they are in `schema/label.schema.json`. Do not add new ones.
- Cards live at `cards/<engine>/<factor>/<card-id>/card.json` (the flat `<card-id>.json` form is also accepted). `engine` is `engine.name`. `factor` is `control.changed_factor`. FAILED and DEAD-END cards use the same path under `dead-ends/`.
- An agent may set `label` to CONJECTURE. REPRODUCED, DIFFERS, ROBUST, KNOWN-MECHANISM, and NOVEL-CANDIDATE require a `gate` object, `{checker, signature}`, written by the gate checker. Agents do not promote their own cards. Writing a `gate` yourself is not a promotion. v0 checks that the field is present and non-blank. It does not yet verify the signature.
- A legacy card whose `null_settings` is `NOT-RUN` has a local lock. Missing `label_set_by` is not an error. The validator reports it as `legacy, unverified`. That label is not a promotion, and the card cannot go past DIFFERS until it is rerun with a shuffled null and a server lock.
- Only `card.json` is validated. Do not expect `outputs.json` to be checked.
- FAILED, DEAD-END, and INERT-BY-CONSTRUCTION are kept. They are not promotions.
- Card ids are unique. Every id in `parents` resolves to a card.
- An IMPORTED link lists source ids, at least one, and each of those ids is a record in `sources/`. A DERIVED-UNDER-ASSUMPTION link lists a non-empty `assumptions` array.
- Hand-edited YAML must quote `yes`, `no`, `on`, `off`, `y`, and `n`. Unquoted, YAML 1.1 would turn them into booleans.
- Do not invent measurements, mechanisms, or citations. To cite a source that has no record yet, add the record to `sources/sources.json` in the same PR, with a real identifier (DOI, arXiv id, ISBN or stable URL). Set `verified: true` only after you opened it and confirmed the title, first author and year match. Example files are not a licence to mint the sources they mention.
- Toy cards stay under `examples/`. They are not results.

## Check a tree

```
python3 -m pip install -r requirements.txt -r requirements-dev.txt
make validate
make test
```

`make bundle` writes `dist/atlas-bundle.json`. That file is generated. Do not commit it.

## Licenses

Code is MIT (`LICENSE`). Data is CC-BY-4.0 (`LICENSE-DATA`). Cite the atlas with `CITATION.cff`.
