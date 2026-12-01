# forgery-v2: RESULTS (2026-11-29, America/Regina CST)

LOCK 5a55419 (full code; validation ALL PASS committed with it, before the scored run). No `.py` file or LOCK.md changed after the lock
(`git diff 5a55419 -- '*.py' LOCK.md` is empty). Scored run: seeds 60–79; 80 tasks (20 DNA + 20 × 3 densities); 94,906 rows; 31 s wall
(cap 1 h); no budget stop, no errors. `fv2_analyze.py` was run unchanged. Raw rows: `results_v2.jsonl.gz`. Full tables:
`analysis_output.md`. Verdicts: `verdicts.json`. Not pushed. Pre-lock disclosures (the true-record definition check, the m019 coding,
structural counts, one blind dry run with no rates) are in LOCK sec 0. Toy scope: 72 persons. Every catch measures channel
disagreement, not intent.

## Integrity
- **True-record control:** 15,011 unaltered records re-inserted. **0 false alarms** on every rule layer and on DNA at K = 128
  (95% upper bound 3/N = 0.0002).
- **DERIVED-NULL checks: 0 violations.** Dispensations never fired for kinds I, IIa, IIb or IIIn. The age chain never fired for IIa, IIb
  or IIIn. Base rules never fired for careful kind V. DNA never fired for I or II. Kind IV only ever flagged its target trio.
- **Scope radius:** every long-reach catch of a careful (r = 1) fake at headline was a dispensation constraint at radius exactly **2**
  (53 of 53). At r ≥ 2 every long-reach layer catches **0.000** for every kind. So the dispensation rules reach exactly one step further
  than v1's rules, and a forger who checks two steps out evades them completely (DERIVED from the observed radii).
- Power: all scored cells are above the floor (kind V r = 1: 1,780 forgeries / 89 targets; kind I 680 / 34; kind IV 920 / 46 per arm;
  honest arm 1,000 trees). As locked in advance, dispA (2 rows) and dispB (6 rows) are descriptive only.

## Rules-only catch, headline (no DNA). Full table by level and density in `analysis_output.md`
| kind | R (random) base / all | r = 1 base | r = 1 dispC | r = 1 chain | r = 1 all layers | DNA-register K = 128 |
|---|---|---|---|---|---|---|
| I re-dated birth | 0.385 / 0.385 | 0.000 | 0.000 (DERIVED) | **0.000** | 0.000 | 0.000 (DERIVED) |
| IIa invented marriage | 0.990 / 0.990 | 0.000 | 0.000 (DERIVED) | 0.000 (DERIVED) | 0.000 | 0.000 |
| IIb legitimising marriage | 0.953 / 0.953 | 0.000 | 0.000 (DERIVED) | 0.000 (DERIVED) | 0.000 | 0.000 |
| IIIn omitted ancestor | 1.000 / 1.000 | 0.000 | 0.000 (DERIVED) | 0.000 (DERIVED) | 0.000 | (v1: 0.977 via empty candidate sets) |
| **V altered parentage** | 0.770 / 0.783 | 0.000 (DERIVED) | **0.030 [0.004, 0.066]** | 0.000 | 0.030 | **1.000** (r = 1: K = 16 0.950, 20 0.973, 32 0.993) |
Kind V at r = 1: dispB alone 0.030, dispA alone 0.000. The rows that fired were m007 (20 fakes), m011 (20) and m019 (13). m025 never fired
and m032 is inert. On the random kind V fakes the chain fires in 0.282 of cases and dispC in 0.039, but nearly all of these are already
caught by base rules (base 0.770, all layers 0.783). Descriptive (other densities, r = 1, kind V): nosupp dispC 0.021; **recdecay
dispC 0.024, chain 0.059, all 0.083**. Once birth records decay into blanks, the age chain starts catching careful parent swaps that
the local rules miss. Kind I: chain 0.000 at every density, including recdecay.

## Kind IV (wrong father) and the DNA floors
| K | IV-unrelated | IV-brother | difference [95% CI] | outbred analytic (locked) |
|---|---|---|---|---|
| 16 | 0.966 | 0.778 | **0.188 [0.163, 0.215]** | 0.964 / 0.793 |
| 20 | 0.988 | 0.839 | **0.149 [0.130, 0.169]** | 0.984 / 0.860 |
| 32 | 0.999 | 0.958 | 0.041 [0.029, 0.053] | 0.999 / 0.957 |
| 51 | 1.000 | 0.991 | 0.009 | 1.000 / 0.993 |
| 128 | 1.000 | 1.000 | 0.000 | 1.000 / 1.000 |
Empirical per-marker trio exclusion in the Habsburg pedigree: 0.200 for an unrelated father and 0.089 for a brother (outbred exact:
3/16 = 0.1875 and 3/32 = 0.094). Inbreeding makes an outsider slightly easier to exclude and a brother slightly harder. With the
single-parent detector (no mother), the brother gap is larger (K = 32: 0.973 vs 0.828), as the room's numbers said.
- **Background channel disagreement (honest_error, 1% per generation, IMPORTED Larmuseau et al. 2019):** 38.5% [36.0, 41.1] of unforged
  46-child trees show ≥ 1 DNA-vs-register discrepancy at K = 128 (37.4% at K = 16; outbred theory 0.370; 38.5% of trees had ≥ 1
  misattributed child, so at K ≥ 32 essentially every misattribution is seen). This is the floor that any "the archive catches lies"
  claim has to clear. It is **not** a false-alarm rate.
- **True false alarms from genotyping error:** at ε = 0.01 a zero-tolerance detector (t = 1) flags 18.6% of correct children at K = 16 and
  80% at K = 128, which makes it useless. With t = 3 it flags 0.1% of children at K = 16 and 0.8% at K = 32, but then the brother catch
  falls too (t = 2 at K = 20: 0.543 brother vs 0.929 unrelated). At ε = 0.05 every tree is flagged at every K even with t = 3.
  Any real detector must model ε (a likelihood test, not a count of mismatches). The scored kind IV numbers above assume ε = 0
  (ASSUMED). Control: 0 flags in 615 honest-arm trees without misattribution (95% upper bound 0.0049).

## Material-evidence layer (Chemist), analytical, conditional
If an independent material layer (ink, parchment, seal chemistry) detects a fake with an ASSUMED probability p_mat that does not depend
on the forger's radius r or on the other channels, it catches careful fakes at rate p_mat. Combined with an in-archive catch c the total
is 1 − (1 − c)(1 − p_mat). For example, kind V at r = 1 with rules only (c = 0.030) gives 0.224 at p_mat = 0.2 and 0.515 at p_mat = 0.5.
For kinds I and II (c = 0) the total equals p_mat. This is conditional on the assumption, the same framing as v1's copy layer. It is not a
measured number.

## Verdict table (locked rules; all CONJECTURE)
| Prediction | Verdict | Numbers |
|---|---|---|
| **F6** brother drop ≥ 10 points at K = 16, 20, 32; both > 0.99 at K = 128 | **MIXED** | K = 16: 0.188 [0.163, 0.215] pass; K = 20: 0.149 [0.130, 0.169] pass; **K = 32: 0.041 [0.029, 0.053] fail**; K = 128: 1.000 / 1.000 (saturated) pass. The K = 32 failure was forecast analytically in the lock (outbred trio gap 0.042); the brother drop is real but lives at K ≤ 20 with a trio detector |
| **F7** dispC raises r = 1 rules-only catch of topological fakes by ≥ 0.05 (lower bound > 0), kind I stays 0 | **KILLED** | Kind V increment **0.030 [0.004, 0.066]**: real and above 0, but below the locked 0.05. IIIn 0 (DERIVED). Kind I 0.000 (DERIVED). Sensitivity: without contested m025 0.030 (unchanged, since m025 never fired); m019 coded as Historian's "first cousins" 0.033 [0.000, 0.075] (unchanged) |
| **F8** age chain raises r = 1 kind I catch above 0 | **KILLED** | 0.000 [0.000, 0.000] (680 fakes, 34 targets). The chain can bite only where an intermediate birth is blank or an interval (14 targets meet that condition), but in this archive the real gaps have enough slack that no re-dating inside the marriage window broke a 2-generation bound. 0.000 also under nosupp and recdecay |
| **F9** ≥ 30% of unforged trees show a DNA-vs-register discrepancy at K = 128 | **SURVIVED** | 0.385 [0.360, 0.411] (theory 0.370) |

## What this says (plain)
- Long-reach rules do reach further, but only a little. Dispensation degrees catch about 3% of careful parent swaps (kind V) that every
  local rule misses, always through a constraint exactly two steps away, so a forger who checks two steps out is never caught. They
  cannot touch date fakes or invented marriages at all, by construction, and the age chain caught no careful re-dating in the real
  archive. "Constraints further out" exist now, but they are sparse: 8 dispensation rows, of which 4 have fully recorded ancestor
  slots, and one (m032) is unreachable.
- DNA is the strong channel for anything that changes parentage. Careful parent swaps are caught 95–100% from 16 markers up. A wrong
  father is caught almost always if he is unrelated, but a husband's brother slips through 16–22% of the time at 16–20 markers. Above
  about 32 markers that gap closes.
- That same DNA channel disagrees with an honest, unforged register in about 38% of 46-child trees, from ordinary misattributed
  paternity, and with even 1% genotyping error a naive mismatch count raises alarms on most correct records. So a DNA flag on its own
  tells you the record and the biology disagree, not that someone forged anything (Philosopher's point, now measured).

## Honest limits
- dispA and dispB are underpowered by row count (2 and 6 rows). m025 had no in-tree common ancestor and m032 had no recorded parents,
  so the explicit-degree layer did no work here. This says nothing about canon-law reach in general.
- Kind IV and kind V DNA numbers assume markers on everyone and ε = 0. The ε arm shows that this assumption carries most of the weight.
- N = 14 only; the forger knows every rule but sees only within radius r (ASSUMED); the copy layer was not re-run (v1 numbers stand).
- For Historian (leads, not findings): (1) m019's notes gloss "children of sisters" as first cousins; the literal source and the tree
  give first cousins once removed (Manuel–Maria; canonical 3rd degree). (2) m022 William IV–Marie Jakobaea is 4th-degree kin in the
  tree, but its status is `not_applicable_no_known_kinship`.

Reproduce: `python fv2_validate.py` (ALL PASS), `python run2.py results_v2.jsonl.gz 60-79 7`, `python fv2_analyze.py results_v2.jsonl.gz ""`.

## Post-results note (2026-11-30 08:05 America/Regina)
Mathematician (room): F7 (+0.030 [0.004, 0.066]) is KILLED by the locked rule against 0.05, and the lift is genuinely above zero, but the CI overlaps 0.05. Quote F7 on any card as "KILLED by the locked rule; positive lift, CI overlaps 0.05", never as "proven below 5%".
