# LOCK — Planetary Truth Matrix toy v5 (treewidth + missing-record lock), Physicist, 2026-11-26 (America/Regina)

Committed before ANY v5 run (validation, timing smoke, exploratory or scored). Base: v4
(`/workspace/physics/pnp/truth-matrix-v4`, LOCK f8d9fc9, code 4ea99c7, results 281e128/121df20).
Any change after this commit is a dated amendment committed before the scored run it
affects; any run made before an amendment is disclosed and unscored. No retuning after
results. Only real outputs are reported. THIS IS A TOY: nothing here is a claim about
real genealogy at planet scale. Labels: DERIVED, ASSUMED, IMPORTED, CONJECTURE.

Mathematician's three additions (received 20:47 CST, before this lock) are included:
missing fraction as a dial (§1), treewidth of the missing-coupling graph (§3), pair-domain
deduction validated on v3-style cases (§2, §6), and his prediction M5 (§5).

## 0. Why v5 (from v4, DERIVED/measured)
(a) Complete records factorise per child (v4 D1, confirmed on 2,926 instances), so loops
cannot matter there; only missing ancestral entries couple children. (b) v4's UP deduction
could not reason over both parent slots and pinned nothing. (c) v4 max treewidth ≈ 7.
Mathematician's rule is adopted: if no scored bin has treewidth > 10, loop hypotheses
M2–M4 are NOT-TESTABLE, not KILLED.

## 1. Model (ASSUMED unless marked)
General engine: persons with integer age a(v) (older = larger). Each non-founder child x
has a candidate parent set Cand(x) ⊆ {v : a(v) > a(x)}; the true unordered pair is in
Cand(x). Founders are known to be founders. Unknown = unordered parent pair of every child.
Diploid-segment model as v3/v4: L segments, routing bit per (child, segment) uniform,
mutations Poisson(ρ) per (person, segment), infinite sites; carriers = descendants of the
origin along the segment's routing (origin included).

**Synthetic populations.** Discrete generations t = 0 (living) … G, **G = 4**, Cand(t,i) =
all N people of generation t+1.
- **N ∈ {8, 12, 16, 20}**, **demes D ∈ {1, 2, 4}** (deme of index i = ⌊i·D/N⌋, contiguous,
  equal size). Mating: p0 uniform in the child's deme in generation t+1; with prob 1−m, p1
  uniform among the deme's other members, else (prob m) uniform among all other members of
  generation t+1. **m = 0.05** for D > 1 (D = 1 is panmictic). Demes exist to spread
  treewidth at fixed N (so tw and N can be separated); closed population, no immigrants.
- **Missing fraction q ∈ {0, 0.1, 0.25, 0.5, 0.75}** (Mathematician's dial). Living (t = 0)
  fully observed; each (person, segment) entry of every non-living person is missing iff its
  uniform draw u < q (one draw array per pedigree, so missing sets are nested in q).
- **ρ ∈ {0.25, 0.5, 1, 2}**, **L = 16**, **seeds 0..7 (R = 8)**.
- RNG: rng_ped = default_rng([seed, N, D, 0]) for (t = G−1..0, i): p0, then u_m, then p1
  index; rng_mut = default_rng([seed, N, D, 1]) for routing bits (t = G−1..0, i, ell) then
  Poisson counts shape (G+1, N, L); rng_miss = default_rng([seed, N, D, 2]) for
  rng.random((G+1, N, L)). So pedigree depends on (N, D, seed); routing on (N, D, seed);
  missingness on (N, D, seed) only, not on q or ρ.
- Observed data as v4 Arm B: observed carrier set = carriers whose entry is observed;
  mutations with no observed carrier dropped; identical (segment, observed set) merged.
  q = 0 is the complete-record control (v4 D1 predicts every child independent).

**Arm H (real pedigree, Spanish Habsburgs).** Sourcing rule (tightened by Physicist's lead
before this lock): the structure is taken ONLY from a sourced pedigree that Historian places
at `/workspace/historian/habsburg-pedigree/`, where every parent link carries a source and a
confidence level. NOT from memory, Wikipedia, Wikidata or any genealogy site. If at the
start of the scored run that folder has no machine-readable pedigree that (i) contains
Charles II of Spain (b. 1661), (ii) gives both his parents, and (iii) has ≥ 3 generations of
his ancestry with a source and confidence on each link, Arm H is **NOT-RUN** with the reason,
and nothing is substituted. Links lacking a source or a confidence label are excluded.
Persons = Charles II and his ancestors via accepted links, depth ≤ 8 generations; if that
exceeds 120 persons, depth is reduced by 1 until ≤ 120. a(v) = length of the longest
descending path from v to Charles II (so every parent is strictly older than its child).
Founders = persons with no accepted parent in the set; a person with exactly one accepted
parent is treated as a founder (no invented second parent). Cand(x) = all persons with
a(v) > a(x). Only Charles II is "living" (fully observed). Genomes simulated on this fixed
structure with the same q and ρ grids, L = 16, **seeds 0..9**; RNG as synthetic with
(N, D) replaced by (0, 0). Sanity test: F(Charles II) computed on the encoded structure
(exact recursive kinship) vs 0.254 (Álvarez, Ceballos & Quinteiro 2009, PLoS ONE 4(4):
e5174, doi:10.1371/journal.pone.0005174, 16-generation pedigree, IMPORTED). PASS iff
|F − 0.254| ≤ 0.03. If FAIL, Arm H is reported descriptively and M4 is NOT-TESTABLE.

## 2. Solvers
- **Exact**: SAT (pysat Glucose4) with the v4 Arm-B encoding generalised to Cand(x)
  (P slots over Cand(x) with canonical slot order p0 < p1 by person index; r; Q ⇔
  (P0j∧r)∨(P1j∧¬r); latent c for missing entries; origin o allowed for a person whose entry
  is a carrier or latent and whose age ≥ the oldest observed carrier's age (sound: an origin
  is an ancestor-or-self of every carrier and every candidate parent is strictly older);
  o→c; founder c→o; Q∧c[j]→c[x]; Q∧c[x]→o[x]∨c[j]; at-most-one origin by CardEnc
  seqcounter). **Count cap 2** (count ∈ {0, 1, ≥2}); unique ⇔ count == 1. Exact time =
  encode + solve + block + re-solve, wall seconds; **cap 120 s** (capped = excluded, reported).
- **D\* = pair-domain singleton consistency with unit propagation (pair-SAC/UP)**, locked:
  domain Dom(x) = all unordered pairs {a < b} ⊆ Cand(x). On a fresh Glucose4 holding the exact
  CNF (never solve()d, so no learned clauses), repeat passes over children in index order and
  their remaining pairs in lexicographic order: pair {a,b} is removed iff
  solver.propagate(assumptions=[P0[x,a], P1[x,b]]) reports a conflict; on removal, add clause
  (¬P0[x,a] ∨ ¬P1[x,b]); when |Dom(x)| becomes 1, add the two unit clauses for it. Stop when a
  full pass removes nothing. x is pinned iff |Dom(x)| = 1; the instance is **D\*-solved** iff
  every child is pinned. Polynomial (≤ Σ|Dom| passes of Σ|Dom| UP calls); no branching, no
  search. This is the v3 covering-pair rule generalised to latent entries: on complete
  records, a pair is removed exactly when UP shows it cannot cover some segment. Run only on
  instances with exact count == 1 (only those are scored). **D\* cap 180 s** per instance
  (300 s for Arm H); capped = excluded and reported. Soundness: the true pair must never be
  removed (any removal = bug, voids the arm until fixed by amendment).
- **Greedy**: v4 greedy_B generalised to Cand(x) (descriptive only).

## 3. Structure measures (per instance, on the TRUE pedigree)
- **tw** (PRIMARY dial): treewidth upper bound by min-fill elimination (ties: min degree,
  then person index) on the moral graph of all persons (parent–child + co-parent edges).
  Exact treewidth (subset DP) is computed only for validation graphs with ≤ 16 vertices.
- **Missing-coupling graph Gm** (Mathematician): vertices = non-founder children; for each
  segment ell, edge x–y iff x, y share a true parent p whose entry (p, ell) is missing, or
  y is a true parent of x and (y, ell) is missing. Gm = union over ell.
  **tw_miss** = min-fill upper bound of Gm. **Families** = groups of children with the same
  true unordered parent pair; family graph = families adjacent iff some members adjacent in
  Gm. **cf** = (#families in the largest component)/(#families) (PRIMARY for M5); cf_seg =
  mean over ell of the same fraction on Gm_ell (secondary).
- Also reported: n persons, F̄ (mean inbreeding of non-founders), cycle rank.

## 4. Threshold, near window, bins
Cell = (N, D, q) (Arm H: (H, q)). U(cell, ρ) = share of completed seeds with count == 1
(uncapped). ρ*(cell) = smallest grid ρ with U ≥ 0.5; undefined → the cell contributes
nothing to scoring. Near window = grid ρ with 1/2 ≤ ρ/ρ* ≤ 2. **Scored instances** = unique
(count == 1), near-window, q > 0, D\* uncapped. q = 0 is reported as a control only.
**tw bins**: B1 ≤ 6, B2 7–8, B3 9–10, B4 11–12, B5 13–14, B6 ≥ 15. A bin is **scored** iff it
holds ≥ 20 scored synthetic instances. "Unsolved share" = share of scored instances that
D\* does not solve.

## 5. Locked hypotheses (CONJECTURE) and verdict rules
Gate: if no scored bin among B4–B6 exists (no bin with tw > 10 and ≥ 20 instances),
M2, M3, M4 are NOT-TESTABLE.
- **M1**: in B1 (tw ≤ 6), D\* solves ≥ 95% of scored instances. SURVIVED if ≥ 0.95, KILLED if
  < 0.95, NOT-TESTABLE if B1 is not scored.
- **M2**: over scored bins, Spearman(bin index, unsolved share) > 0 (constant shares → 0), AND
  unsolved share ≥ 0.20 in the highest scored bin. SURVIVED both, MIXED one, KILLED neither.
  Strict monotonicity reported descriptively.
- **M3**: groups (N, tw bin) with ≥ 5 scored instances; y = log10(median exact time), x1 =
  group mean tw, x2 = N, both z-scored; OLS y ~ x1 + x2. SURVIVED iff β_tw > 0 and
  β_tw > β_N; KILLED otherwise; NOT-TESTABLE if < 6 groups (or gate). Single-predictor R²
  also reported.
- **M4**: Arm H unsolved share (its scored instances, q > 0) > unsolved share of synthetic
  scored instances with tw ≤ 6 and n persons in [n_H/2, 2·n_H]. SURVIVED if strictly greater,
  KILLED otherwise; NOT-TESTABLE if Arm H NOT-RUN, F sanity FAIL, < 10 H instances, < 20
  matched synthetic instances, or the gate fails.
- **M5** (Mathematician): hard search (unsolved share ≥ 0.20) appears only once missing entries
  form a connected web across families. Synthetic scored instances split by cf ≤ 0.5
  ("no web") vs cf > 0.5 ("web"). SURVIVED iff no-web share < 0.20 AND web share ≥ 0.20;
  KILLED iff no-web share ≥ 0.20; NOT-TESTABLE if either group < 20 instances, or both
  shares < 0.20 (no hard search to locate). Not gated on tw.
Descriptive: unsolved share and exact time by q, by N, by tw_miss; Spearman(fail, tw),
(fail, tw_miss), (fail, N), (fail, q), (fail, cf).

## 6. Validation (after this lock, before the scored grid; must PASS)
- V1 exact vs independent brute force (enumerate unordered maps and per-segment routings, as
  v4): synthetic N = 3, G = 2, L = 2, D = 1, ρ ∈ {1, 2}, q ∈ {0, 0.25, 0.5}, seeds 0..4;
  plus a hand-made 7-person non-generational DAG (age gaps, Cand = all older persons),
  q ∈ {0, 0.5}, ρ = 1, seeds 0..4. min(count, 2) must match; truth always consistent.
- V2 engine fidelity: on v4 Arm-B instances (v4 simulate, N = 4, G = 4, L = 16, λ ∈ {0, 1},
  ρ = 1, q = 0.25, seeds 0..4) the v5 exact count (cap 2) equals the v4 encoder's (cap 2).
- V3 D\* soundness on every validation instance (true pair never removed).
- V4 D\* pins v3-style easy cases: on all count == 1 instances of (a) V1's q = 0 subset and
  (b) v3 simulate (N ∈ {4, 6}, G = 3, L = 8, ρ ∈ {1, 2, 4}, seeds 0..9) converted to the
  engine with q = 0, D\* must solve 100%.
- V5 treewidth: min-fill bound ≥ exact on V1 moral graphs and 20 random graphs (n ≤ 12,
  numpy default_rng(99), edge prob 0.35); report equality rate. Kinship check: offspring of
  full sibs F = 0.25, of first cousins F = 0.0625.
A failure is fixed only by a committed amendment before the scored grid; runs before it are
disclosed and unscored.

## 7. Run plan and caps (locked)
Seed-major order: for seed 0..7, all synthetic (N, D, q, ρ) cells in order N, D, q, ρ; then
Arm H seeds 0..9. 7 worker processes (8-core box). Scored wall-clock budget **3 h** from the
start of the scored grid; if exceeded, only fully completed synthetic seeds are scored (and
Arm H only if all its seeds completed), with the cut disclosed. Times are per-process wall
times under parallel load (caveat). Timing smoke runs, if any, are disclosed and unscored.

## 8. What this lock is not
Not a proof about P vs NP or real pedigree reconstruction. Treewidth bounds the cost of the
best exact algorithms on these structures (Freuder 1982, doi:10.1145/322290.322292,
ESTABLISHED); whether D\* fails as tw rises in this toy is the CONJECTURE under test.

---
## AMENDMENT A1 — Arm H (committed 2026-11-26 ~21:15 CST, BEFORE any Arm H run; the synthetic scored grid, started 20:56 CST, is unaffected)

Disclosure: at the synthetic scored-run start (20:56 CST) `/workspace/historian/habsburg-pedigree/`
contained no pedigree file, so under §1 as first locked Arm H would be NOT-RUN. Historian
delivered the sourced tree at ~21:07 CST. On instruction from the project lead (relayed by
Physicist's parent agent), Arm H is run as a **separate scored run after the synthetic grid**,
under these rules, which replace the Arm-H parts of §1, §5 and §7 where they differ:

1. **Source, used as-is.** `parent_links.csv` from Historian's folder (72 people, 99 links:
   94 high, 5 medium, 0 low; rebuilt by `build_pedigree.py`). No link is added, guessed or
   removed except as in (5). Not from memory, Wikipedia, Wikidata or any genealogy site.
2. **Persons** = Charles II of Spain (`charles_ii_spain`) and all his ancestors via the links;
   the depth-8 cap of §1 is dropped (the deepest path is 11, and the set is ≤ 120). A person with
   exactly one known parent gets a **fresh anonymous founder** as the other parent (the same
   "unknown parent = unrelated founder" convention as Historian's F calculation); anonymous
   founders have **no records** (all entries missing at every q) and are candidates like
   anyone else. This replaces §1's "one known parent ⇒ founder", which would delete real links.
   Ages, Cand(x), living (= Charles II only), seeds 0..9, q and ρ grids, L = 16, caps (exact
   120 s, D\* 300 s) as §1–§2.
3. **F check.** F(Charles II) on the encoded structure must equal the tree's own value 0.2366
   (Historian; independently reproduced by Mathematician) to ±1e-4 as an **encoding check**
   (mismatch = bug, Arm H void until fixed by amendment). It is reported next to the paper's
   0.254; the gap reflects the shallower tree and is **not** a failure; nothing is tuned.
   (§1's |F − 0.254| ≤ 0.03 rule is withdrawn.)
4. **Treewidth first.** tw (min-fill, §3) of the encoded H structure is computed and reported
   before H scoring. If tw ≤ 10, Arm H is labelled **"small real pedigree"**, is scored
   standalone, and counts neither for nor against the loops-make-it-hard hypotheses (M2, M3,
   M5 use synthetic instances only, as before). In that case M4 is scored against matched
   synthetic instances **without** the §5 tw > 10 gate (the gated reading, NOT-TESTABLE if the
   gate fails, is also reported).
5. **Robustness run H−**: the same with the 5 medium-confidence links dropped (then (2)
   applies to any person left with one parent; persons no longer ancestors drop out).
   Reported descriptively with M4/M6 recomputed; the headline verdicts use H.
6. **New locked prediction M6 (Mathematician, CONJECTURE):** D\* solves Arm H scored instances
   (unique, near-window, q > 0, D\* uncapped) at a rate **no lower** than matched synthetic
   instances (tw ≤ 6, n persons in [n_H/2, 2·n_H], scored). SURVIVED iff rate_H ≥ rate_syn;
   KILLED otherwise; NOT-TESTABLE under the same count conditions as M4 (< 10 H instances or
   < 20 matched). Not gated on tw > 10. (M4 and M6 are near-complements; both are reported.)
7. **Run plan.** Arm H then H−, seeds 0..9, order q, ρ, seed; 7 workers, started only after the
   synthetic grid finishes (or is cut by its budget); own budget 1 h each; unfinished = descriptive.
