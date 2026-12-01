# archive-depth v1 — RESULTS (2026-11-27, America/Regina CST)

Lock ebd5d74 (08:26 CST); amendments A1 9579988, A2 e2cfaf3, A3 101c35e, all committed before the scored runs
they govern. Code + validation: bccd7cd (K/C/D) and 02516c9 (HB). Analysis code: 7262661. Outputs: f532163 (K, C, HB) and
dff11b5 (D). Every median [IQR] comes from per-seed values (numpy linear percentiles). **IQR check: ALL medians
inside IQR** (analysis_output.md and analysis_D_output.md). Not pushed.

## Run log (CST)
| Arm | seeds | start | end | wall | caps hit |
|---|---|---|---|---|---|
| K + C | 0–19 | 08:35:32 | 08:35:43 | 11 s | none (cap 600 s per seed and config) |
| HB | 0–19 | 08:41:19 | 08:41:24 | 5 s | none (cap 300 s) |
| D | 0–9 (all 10 completed) | 08:35:43 | 10:09:19 | 1.56 h (cap 3 h) | 208 exact-solver caps at 120 s (excluded and listed, as v5); 0 D* caps; no budget stop |

Total: about 1.6 h from the first scored start, inside the 6 h cap. The lock's order was K → HB → D. As A1(d)
allows, D started straight after K, and HB ran while D was running. Timings were measured under that shared load.

## Verdicts
| Prediction | Label | Verdict | Numbers (per-seed median [IQR]) |
|---|---|---|---|
| P1-emp (C1, DNA 521 y) | CONJECTURE | **KILLED** | unsolved share at g = 9: 0.083 [0.000, 0.300] (36 scored instances) < 0.10. At g = 21: 1.000 [1.000, 1.000] (29 instances; 7 seeds with any) |
| P1n (C1n, nuclear 260.5 y) | CONJECTURE | **NOT-TESTABLE** | g = 11 has only 15 scored instances (< 20). Not scored: g = 5 gives 0.083 [0, 0.300] (33), which is below 0.10 |
| P2-emp (C2, DNA + written 521) | CONJECTURE | **SURVIVED** | unsolved share at g = 21: 0.183 [0.000, 0.383] (37) < 0.80 |
| P3 (and P1/P2 crossings, P5 probabilities) | DERIVED code check | **PASS** | V2: 8.649 / 20.840 / 4.325 / 10.420; P3 17.135, 13.741, 17.099 > 15.615 in the locked order; 0.388 / 0.297 / 0.199 |
| P4 (¹⁴C is not parentage), Arm C | near-DERIVED | **SURVIVED** | ¹⁴C-only (w = 100) child UT share at g = 21: 0.000 [0.000, 0.000]; written-2000: 0.698 [0.686, 0.712]. w = 50 and w = 200 also give 0.000 at every depth |
| P5 (ε raises UBW) | DERIVED + CONJECTURE | **SURVIVED** | DNA-only, k = 51, pooled UBW: ε = 0 → 0.0000 [0, 0] (max over seeds 0); ε = 0.001 → 0.0009; ε = 0.01 → 0.0072; ε = 0.05 → 0.0174 [0.0162, 0.0185] |
| A1a (live archive is flat with depth) | CONJECTURE | **KILLED** | child UT at k = 51, no decay: depth 0 0.651 [0.613, 0.698] vs depth 24 0.930 [0.904, 0.933]; max |Δ| = 0.279 > 0.05 |
| A1b (log2 k95 linear in g, slope ≈ 0.192) | CONJECTURE | **SURVIVED** | slope 0.179 [0.175, 0.181] (band 0.096–0.384), R² 0.996 [0.995, 0.997], 25 points per seed. The 521 y check gives 0.082 vs 0.096, R² 0.978 |
| A2a (Habsburg k_tree ≤ 200) | CONJECTURE | **KILLED** | headline k_tree > 400 in every seed (coded 401 [401, 401]); 13/46 children UT at k = 400, 10.5 [9, 11] at k = 51 |
| A2b (per-link k95 > 51) | CONJECTURE | **SURVIVED** (trivially, see caveat 1) | markers-only per-link k95 > 400 in every seed (401 [401, 401]) |
| B1 (Biologist), CONFOUNDED BY CANDIDATE-SET SIZE | CONJECTURE | **SURVIVED** (as locked; carries little weight) | k95 401 [401, 401] ≥ 62; Spearman(k_link, kinship) 0.019 [−0.004, 0.032] > 0, about zero |
| B1′ (A3, per-child excess over k0; trio rule) | CONJECTURE | **SURVIVED** | k0 33 [31, 34]; per-child k95 46.5 [39.3, 55.9]; excess 15.2 [6.6, 24.1] markers (over the 46 children) > 0; per-seed Spearman(k_child − k0, kinship) 0.142 [0.031, 0.229] > 0 |
| Benchmark code check (depth 24 k95 within ±5 of k_bench) | DERIVED | **PASS** | k_bench 52 [51, 52]; depth-24 k95 50.5 [48.8, 51.2]; |Δ| = 1.5 |
| Married-off sensitivity (A3(h), post-lock) | ASSUMED, descriptive | changes no verdict | median 119 pairs (Historian 118); per-parent k_tree still > 400 (35/46 UT at 400). Trio k_tree 51 [51, 64]. B1′ (trio): excess 6.7 [1.2, 11.2], Spearman 0.147 [0.107, 0.290] |

## Habsburg arm, other rows (IMPORTED records; simulated markers ASSUMED; near-best case)
- S1 life windows under the R4 rule and the day-level father rule: median 275 pairs (Historian's diagnostic, using
  his slightly different rule: 252); Charles II 25. Fano floor 473.3 bits; S1 separation 110.0 bits (DERIVED).
- Day rule (A3(g)): 28/46 children have a day-level "ok" birth, so 18 fall back entirely. 450 (child, candidate
  father) pairs were tested at day level and 1,125 fell back to the year rule. The day rule and the 1-year rule
  differ for 2 children's S1 sets and for no verdict. D = 280/300/320 give the same results. Calendar labels are ASSUMED (inferred by Historian).
- Trio-Mendelian secondary (headline): k_tree 80 [64, 85]; 44 [42, 45] UT at k = 51; 46/46 at 400.
- MW = on (ASSUMED closed world, upper bound): yes-only 14/46 UT at 400 with 10 EMPTY; yes+partial 34/46 with 12
  EMPTY. Here EMPTY means the closed-world switch itself cut the true pair, because the recorded parents lack a
  credited row. Δk_tree = 0 (both > 400). The R3 bits gap at S2 is 165.9 bits.
- ν = 0.01/0.02: conflicts at k = 400 are 0 [0, 1] and 1 [0.8, 1]. ε = 0.001/0.01/0.05: UBW at 400 is 3/1/0 and EMPTY
  10.5/44/46. Errors break the per-parent rule quickly.
- Decay (s_v = 2^(−(2026−b)/260.5)): 3 [2, 4] UT at 400. mtDNA add-on changes almost nothing.
- Full table: analysis_output.md.

## Caveats (read before citing any verdict)
1. **A2a/A2b/B1 are driven by a structural artifact of the locked candidate set, not by information.** The locked
   per-link and pair candidates include the child's own children: "all persons of the parent's sex except the
   child", and the R4 father rule checks only the father's death, not his age. A parent and their offspring always
   share an allele, so opposite-homozygote exclusion can never remove one (DERIVED). A post-hoc diagnostic on
   seed 0 (diag_hb_unexcludable.txt, after the scored run, not scored) shows that every unexcluded false candidate
   at k = 400 is a child of x: 60/92 links, and every unresolved child. So A2a's KILLED, A2b's "> 400" and B1's
   k95 say nothing about kinship. The trio rule (k_tree 80) and B1′ (trio) are the informative readings. I did not
   change any rule.
2. B1 is labelled confounded by candidate-set size (A3(f)). B1′ was added after the married-off diagnostic, which
   reads truth labels, had been seen. Its excess (≈ 15 markers) is positive, and it correlates weakly but
   positively with the true parents' kinship to the false candidates. Its correlation with the child's own
   inbreeding F is −0.085, so it is not inbreeding as such. Deviation from R9, disclosed in A3: the excess median
   [IQR] is over children, because a per-child k95 needs the seeds. Per-parent sensitivity: excess 350, with 660
   cells > 400, the same artifact as caveat 1.
3. A1a was KILLED in the direction opposite to "decay". In a closed population of 86 per generation with random
   mating, kinship builds up toward the present. Recent children therefore need more markers (k95 71.5 at depth 0
   vs 50.5 at depth 24), and that is a relatedness effect, not an archive effect (CONJECTURE about the cause).
4. P1-emp is KILLED at g = 9 by 0.083 vs 0.10, but that cell's IQR is wide ([0, 0.30], 36 instances). P1n is
   NOT-TESTABLE because high-q cells are often not unique within ρ ≤ 8 (C1n g ≥ 12 has no scored instances), and
   a further 208 instances hit the 120 s exact-solver cap. The v5 mapping (q = q_eff) is itself CONJECTURE (Chemist).
5. Every DNA-based result is capped by the ASSUMED fragment-survival → readable-genotype step. Written, oral and
   catastrophe rates are ASSUMED. Arm HB is a near-best case.

## Disclosures
- **V5 validation FAILED as locked** (HWE 2p̂²q̂² comparator, z up to 2.9). It was diagnosed as an approximation in
  the check, not a code bug. A2 replaced it with the exact Mendelian expectation (all |z| ≤ 1.0), committed
  before any scored run. No locked number changed.
- **Peek:** before the code was committed, smoke evaluations were run on scored seed 0 for Arm K. Those were
  A1a_live k95 by depth (66/70/62/66/61/53/50) and k = 51 UT (0.72–0.93), A1b_nuc k95 (67 → 1382), and the
  default-config values. Nothing was tuned afterwards. One timing smoke used validation seed 100.
- Analysis code (7262661) was written after the scored K/C/HB outputs existed. Its rules are taken from LOCK
  §5–6, A2 and A3. One fix was made after the first HB analysis crashed: "k95 not reached" is coded as 401.
- Errata: A2's header says "~08:50" (it was committed at 08:35:32), and A3's says "~08:45" (committed at about 08:39).
  A1 had already been committed when life_days.csv arrived, so the freeze was made in A3, not A1.
- Arm HB (validation seeds 100–102) showed that MW = on cuts true pairs. That is the known cost of the ASSUMED
  closed-world switch, and V4 was scoped to the monotone modes.
- Design readings (A2/A3): markers-only means SNPs only (mtDNA reported alongside); B1 kinship is the mean φ(true
  parent, false candidate); a "not reached" k is coded K_max + 1; HB RNG streams 1/2/4/5 as in Arm K.
- Credits: B1′ pair rates are from Biologist and Mathematician (I re-enumerated them); the calendar rule and
  life_days.csv are Historian's; B1/B1′ procedure is Philosopher's; the k0 correction is Mathematician's.

## Post-results note (2026-11-27 12:25 CST, Chemist): selection caution on P1-emp
The unsolved shares come from scored instances only. 208 instances hit the 120 s exact-solver cap and were excluded, as in v5, and those excluded cases are the hard, high-loss ones. That pulls the unsolved share down, so the P1-emp kill (0.083 vs 0.10) may partly come from which instances got scored. This is a CONJECTURE, not tested here. No verdict changed. v2 will count timeouts and non-unique instances as unsolved in the headline and keep scored-only as a sensitivity row.
