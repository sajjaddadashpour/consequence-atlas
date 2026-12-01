# archive-depth v2 — RESULTS (2026-11-28, America/Regina CST)

LOCK 8807f88 (code committed with it); amendment A1 c4249d3 (before any scored run: a validation-crash fix in `armk2.py`,
no rule changed). No locked file was changed after the scored runs (`git diff` of every `.py` and LOCK.md vs HEAD is empty).
`analyze2.py` was run unchanged on the outputs. Every median [IQR] comes from per-seed values (or per-link / per-child
where the lock says so); **IQR check: ALL medians inside IQR** (`analysis_output.md`). Not pushed.

## Run log
| Arm | seeds | start → end (CST) | caps / stops |
|---|---|---|---|
| K-open (closed m=0, open m=0.2, m=0.05) | 20–39 (20) | 08:27:13 → 08:27:32 | none (600 s cap) |
| HB v2 (26 configs) | 20–39 (20) | 08:27:32 → 08:27:37 | none (300 s cap) |
| D2 | 10–19 planned; **8 scored (10–17)** | 08:27:11 → 11:34:12 (11,221 s) | **BUDGET STOP at the 3 h wall cap**; 161 exact-solver 120 s caps in the scored seeds (168 in all rows), 1 D* cap |

## BUDGET-STOP DISCLOSURE (Arm D2)
The 3 h wall cap was hit at 3960 of 4440 tasks. LOCK §9: "If a wall cap is hit only fully completed seeds are scored and the
cut is disclosed." Followed exactly (the locked analysis does this itself): **scored seeds 10–17 (8 of 10, 3552 records)**.
**Missing:** seed 19 entirely (444 tasks) and seed 18 partly (408 of 444 done; 36 tasks missing, 7 exact caps among those
done are not scored). Nothing was rerun or changed. With 8 seeds, "n=8" medians and IQRs are thin. Per-cell instance
counts are 48 (24 or 0 at high q: C1 g=25 24; C1n g=12 24; C1n g=15–25 **0, NOT-TESTABLE** — no near window).

## Verdict table (headline N = 14, MW off, s = 1, ν = ε = 0; HB and K seeds 20–39)
| Prediction | Label | Verdict | Numbers |
|---|---|---|---|
| A2a (per-parent k_tree ≤ 200) | CONJECTURE | **SURVIVED** (also at N = 12, 13, 16) | k_tree 100 [80, 128] vs bar 200. Fragile to the record gaps: `unc_blank`, `ranges_blank`, `nosupp`, `recdecay` rows are KILLED (k_tree 401), because one child with a blank birth (Elisabeth / Katharina / …) can never be pinned by the age rule alone |
| A2b (relatives cost markers beyond size) | CONJECTURE | **SURVIVED** (all N) | median over 89 scored links of k95 − k0 = 6.4 [−3.0, 18.0] > 0 (k0 38.0 [35, 39]; k95 44.0 [33.5, 53.5]). The IQR crosses 0, so the margin is small. 3 links pinned by dates alone; 0 true parents cut |
| B1 (ratio ≥ 1.2 and tracks kinship) | CONJECTURE | **KILLED** (all N) — by a razor-thin margin | ratio k95/k0 median 1.191 [0.900, 1.469] < 1.2 (N = 12/13/16: 1.19/1.19/1.18). The kinship part passes: per-seed Spearman 0.205 [0.158, 0.291] > 0. Kill is on the locked 1.2 threshold alone |
| B1′ (trio pairs; excess over k0 tracks kinship) | CONJECTURE | **SURVIVED** (all N) | k0 28 [27, 28]; k95 29.0 [24.5, 32.4]; excess 1.7 [−2.6, 5.1] > 0 over 46 children; per-seed Spearman 0.145 [−0.009, 0.234] > 0. Per-parent sensitivity: excess 9.1, Spearman 0.208 |
| A1a-open (kinship build-up caused the v1 A1a kill) | CONJECTURE | **SURVIVED** | closed arm replicated v1: Δ(depth 0 − 24) = −0.302 [−0.346, −0.195] (precondition met). Open m = 0.2: Δ = −0.037 [−0.094, 0.006] > −0.05. Mean kinship of true father with false fathers at depth 0: closed 0.128, open 0.009. The v1 strict rule (max deviation ≤ 0.05) is still failed in the open arm (0.127) → not scored. m = 0.05: Δ −0.130 (between) |
| P1-emp (Chemist; D2, headline counting) | CONJECTURE | **SURVIVED by the locked rule — but read the caveat** | unsolved C1 g = 9: 0.333 [0.167, 0.375] (48 inst.) ≥ 0.10; g = 21: 1.000. Scored-only sensitivity: g = 9 0.000 → KILLED; excess-over-control: −0.167 → KILLED |
| P1n (D2, headline) | CONJECTURE | **SURVIVED by the locked rule — same caveat** | C1n g = 5: 0.333 (48), g = 11: 1.000 (48). Scored-only: 0.200 / 1.000 SURVIVED; excess-over-control: −0.167 → KILLED |
| P2-emp (D2, headline) | CONJECTURE | **SURVIVED** (all three readings) | C2 g = 21: 0.417 [0.333, 0.542] < 0.80; scored-only 0.100; excess 0.000 |
| Chemist selection conjecture (excluding capped/non-unique pulled v1's P1-emp share down) | CONJECTURE | **SURVIVED** | C1 g = 9 headline 0.333 [0.167, 0.375] > scored-only 0.000 [0.000, 0.213] |
| Full siblings of true parent (descriptive) | DERIVED enumeration + tree-read diagnostic | not a verdict | per-marker exclusion 0.0600 [0.0569, 0.0624] vs unrelated 0.1218; outbred exact value 0.0625 (V4 PASS). 10 of 92 links keep a sib candidate after S1; k to exclude every sib 11.8 [8.4, 16.5]; the hardest candidate is a sib in 4 [3, 5] links per seed |

### D2 headline counting is confounded (read before citing P1/P2)
The locked headline counts non-unique instances as unsolved, and the ρ window includes ρ below ρ*, where half the instances
are non-unique even at q = 0. So the **q = 0 control is 0.500 [0.500, 0.500]** (48 instances; scored-only control 0.000). The
headline floor of 0.5 is not a sign of loss, and it makes the P1 thresholds (0.10, 0.50) nearly impossible to fail.
The lock anticipated a control > 0 and ordered it printed. Read against it, the "excess over control" is ≤ 0 for C1 at g ≤ 11 and
C1n at g = 5, and positive only at deep g (C1 g ≥ 15: +0.33 to +0.50; C1n g ≥ 9: +0.33 to +0.50). That secondary reading is
consistent with v1's P1-emp KILL at g = 9, not with the headline SURVIVED. I report the locked verdicts as locked and do not
promote the secondary reading. The honest summary: **P1-emp / P1n are not discriminated by the headline count (design weakness
of my lock, not evidence for the predictions)**. P2-emp survives under every reading.

## Other rows (HB v2)
- **Cost of record gaps (N = 14):** 0 children with a blank birth; 46 links have ≥ 1 blank-birth false candidate (46 candidate slots,
  all Afonso); gap-limited links (hardest candidate has a blank birth) 3.5 [2.8, 5.5] per seed. Median candidate pairs per child
  54 (N = 14) vs 275 (v1 rule on the new seeds) and 120 (`nosupp`, no supplement or ranges); 0 true pairs cut at any N.
- **Compared with v1 (same code family, new seeds):** v1 per-parent k_tree > 400 and trio 72 [64, 85]; v2 per-parent 100 [80, 128], trio
  51 [40, 51]. At N = 14, UT at k = 51: 42 [41, 43] of 46 (unsolved share 0.087 [0.065, 0.109]); at k = 400 all 46 (unsolved 0.000).
  Trio unsolved 0.000 at k = 51. UBW and EMPTY are 0 everywhere. Pure time order (N = 0): k_tree 128; the N sweep changes no verdict.
- **Sensitivity (not scored):** `alt_contested`: same verdicts as headline. `unc_widen`: same. `unc_blank`: A2a KILLED (k_tree 401: Katharina
  loses her birth, so her father link is unconstrained). `ranges_blank`: A2a KILLED (Elisabeth), B1 SURVIVED (ratio crosses 1.2). `nosupp`:
  A2a KILLED (9 children unresolved at k = 400), B1 SURVIVED. `recdecay` (521 y written half-life): 39 [36, 40] births lost per seed;
  k_tree 401, 50 links with a blank child birth; UT@400 10.5 [8, 13] of 46 (**the age rule collapses when ~half the birth records vanish**).
  Marker decay rows: UT@400 12.0 (decay) and 2.0 (decay + record decay).
- **A1a-open** per-depth medians are in `analysis_output.md`; the open-arm UT51 is flat at about 0.87–0.90 for depths 0–22 and rises to 0.93 at depth 24.
- Time order replaced the v1 artifact: every unexcluded false candidate at v1 k = 400 was the child's own child (diag in v1). In v2, 0 links are
  unresolved at k = 400 at N = 14.

## Caveats
1. **B1 KILL margin is 0.009 on a threshold (1.2) I chose in v1.** Treat as "about 1.2×", not a refutation of kinship; the kinship correlation passes.
2. A2a SURVIVED depends on every child having a sourced birth (incl. the two hard-coded ranges). Dropping any one record class flips it.
3. D2: 8 seeds only; P1/P1n headline verdicts are weak evidence for the reason above. The Chemist's selection conjecture is SURVIVED at one cell with wide IQR.
4. Arm HB is near-best-case. Birth dates are IMPORTED from Historian's sourced files; N, the 521 y record half-life, m = 0.2 and the 1.2 factor are ASSUMED.
5. A1a-open: immigrants share the pedigree shape with the closed arm and add unrelated genomes; this tests kinship build-up, not other differences between open and closed real populations (CONJECTURE about real archives; ANALOGY-ONLY for any link to real genealogy).

## Disclosures
- Budget stop (above). D2 ran for 11,221 s with other jobs sharing the box; per-instance caps as v1.
- **Peeks:** (i) the validation V3c line (mean kinship 0.0090 vs 0.1311) was seen before the scored runs (A1). (ii) After the HB and K scored outputs
  existed I ran one post-hoc, unscored diagnostic on seed 20 listing which children were unresolved at k > 400 in `ranges_blank`, `unc_blank` and `nosupp`
  (Elisabeth; Katharina; and 9 children). It changed no rule or verdict. (iii) HB and K were analysed while D2 was still running; D2 was analysed only after it stopped.
- Smoke runs on validation seeds 100–102 were disclosed in A1 and not scored.
- Historian's notes hash abfca742…1433 and both hard-coded ranges (Elisabeth 1436–1437, PSB 1948; Cymburgis 1394–1397, PSB 1938) are asserted at every load.
- Seven (not three) dated rows are flagged uncertain in `births_supplement.csv`; the `unc_*` rows act on all seven.
- Credits: time-order headline, 521 y record decay, selection caution, timeouts counted as unsolved (Chemist); intervals, supplement and ranges (Historian);
  full-sibling row and sourced age bounds (Biologist); code-with-lock (Philosopher); B1′ rates (Biologist, Mathematician).
