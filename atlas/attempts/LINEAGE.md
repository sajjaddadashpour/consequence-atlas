# LINEAGE: the family tree of attempts

Rival sets say which attempts compete for the same question. Lineage says how attempts are related to each other over time: which grew out of which, which one turns into another in a limit, what killed each dead attempt, and which attempts make the same prediction.

Lineage edges are listed on the attempt that the edge starts from, in its `lineage:` field. Each edge has a `type`, a target `to` (another attempt id), and a `basis`.

```yaml
lineage:
- type: descends-from
  to: a.prog.kaluza-klein
  basis: standard
- type: killed-by
  experiment: Michelson-Morley interferometer null result (1887)
  basis: cited
  sources: [reg.aether]
- type: shares-prediction
  to: a.prog.starobinsky
  basis: standard
  prediction: n_s ~ 0.965 and r ~ 0.003-0.004
```

## The four types

| type | means | direction |
|---|---|---|
| `descends-from` | This attempt grew out of `to`. It came later and built on it, or answered it. | child to parent |
| `reduces-to` | `to` is recovered from this attempt in a limit, a special case, a symmetry-breaking chain, or an equivalence. | general to specific |
| `killed-by` | This attempt, or the `part` that is named, was excluded by `experiment`. `to` is optional. Set it only when the killing result has its own attempt record, for example `a.prog.proton-decay`. | dead to killer |
| `shares-prediction` | This attempt and `to` predict the same observable, named in `prediction`. | undirected, so list it on one side only |

A killer can be an experiment, an observation or a no-go theorem. Say which in `evidence_kind` (the default is `experiment`).

## Basis: how sure the edge is

- `cited` means a source in `sources` states this link directly. The validator checks that the source id exists.
- `standard` means the link is textbook history of physics, but no checked source is attached yet. `external_refs` may name one, and those are not verified.
- `guess` means the link is a judgement call by whoever added the edge. It needs review before anyone relies on it. Say why in `note`.

A lineage edge is never stronger than its basis. A `guess` edge is a prompt for review, not a claim.

## What the validator checks

`python3 -m verify` checks the following:

- every `to` is an attempt in this tree;
- there are no self-edges and no duplicates;
- `descends-from` and `reduces-to` each have no cycles;
- `shares-prediction` is declared on one side only, and it has a `prediction`;
- `killed-by` has an `experiment` and at least one entry in `sources` or `external_refs`. If the attempt's verdict is not `KILLED`, the edge must say which `part` was killed (for example the quartic Horndeski sector, or the new-physics reading of an anomaly that reduced to known physics);
- `basis: cited` has `sources`, and every cited id exists in `sources/`.

One warning lists the KILLED programs that do not name their killer yet.

## On the full map

`verify/gen_fullmap.py` draws every lineage edge that has a `to` as class `lineage`, with relation `lineage-<type>`. The edge label is its basis. A `killed-by` edge without a `to` stays in the file but is not drawn, because the map holds only nodes that have records.

## When adding a new attempt (INTAKE step 4)

Add its parents (`descends-from`) and, if it is dead, its killer (`killed-by`, with the experiment and a source). Mark anything you are not sure of as `basis: guess`.
