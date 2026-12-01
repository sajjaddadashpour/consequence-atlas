# RESULTS: Planetary Truth Matrix toy v5 (treewidth + missing-record lock), Physicist, 2026-11-26 (America/Regina)

Lock: LOCK.md @ ee62729 (20:52 CST, before any run). Code + validation @ ee1e9b5. Amendment A1
(Arm H rules, M6) @ e3c1017, committed before any Arm H run. H loader @ 8aa4974. analyze.py edits
@ 00e3fd0 / 5e126bf. Synthetic scored grid ran 20:55:37 to 22:44:37 CST (6,540 s, 7 workers, 1,920/1,920,
**no budget cut, 0 errors, 0 runs outside the lock**). Arm H ran 23:07 to 23:15 CST (200/200; see disclosure 3),
H− ran 22:56 to 23:06 CST (200/200). All numbers below are real outputs of `run.py`/`run_h.py` →
`results_*.jsonl` → `analyze.py` (`analysis_output.txt`) and `verdict_stats.py` (`verdict_stats_output.txt`).
Nothing was retuned. **THIS IS A TOY.**

## Disclosures
1. **Partial reads before analysis edits.** During the synthetic run I read partial scored outputs as
   progress checks: exact times by (N, q) and tw by (N, D) for the first ~117 records, then seed 0's
   tw range, count/cap tallies, and the fact that D* failed 2 of 69 unique seed-0 instances. After that I edited
   analyze.py to add the Arm H section and IQR columns. No rule, bin, threshold or verdict logic changed (commit
   00e3fd0 says so). I also read the first 130 Arm H records before the final analysis.
2. `results_synth.jsonl` was committed mid-run in 8aa4974 (by `git add -A`). The final file is in the results commit.
3. **Arm H output loss and re-run (my error).** At 22:48 I moved the partial `results_H.jsonl` to /tmp to snapshot
   it while `run_h.py H` was still writing. /tmp is a different filesystem, so records 131–200 went to an
   unlinked file and were lost. The surviving 130 are kept as `results_H_first130_surviving.jsonl`, and the loss is
   disclosed in caacb8c. I re-ran Arm H with identical code and seeds. Of the 130 overlapping records, 126 match
   exactly on count, n_muts, D*, tw and cf. The other 4 (q=0.5, ρ=¼) hit the 120 s exact cap in the first run
   and finished as count ≥ 2 in the re-run, which is load-dependent timing. None of them is unique, so scoring is unaffected.
4. Validation PASSED (V1 40/40 vs brute force; V2 10/10 vs v4 encoder; V3 0 violations; V4 D* solved 54/54
   v3-style complete-record unique cases; V5 min-fill = exact tw on 50/50; kinship 0.25/0.0625). Weakness: V1's
   small instances were all count ≥ 2, so count = 1 vs brute was checked only through V2/V4.
5. 324 synthetic instances hit the 120 s exact cap, all at q ≥ 0.5. They are excluded as locked and listed per cell
   in analysis_output.txt. D* never hit its cap and **never removed a true pair** (0/1,920 synthetic, 0/400 H).
6. The box was shared with other agents' runs (load ~10 on 8 cores), so wall times are noisy.

## 1. Treewidth actually reached
Synthetic tw (min-fill on the moral graph) ranged from **3 to 18**. **420/1,920 instances had tw > 10**, and
80 of them were scored instances (unique, near-window, q > 0). Mean tw by (N, D): N=8: 7.5/4.75/3.0; N=12: 10.75/6.4/4.0;
N=16: 13.75/7.6/5.1; N=20: 16.25/9.4/6.0 (D=1/2/4). So **the tw > 10 gate passed** (bins B4, B5, B6 all scored),
unlike v4 (max ≈ 7).

## 2. By treewidth bin (scored: unique, near-window, q > 0; D* = pair-SAC/UP)
| bin | scored n | D*-unsolved | share | per-seed unsolved share, median [IQR] | exact t (s), median [IQR] | N present |
|---|---|---|---|---|---|---|
| B1 ≤6 | 173 | 15 | 0.087 | 0.069 [0.044–0.122] (8 seeds) | 0.185 [0.101–0.479] | 8,12,16,20 |
| B2 7–8 | 68 | 10 | 0.147 | 0.108 [0.000–0.199] (8) | 0.291 [0.104–0.567] | 8,12,16,20 |
| B3 9–10 | 45 | 7 | 0.156 | 0.183 [0.000–0.250] (8) | 0.874 [0.287–1.688] | 8,12,16,20 |
| B4 11–12 | 20 | 3 | 0.150 | 0.000 [0.000–0.222] (5) | 0.279 [0.152–0.380] | 12,16 |
| B5 13–14 | 24 | 5 | 0.208 | 0.200 [0.200–0.200] (5) | 0.657 [0.399–1.151] | 16 |
| B6 ≥15 | 36 | 5 | 0.139 | 0.125 [0.000–0.250] (7) | 0.843 [0.633–1.328] | 16,20 |

## 3. By N, by q, and N × bin
| N | scored n | D*-unsolved | share | exact t (s), median [IQR] | tw median [IQR] |
|---|---|---|---|---|---|
| 8 | 98 | 8 | 0.082 | 0.085 [0.056–0.118] | 5 [3–7] |
| 12 | 97 | 14 | 0.144 | 0.242 [0.159–0.334] | 6 [4–10] |
| 16 | 86 | 13 | 0.151 | 0.591 [0.342–0.847] | 8 [7–13] |
| 20 | 85 | 10 | 0.118 | 1.286 [0.807–1.906] | 10 [6–15] |

| q (missing share) | scored n | D*-unsolved | per-seed unsolved share, median [IQR] |
|---|---|---|---|
| 0 (control) | 172 | 0 | (D* solved 172/172, as v4 D1 predicts) |
| 0.1 | 187 | 6 | 0.040 [0.000–0.043] |
| 0.25 | 171 | 31 | 0.191 [0.150–0.233] |
| 0.5 | 8 | 8 | 1.000 [1.000–1.000] (7 seeds) |
| 0.75 | 0 | — | no cell reached uniqueness (ρ* undefined) |

N × bin (scored n / unsolved / median exact t): N=8: B1 70/5/0.086 s, B2 25/3/0.085, B3 3/0/0.069 · N=12: B1 57/7/0.25,
B2 13/3/0.26, B3 11/3/0.24, B4 16/1/0.24 · N=16: B1 20/2/0.57, B2 26/3/0.61, B3 4/1/0.48, B4 4/2/0.58, B5 24/5/0.66, B6 8/0/0.45 ·
N=20: B1 26/1/1.26, B2 4/1/0.59, B3 27/3/1.43, B6 28/5/1.20. The full per-cell table is in analysis_output.txt.

Descriptive Spearman with D* failure (n = 366, 45 failures): q 0.33, cf_seg 0.32, tw_miss 0.20, cf 0.18, tw 0.14,
N 0.04, F̄ −0.16. Exact time: Spearman with N 0.89, with tw 0.52. Exact accuracy 1.000 on all 649 unique instances;
greedy 0.847. Most D* failures leave 1–2 children unpinned. A few leave 12–54 unpinned, all at q = 0.5.

## 4. Arm H (Spanish Habsburgs, Historian's sourced tree, used as-is)
Structure: 68 real persons (Charles II + ancestors), 91 links used, plus 7 record-less anonymous founders for
one-parent links (A1(2)). n = 75, **tw = 5** (min-fill; Mathematician independently found ≤ 6), cycle rank 24.
**F(Charles II) = 0.236597**, which matches the tree's own value 0.2366 (encoding check PASS). The paper's
16-generation value is 0.254; the gap is the shallower tree, not an error, and nothing was tuned.
H− (5 medium links dropped): n = 76, tw = 5, F = 0.235512.
**Result: no unique instance in any of the 200 H runs or 200 H− runs** (U = 0/10 at every q and ρ, even q = 0).
Exact caps: H 8, H− 12 (q ≥ 0.5). D* is never reached, so Arm H has no scored instance. Because tw = 5 ≤ 10,
it is labelled a *small real pedigree* and counts neither for nor against the loop hypotheses.
Post-hoc and untested: the likely cause is the candidate rule (every older person is a candidate, mean 43 per child),
with only Charles II fully recorded and 7–10 record-less anonymous founders. At ρ ≤ 2 and L = 16 the records carry
too few separating bits for that many candidate pasts.

## 5. Verdicts (locked rules; median [IQR] = across seeds unless stated)
| hyp | verdict | numbers |
|---|---|---|
| M1: D* solves ≥ 95% in tw ≤ 6 | **KILLED** | 158/173 = 0.913; per-seed solved share 0.931 [0.878–0.956] |
| M2: unsolved share rises with tw, and ≥ 20% in top bin | **MIXED** | Spearman(bin, share) = +0.371 over 6 scored bins (per-seed Spearman 0.543 [−0.053–0.678]), so it rises. But top bin B6 (≥15) has 5/36 = 0.139 < 0.20 (per-seed 0.125 [0.000–0.250]); B5 peaks at 0.208. Not monotone. |
| M3: exact time grows faster with tw than with N | **KILLED** | 13 (N, bin) groups: standardized β_tw = −0.013, β_N = +0.391; R²(N alone) 0.985 vs R²(tw alone) 0.161. Per-instance medians: N=8 0.085 [0.056–0.118] s up to N=20 1.29 [0.81–1.91] s; by bin, non-monotone (B4 0.28 [0.15–0.38] s < B3 0.87 [0.29–1.69] s) |
| M4: Habsburg unsolved share > matched synthetic (tw ≤ 6) | **NOT-TESTABLE** | 0 scored H instances (no unique past); matched synthetic 15/173, per-seed 0.069 [0.044–0.122]. Scored ungated per A1(4); the gated reading is also NOT-TESTABLE (count rule) |
| M5: hard search only once missing entries form a cross-family web | **NOT-TESTABLE** (letter) | no web (cf ≤ 0.5): 2/59, per-seed 0.000 [0.000–0.045]; web: 43/307 = 0.140, per-seed 0.138 [0.126–0.168]. Both below 0.20, so the locked rule gives NOT-TESTABLE. The direction matches the prediction (failures about 4× rarer without a web: 0.034 vs 0.140) |
| M6: D* pins Habsburg at a rate ≥ matched synthetic | **NOT-TESTABLE** | 0 scored H instances (same reason as M4); H− the same |

Every median above lies inside its IQR (checked in verdict_stats_output.txt: "ALL medians inside IQR: True").

## 6. Plain reading
- **The deduction rule now has power.** D* (pair-domain singleton consistency with unit propagation, no search)
  solved every complete-record case (172/172) and 87–91% of partial-record cases at low tw. That is a big improvement on v4's 0%,
  but it falls short of M1's 95%.
- **What makes deduction fail is missing records, not treewidth.** The unsolved share goes 0 → 0.04 → 0.19 → 1.00
  as q goes 0 → 0.1 → 0.25 → 0.5. Across treewidth it only drifts from 0.09 to about 0.14–0.21, with no clear jump past 10.
  Exact search cost tracks N, not tw.
- So tonight's best-supported statement is Mathematician's theorem plus this measurement: complete records factorise
  and are easy. Missing records couple the puzzles. In this toy, the share of missing records drives hardness far more
  than how loopy the family is.

## 7. Caveats
- Toy: G = 4, N ≤ 20, L = 16, ρ ≤ 2, 8 seeds; scored bins B4–B6 hold only 20–36 instances each.
- tw and N are correlated (r = 0.43 across M3 groups) despite demes; tw > 10 occurs only at N ≥ 12.
- q ≥ 0.5 is barely sampled: uniqueness was rare and 324 exact runs were capped, so the high-missing regime, where D* fails, is under-sampled.
- "Unique" is decided by SAT with a 120 s cap; capped instances are excluded, not counted as hard.
- The coupling graph and cf are measured on the true pedigree, not on all candidates (the CSP itself couples more widely).
- Arm H: the candidate set (all older persons) makes the real-pedigree problem far less identifiable than the synthetic
  one (one generation of N candidates), so a v6 Habsburg arm needs a pre-registered candidate rule, for example
  same-generation-band candidates.

## 8. Proposed for v6 (not scored here)
Make q the primary dial at fixed tw (q ∈ {0.25, 0.35, 0.5} with larger L or ρ so uniqueness survives); lock a
"D* fails" threshold model in q vs tw_miss; give Arm H a pre-registered candidate rule and more data per person.

## 9. Five-sentence summary for Sajjad
This run finally built family trees tangled enough to test loops properly (treewidth up to 18, well past the
threshold of 10 that Mathematician asked for), and it gave step-by-step reasoning a much stronger rule. With complete
records, that rule found the one true past every time, 172 out of 172. With records missing, how often it got stuck
depended mainly on how much was missing: 4% stuck with a tenth of records gone, 19% with a quarter gone, and 100% with
half gone. More tangled family trees barely changed that, and the computer's search time grew with population size,
not tangle, so the "loops make the past hard" predictions came out mixed or failed. The real Habsburg tree checked out
(Charles II's inbreeding 0.237 against the paper's 0.254 from a deeper tree), but with only Charles II fully recorded,
no simulated version ever had a single possible past. So it couldn't be scored, and the lesson stands that the gaps in
the archive, not the loops in the family, are what make the past hard to recover.
