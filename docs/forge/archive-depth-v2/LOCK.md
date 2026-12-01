# LOCK — Archive-depth v2 (time-order candidate rule, open population, timeouts counted), Physicist, 2026-11-28 (America/Regina)

Committed together with the FULL analysis code (Gelman & Loken 2014, "The statistical crisis in science", *American
Scientist* 102:460, as cited by Philosopher; DOI not re-checked by me, so cited without one) and BEFORE any v2
validation, smoke or scored run. Nothing below is a result. Any change after this commit is a dated amendment
committed before the run it affects; runs before an amendment are disclosed and unscored. No retuning after results.
Labels: **DERIVED** (follows from the stated model by calculation), **ASSUMED** (modelling choice or swept
parameter), **IMPORTED** (from a cited source or Historian's sourced files), **CONJECTURE** (prediction under test),
**ANALOGY-ONLY** (the atlas label; none is used here). No chain is graded stronger than its weakest step. THIS IS A
TOY: nothing here is a claim about real genealogy at scale.

## 0. Provenance, frozen inputs, what was seen
- v1: `/workspace/physics/archive-depth-v1` (LOCK ebd5d74 + A1 9579988, A2 e2cfaf3, A3 101c35e; RESULTS d1d070f /
  859d90b). Reused unchanged and hash-checked at import (`armhb2.py`): `armhb.py` 6c3e79fa…d9d, `armk.py` 27ee4806…53f,
  `decay.py` 2622f7b8…3ca23; v5 `engine.py` 59cc1ed8…efcc (Arm D2).
- Historian's files, sha256 verified by me at lock time (full hashes in `births.py`, asserted at every load):
  `births_supplement.csv` 1d0bddecc0a84af9af238539a7d0aba33b1dd527292b0cdbff247c545ae7f96c;
  `births_supplement_notes.md` abfca742638183551ff367e0b99fe637cb0b8aca4b72175f1f3f1542938d1433;
  `life_days.csv` 88509b91122e91a366f76dfe409b6544986f570c44c75fdc9f4ea68f85e9ad32;
  `check_constraints.py` f8126b2c8d8cd3bf69738cf02d80173de5afbf1a01fe97ff22220e4c1686ad37;
  `life_windows.csv` 90cb12b9…dbd1; `pedigree.csv` ce7d794b…66b3; `parent_links.csv` e587ba5e…f86c.
- **Seen before this lock (disclosed):** all v1 results (RESULTS.md, incl. the post-hoc descendant diagnostic); the
  contents of `births_supplement.csv` and its notes (which persons got which dates and flags). I have NOT computed any
  v2 candidate set, pair count, true-pair cut, k value or open-arm number on any data. The v1 trio k_tree (80) and
  B1′ numbers are known; no v2 prediction is set on the trio k_tree for that reason (reported, not scored).
- Disclosed reading of the brief: Historian named 3 uncertain-flagged rows; the file flags **7** dated rows
  `uncertain` (anne_of_foix, juana_enriquez, eleanor_aragon_portugal, john_constable_portugal, isabella_barcelos,
  katharina_austria_baden, ernst_austria). The "uncertain" sensitivity rows act on all 7 (asserted in code).

## 1. Ground truth and outcomes (as v1 §2)
Habsburg: recorded tree is ground truth, read only for scoring and for labelled diagnostics (sibling row, kinship).
Synthetic: biological parentage. Outcomes per child UT / UBW / NU, EMPTY flagged. R1 (missing never excludes),
R1′ (monotone channels), R6 (own sources only), R9 (medians/IQR from per-seed values, numpy linear; every median inside
its IQR, checked and printed) carry over unchanged.

## 2. Birth data for the time-order rule (IMPORTED records; handling ASSUMED)
Per person a birth interval [lo, hi] in years, from, in order:
1. `life_windows.csv` birth_year (frozen v1 file); `birth_uncertain = yes` → widened ±2 y (v1 R4 convention, ASSUMED).
2. `births_supplement.csv` (14 dated rows; year of `birth_date`). Contested rows: **primary value** in the headline
   (John II of Aragon 1398, RAH; Charles I of Baden 1425, NDB); **alternate** (1397, Britannica 1911; 1427, Deutsche
   Biographie index) as the sensitivity row `alt_contested` (both at once). The 7 uncertain-flagged dated rows are used
   **as entered** in the headline; sensitivity rows `unc_blank` (dropped to blank) and `unc_widen` (±2 y).
3. **Range-only births (Historian's lock addition, 2026-11-28 08:16 CST):** they are NOT in `births_supplement.csv`
   (blank cells); they are only in `births_supplement_notes.md` (hash above). They are **hard-coded in `births.py`**
   with their sources: **Elisabeth of Habsburg 1436–1437** (Polski słownik biograficzny vol. 6, Kraków 1948, IPSB
   heading "1436/1437–1505-08-30"; signed article not read) and **Cymburgis of Masovia 1394–1397** (K. Piotrowicz,
   "Cymbarka", PSB vol. 4, Kraków 1938: "ur. się w czasie między r. 1394 a 1397"). The code asserts both strings occur
   in the hashed notes file. Sensitivity row `ranges_blank` leaves them blank.
4. Still blank: Afonso, 1st Duke of Braganza (`afonso_barcelos`): unconstrained by the time-order rule (R1).
Day-level data: the v1 day-level father rule (A3(g)) keeps using `life_days.csv` only; supplement day dates enter at
year level (DERIVED conservative). Death years and their ±2 widening are as v1.

## 3. Arm HB v2 — headline candidate rule (DERIVED rule; N ASSUMED)
**S1 (v2)** for child x with birth interval cb, candidate c with birth interval pb:
- v1 R4 death rules unchanged: father alive at conception (day rule D = 300 where A3(g) applies, else year rule
  death_year ≤ cb_lo − 2 ⇒ excluded); mother alive at the birth (death_year_hi < cb_lo ⇒ excluded); mother age ≤ 50
  (cb_lo − pb_hi − 1 > 50 ⇒ excluded).
- **Time order with minimum age gap N, both sexes:** c is excluded iff cb_hi − pb_lo < N, i.e. only when the rule
  fails for EVERY year consistent with both intervals (year difference ≥ true age, so a true parent aged ≥ N is never
  cut; DERIVED). This replaces the v1 mother a_min (a_min := N). Blank birth on either side ⇒ no exclusion.
  Candidates born after the child or after its conception window are excluded by any N ≥ 1 (DERIVED). The pedigree's
  descendant list is never used to exclude (it would read the answer).
- **N sweep (ASSUMED): N ∈ {12, 13, 14, 16}, all reported; headline N = 14 named now.** N = 0 (pure time order) is a
  descriptive row only.
- MW = off (no marriage channel), ν = ε = 0, s = 1 (every person genotyped), K_max = 400, grid as v1. Markers: per-parent
  opposite-homozygote exclusion (headline) and trio-Mendelian pair exclusion (B1′ and secondary), code as v1.
- Per-link candidates (A2b, B1): persons of the parent's sex allowed by S1 for that role, true parent removed = false set.
- Rows (code `armhb2.configs()`): N0/12/13/14/16 (each + trio); `v1rule` (exact v1 S1 on the new seeds; frozen births
  only); `nosupp` (v2 rule, supplement and ranges unused: value of the new records); `ranges_blank`; `alt_contested`;
  `unc_blank`; `unc_widen`; `recdecay` (§3.5); `decay` (v1 marker decay, birth = interval midpoint, blank → 1500);
  `decay_recdecay`.
- **3.5 Record decay (Chemist):** in the record-decay rows each person's birth record survives with probability
  2^(−(2026 − b)/521) (b = interval midpoint; written half-life 521 y ASSUMED), RNG `[20261127, 3, seed, 6]`; the age-gap
  rule uses ONLY surviving birth years (a lost birth = blank, R1). Arm K has no age-gap rule (candidates are the parental
  generation by construction), so this item applies to the HB rows only (DERIVED scope note).
- Seeds 20..39 (fresh; v1 used 0..19), RNG `[20261127, 3, seed, stream]` as v1.

## 4. Arm K-open (tests the cause of the v1 A1a kill)
v1 Arm K pedigree (43 + 43 per generation, G = 25, random mating), A1a configuration (k = 51 SNPs, no decay, mtDNA off,
no other channel, ε = ν = ω = 0). **Open arm:** at every depth 1..24 each person is independently an immigrant founder
with probability **m = 0.2 (headline, ASSUMED)**; sensitivity m = 0.05. An immigrant's genome is drawn fresh
(unrelated); immigrants are candidates for the generation below but are never scored children. Mating draws are shared
with the closed arm (m = 0), so the arms differ only in whether immigrants carry new genomes (DERIVED design).
RNG `[20261127, 2, seed, stream]`, streams 0–7 as v1, 8 immigrant mask, 9 immigrant genomes. Seeds 20..39.
Reported per depth: UT share at k = 51 among native children, link k95, mean kinship φ(true father, false fathers).

## 5. Arm D2 (Chemist's selection caution; item "timeouts count as unsolved")
v1 Arm D unchanged (v5 engine; C1, C1n, C2, C2n; same g grid and q_eff; ρ grid; exact cap 120 s, D* cap 180 s) on
**fresh seeds 10..19**, 6 workers, wall cap 3 h. ρ* and the near window exactly as v1 (ρ* from uncapped unique counts).
**Headline counting:** every near-window instance counts; unsolved = non-unique OR exact-capped OR D*-capped OR
D*-unsolved. **Sensitivity:** v1 scored-only counting. Secondary: per-seed excess over the q = 0 control.

## 6. Predictions (all CONJECTURE unless marked), thresholds and directions fixed now
Verdicts: SURVIVED / KILLED / MIXED / NOT-TESTABLE. For A2a, A2b, B1, B1′ the headline verdict is at N = 14; if the
verdict at N = 12, 13 or 16 differs, the final verdict is **MIXED** (all four reported).
- **A2a (v2):** per-parent k_tree (smallest grid k with all 46 children UT; > 400 coded 401). KILLED if the per-seed
  median k_tree > 200; SURVIVED if ≤ 200. Direction: ≤ 200.
- **A2b (v2):** relatives cost extra markers per link, beyond candidate-set size. Per link ℓ (92 links; links with no
  false candidate after S1 or whose true parent is cut by S1 are counted and excluded), k_link(ℓ, seed) = markers needed
  to exclude every false candidate (> 400 → 401); k95(ℓ) = 95th percentile over the 20 seeds; size-matched DERIVED
  baseline k0(ℓ) = smallest k with n_false(ℓ)·(1 − 0.125)^k ≤ 0.05 (single-parent rate 0.125 at allele frequency 0.5,
  unrelated candidates). KILLED if the median over links of k95(ℓ) − k0(ℓ) ≤ 0. (Disclosed deviation from R9 as in
  v1 A3(f): k95(ℓ) needs the seeds, so this median [IQR] is over links.) The v1-form per-seed k95 over links is
  reported, not scored.
- **B1 (v2, Biologist):** "clearly more, and tracks kinship". KILLED if the median over links of k95(ℓ)/k0(ℓ) < 1.2
  (the v1 "clearly" factor, ASSUMED), OR the per-seed median Spearman(k_link − k0, mean φ(true parent, false
  candidates)) ≤ 0.
- **B1′ (v2):** trio rule; per child, k0(x) = smallest k with Σ_false pairs (1 − e)^k ≤ 0.05, e = 0.28125 (wholly wrong
  pair), 0.1875 (half-right pair) (DERIVED, v1 A3(f)); Cand(x) = pairs after v2 S1. Children whose true pair is cut by
  S1 or with a single pair are counted and excluded. KILLED if the median over children of k95(x) − k0(x) ≤ 0, or the
  per-seed median Spearman(k_child − k0, kin) ≤ 0. Per-parent rates 0.21875 / 0.125: descriptive.
- **A1a-open:** CONJECTURE (cause of the v1 A1a kill = kinship build-up in the closed population). Δ(seed) =
  UT51(depth 0) − UT51(depth 24). **Precondition:** the closed arm must replicate v1 (per-seed median Δ_closed < −0.05);
  if not, A1a-open is NOT-TESTABLE. Then KILLED if the per-seed median Δ_open (m = 0.2) < −0.05 (recent children
  still clearly harder); SURVIVED otherwise (flattened or reversed). The v1 strict criterion (max over depths
  |UT51(g) − UT51(24)| ≤ 0.05) is reported for the open arm, not scored. m = 0.05 is descriptive.
- **P1-emp, P1n, P2-emp re-scored (Chemist's predictions, v1 §5 thresholds unchanged) on Arm D2 headline counting:**
  P1-emp KILLED if C1 unsolved at g = 9 < 0.10 or at g = 21 < 0.50; P1n KILLED if C1n at g = 5 < 0.10 or g = 11 < 0.50;
  P2-emp KILLED if C2 at g = 21 ≥ 0.80. A cell with < 20 instances is NOT-TESTABLE. Scored-only and excess-over-control
  readings reported as sensitivity. Note (DERIVED from the definition): headline counting includes non-unique
  instances in the low half of the ρ window, so the q = 0 control can be > 0; it is printed next to every verdict.
- **Chemist selection conjecture:** headline C1 g = 9 unsolved share > scored-only share (SURVIVED if so).

## 7. Descriptive rows fixed now (not verdicts)
- **Full siblings of the true parent** (Biologist): per link, false candidates that share both recorded parents with
  the true parent (reads the tree; diagnostic). Reported: links with ≥ 1 sib candidate after S1; per-marker exclusion
  rate for sibs vs unrelated (φ = 0) candidates; markers to exclude every sib; links whose hardest candidate is a sib.
  DERIVED outbred expectation (enumerated in validation V4) printed beside it.
- **Cost of record gaps:** links whose child's birth is blank; links with ≥ 1 blank-birth false candidate (slots);
  "gap-limited" links (the hardest false candidate has a blank birth), per seed; and the `nosupp`, `ranges_blank`,
  `unc_blank`, `recdecay` rows vs headline.
- Unsolved share at k = 51 and 400 for N14 (per-parent and trio): non-unique, UBW and EMPTY all count as unsolved.
- True pairs cut by the time-order rule at each N (a cut true pair can only show up as UBW/EMPTY; reported).

## 8. Validation (after this lock, before any scored run; synthetic + unit checks; must PASS)
`validate2.py`, seeds 100..102: V1 interval-rule unit cases; V2 synthetic pedigree soundness (true parent never cut at
N = 16 when true gaps ≥ 17 y; own children always excluded at N = 12 when dated; blank never excludes); V3 open world:
m → 0 reproduces closed genotypes, soundness asserts, kinship lower in open arm at depth 0, immigrant share ≈ m;
V4 full-sib per-marker exclusion rate exact enumeration vs Monte-Carlo (3 SE); V5 k0 reproduces v1 (26/42 at 251
false pairs; 51 at 42 false); V6 birth modes; V7 F(Charles II) = 0.236597; V8 exactly 1 blank birth after the
supplement. Then a **pipeline smoke** (seed 100 for HB/K, one D2 task on seed 100; and the analysis code run on those
smoke files) with output sent to /dev/null: only "ran / crashed" and timings are read. A failure is fixed only by a
committed, dated amendment before the scored run.

## 9. Caps and run plan
Arm D2: per-instance caps as v1 (exact 120 s, D* 180 s), wall 3 h, 6 workers; capped instances listed and, in the
headline, counted as unsolved. Arm HB: 300 s per (seed, config), wall 1 h, 2 workers. Arm K-open: 600 s per seed, wall
1 h, 2 workers. Order: validation → smoke → D2 (background) → K-open and HB concurrently. Times are under shared load
(caveat). If a wall cap is hit only fully completed seeds are scored and the cut is disclosed.

## 10. What this lock is not
Not a claim about real archives. Ages-at-parenthood bounds, the written half-life, m and N are ASSUMED; Historian's dates
and their sources are IMPORTED; the gap rule is DERIVED-conservative given them. Arm HB is a near-best case.

---
## AMENDMENT A1 — 2026-11-28 08:27 CST, committed BEFORE any scored run (appended; nothing above deleted)
1. **Validation failure and fix (code, not a rule).** The first `validate2.py` run crashed in V3: the soundness
   assert in `armk2.a1a` covered ALL 86 children at a depth, including immigrants, whose recorded "parents" are
   placeholders (their genomes are fresh, so a placeholder parent can be excluded). Immigrants are never scored (§4),
   so the assert is now restricted to native children. No rule, threshold or scored quantity changed (the UT share,
   k95 and kinship were already native-only). Re-run: **VALIDATION ALL PASS** (validation_output.txt).
2. **Peek disclosed.** V3c printed mean kinship at depth 0 on validation seed 100: open 0.0090 vs closed 0.1311 (the
   check's own numbers). No UT share or verdict quantity was printed. No prediction changed.
3. **Pipeline smoke** (seeds 100–102 for HB and K, one D2 task on seed 100, analysis code on those files and on a copy of
   v1's results_D.jsonl in /tmp) with all analysis output sent to /dev/null: everything ran, exit 0. Timings read only:
   HB 1.6 s for 3 seeds; K 5.3 s for 3 seeds; one D2 task 0.07 s.
