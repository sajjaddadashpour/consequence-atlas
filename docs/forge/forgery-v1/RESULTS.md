# forgery-v1 — RESULTS (2026-11-28, America/Regina CST)

LOCK 888e41e (code, validation ALL PASS committed with it, before the scored run). No `.py` file or LOCK.md changed after the lock
(`git diff` empty). Scored run: seeds 40–59 × 3 densities, 60 tasks, 15 s wall (cap 1 h), 106,326 forged/control rows, no budget stop.
`analyze_forgery.py` run unchanged. Raw rows: `results_forgery.jsonl.gz`; full tables: `analysis_output.md`; verdicts: `verdicts.json`. Not pushed.
**Disclosure carried from the lock:** the direction of several cells was visible on non-scored smoke seeds 900–904, so these are confirmations on fresh seeds,
not blind forecasts. Toy scope: 72 persons, internal consistency only; the link to the Privilegium maius and the Donation of Constantine is ANALOGY-ONLY.

## Integrity checks
- **True-record control:** 9,666 re-inserted true records, **0 false alarms** on every layer (0.0000).
- **DERIVED-NULL checks:** 135 (density × kind × level × access) groups where the derivation says the in-archive layer is 0: **0 violations**.
  Max scope radius of any newly violated constraint over all forgeries = **1**: this archive's rule set has no constraint reaching two steps out, so r = 2 and r = 3 are identical to r = 1 for the rules (DERIVED, confirmed).
- Copy channel: observed vs analytic catch probability agree (e.g. kind I T = 521: 0.537 / 0.516; IIa 0.733 / 0.714; IIIn 0.967 / 0.961).
- Power: every scored cell has ≥ 30 forgeries and ≥ 8 targets. **NOT-TESTABLE as locked in advance:** leaf omissions IIIl (2 targets), and IIIn with marker access (only 23 of 1,020 omissions are invisible to DNA; 4 targets).

## Detection rate per kind and forger knowledge (headline density, N = 14; in-archive `catch_in` = rule OR candidate set empty at K = 128; 95% cluster-bootstrap CI)
| kind | R (random) | r = 0 | r = 1 (careful) | r = 2, 3 | what can still catch the r = 1 fake | catch incl. independent copy (r = 1) |
|---|---|---|---|---|---|---|
| I birth re-dated inside the marriage (34 targets, 680 forgeries) | 0.368 [0.269, 0.468] | 0.368 | **0.000** | 0.000 | copy only (DERIVED 0 in-archive) | 0.537 [0.500, 0.572] |
| IIa invented marriage, random couple (800) | 0.981 [0.971, 0.990] | 0.499 [0.464, 0.533] | **0.000** | 0.000 | copy only | 0.733 [0.702, 0.763] |
| IIb invented "legitimising" marriage (8 pairs, 800) | 0.948 [0.931, 0.961] | 0.608 [0.448, 0.767] | **0.000** | 0.000 | copy only | 0.687 [0.626, 0.744] |
| IIIn omitted child with descendants (51 targets, 1,020) | 1.000 (dangling reference) | 1.000 | **0.977 [0.936, 0.999]** by DNA alone | 0.977 | **DNA markers**: a descendant's candidate set goes empty (K = 51: 0.931; K = 128: 0.977; records only K = 0: 0.059) | 0.997 [0.991, 1.000] |
| IIIl omitted leaf (2 targets, 40) | 1.000 | 1.000 | 0.000 | 0.000 | copy only | 0.975 (NOT-TESTABLE: 2 targets) |
Marker access (forger sees the DNA channel) changes nothing for careful fakes (their in-archive catch is already 0) and cuts random/r = 0 catch (kind I: 0.368 → 0.163).
**Silent-corruption rate (the important number), careful r = 1, headline:** kind I 0.001 at K = 128 (1 forgery in 680; 0.018 at K = 51, a lost-resolution case, never a wrong parent: SC_wrong = 0 everywhere); IIa, IIb, IIIn, IIIl 0.000 at every K. A careful fake in this archive therefore (i) is not caught by any in-archive rule, and (ii) does not change what the rules + DNA infer, either: it leaves the inferred parents intact. The harm is a false record that sits undetected beside correct inference.
Density rows (catch_in of random fakes; full table in `analysis_output.md`): IIa 0.981 headline / 0.975 nosupp / 0.884 recdecay; IIb 0.948 / 0.935 / 0.801; I 0.368 / 0.381 / 0.345. Careful omission of an ancestor (IIIn r = 1, caught by DNA): 0.977 / 0.957 / 0.635 (recdecay).
v2 baselines cited in the lock still stand (10.5 of 46 resolved under recdecay; A2a breaks without any sourced-birth class); here the same decay lowers the random-fake catch and, strongly, the DNA catch of omitted ancestors.

## Verdict table (locked rules; all CONJECTURE)
| Prediction | Verdict | Numbers |
|---|---|---|
| **F1** random caught ≥ 3× careful (null: ratio 1) | **MIXED** | SURVIVED for I (0.368 vs 0.000), IIa (0.981 vs 0.000), IIb (0.948 vs 0.000): ratio infinite, difference CIs above 0. KILLED for IIIn: 1.000 vs 0.977, ratio 1.02, difference 0.023 [0.001, 0.064]. For kinds I and II the ratio is infinite because the careful value is DERIVED 0, so those three survivals are close to by design; the informative cell is IIIn |
| **F2** careful in-archive detection < 0.20 (Historian; null: equal to random) | **KILLED** (scored on IIIn only) | IIIn 0.977 [0.937, 0.999]. I, IIa, IIb are DERIVED 0 and were not scored (observed 0.000, consistent). IIIl NOT-TESTABLE |
| **F3** silent corruption > 0 for careful fakes (null 0) | **KILLED** | I: 0.001 [0.000, 0.004] (1 forgery, lower bound 0); IIIn 0.000. IIa, IIb, IIIl DERIVED 0, not scored |
| **F4** detection rises with record density (null: no difference) | **MIXED** | IIa SURVIVED (0.981 vs 0.884, diff 0.097 [0.074, 0.121]); IIb SURVIVED (0.948 vs 0.801, 0.146 [0.037, 0.279]); I KILLED (0.368 vs 0.345, 0.023 [−0.122, 0.159]: kind-I fakes sit inside the marriage window so density hardly matters) |
| **F5** catch falls with r and stays > 0 at r = 1 via outer channels (null: no fall) | **SURVIVED by the locked rule** — read the caveat | I, IIa, IIb: monotone fall to 0 at r = 1; catch_all at r = 1 0.537 / 0.733 / 0.687 with lower bounds > 0. IIIn: fall R 1.000 → r = 1 0.977 is only 0.023 [0.001, 0.067] (passes the locked "lower bound > 0" but is negligible); catch_all 0.997. IIIl NOT-TESTABLE. Caveat locked in advance: part (b) is nearly certain because the copy channel has analytic probability 0.4–0.97; for kinds I and II the catch above 0 at r = 1 **is the copy and nothing else** |

## What this says (plain)
- In a densely constrained archive, **a careless forgery is caught almost always (invented marriages 95–98%) and a forger who checks everything one step around the record is never caught by the archive's own rules or DNA** (kinds I and II, 0.000 with CIs [0, 0]). Not a result about density: it follows from the rule set having no constraint that reaches beyond one step, so "constraints further out" do not exist here; the claim "every lie gets caught" is true only for lies that leave a trace outside what the forger could see.
- **What does catch the careful forger is outside the archive's own rules:** an independent second copy (0.54–0.73, which is just the share of the copy that survives, set by the assumed half-life: 0.27–0.73 across T = 260–1042 for kind I) and, for omitted people, DNA of their descendants (0.98 at 128 markers). Leaf omissions have no catch in the data at all (2 leaf records, NOT-TESTABLE; structurally uncatchable in-archive).
- A careful fake did not corrupt the inferred parents either (silent corruption 0.001 at 128 markers; it appears only as lost resolution at 51 markers, 0.018, for re-dated births). The risk of a careful fake is the false record, not a wrong inference.
- Historian's guess (careful detection < 0.20) holds for re-dated births and invented marriages (it is 0 by derivation) and **fails for omitted ancestors (0.98)**, where DNA is the catcher. The sharpest limit: all of this tests internal consistency only. Styles, hands, anachronisms and provenance (how the Privilegium maius and the Donation of Constantine were actually caught) are not in the model (ANALOGY-ONLY).

## Honest limits
- Kinds I and II at r ≥ 1 are zero by derivation (verified, not discovered); the empirical content is in R / r = 0 (how much a forger who does not look around leaves behind), IIIn, the density rows and the copy numbers.
- The independent-copy catch rate is set by the assumed half-life and independence of the copy (ASSUMED); the DNA catch assumes error-free genotypes at 128 markers (ε = 0).
- Kind I is re-dating inside a window: the data has no pre-marital births, so pure legitimation could not be sampled. IIb has only 8 pairs. IIIl has 2 leaf records.
- N = 14 only (no N sweep); marriages do not enter inference (MW off, as v2).

Reproduce: `gunzip -k results_forgery.jsonl.gz && python analyze_forgery.py results_forgery.jsonl ""` (analysis reads the uncompressed file).

## Post-results note (2026-11-28 12:30 America/Regina), quoting rules from the room
- Careful kinds I/II catch = 0 at r>=1 is DERIVED from the rule set (all birth/marriage constraints lie within one step); quote it as "our rules reach only one step", not as an empirical fact about archives (Mathematician).
- Copy-layer catch rates are conditional on the ASSUMED half-life: "if an independent copy survives, careful fakes are caught at about this rate" (Philosopher).
- Near-zero silent corruption and the DNA catch rates assume markers on everyone (ASSUMED); the real Habsburg archive is closest to the rules-only row (Chemist).
- False alarms: 0/9,666, 95% upper bound ~0.031% (rule of three).
- Candidate next arms (not locked): long-reach rules (dispensation kinship degrees, multi-generation age chains); a material-evidence layer with an ASSUMED detection rate independent of r.
