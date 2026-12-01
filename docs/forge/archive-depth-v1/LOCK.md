# LOCK — Archive-depth v1 (how many separating bits per generation keep the past recoverable), Physicist, 2026-11-27 (America/Regina)

Committed before ANY archive-depth code, validation, smoke or scored run. Nothing below is a result.
Any change after this commit is a dated amendment committed before the run it affects; any run made
before an amendment is disclosed and unscored. No retuning after results. Only real outputs are
reported. THIS IS A TOY: nothing here is a claim about real genealogy at planet scale.
Labels used: **DERIVED** (follows from the stated model by calculation), **ASSUMED** (a modelling
choice or swept parameter), **IMPORTED** (taken from a cited source), **CONJECTURE** (a prediction
under test). No chain is graded stronger than its weakest step.

## 0. Provenance, reuse and frozen inputs
**Reused from truth-matrix v5** (`/workspace/physics/pnp/truth-matrix-v5`, local repo, HEAD 97f21cf):
LOCK ee62729 (+ amendment A1 e3c1017), code + validation ee1e9b5 (`engine.py`: `make_synth`,
`observed_muts`, `exact` (pysat Glucose4, count cap 2, 120 s cap), `dstar` (pair-SAC/UP, 180 s cap),
`kinship`, `minfill_tw`), Habsburg loader 8aa4974 (`habsburg.py`, anonymous-founder convention of
v5 A1(2)), results 0daed0b / 97f21cf. `engine.py` is imported unchanged from commit 97f21cf
(sha256 prefix 59cc1ed8e5017846; last changed in ee1e9b5); `habsburg.py` sha256 prefix b158d58e0426f4c8.
v5 findings carried in (IMPORTED from v5 RESULTS): D* unsolved share 0 / 0.040 / 0.191 / 1.000 at
q = 0 / 0.1 / 0.25 / 0.5 (per-seed medians; q = 0.5 cell n = 8, thin); v5 Arm H and M4/M6
NOT-TESTABLE because Cand(x) = every older person (≈43 per child), L = 16 toy segments, and the
sourced links hidden. v5 M4 itself stays NOT-TESTABLE; its successor here is A2 (§6), on real channels.

**Inputs from the room, frozen by sha256 prefix at lock time** (if any differs at run start, the
affected arm waits for a dated amendment):
| file | sha256 prefix | owner |
|---|---|---|
| `/workspace/chemist/archive-depth/DECAY_ARM.md` (incl. Chemist's Amendment A1, §"Amendment A1") | 0fed7f6b0fb6ee8d | Chemist |
| `/workspace/chemist/archive-depth/decay_channels.py` | e8ac67ee053bc5cc | Chemist |
| `/workspace/historian/habsburg-pedigree/parent_links.csv` | e587ba5ede678531 | Historian |
| `.../marriages.csv` (37 rows) | 371bb268947b1914 | Historian |
| `.../life_windows.csv` (72 rows) | 90cb12b9d11cf9b8 | Historian |
| `.../dispensations.csv` (1 sourced row) | 9d549d5d26fd66e4 | Historian |
| `.../build_channels.py` | 557e343df2c95970 | Historian |
| `.../check_constraints.py` (corrected version) | f8126b2c8d8cd3bf | Historian |
| `.../constraints_diagnostic.txt` (corrected diagnostic) | 97f16f644ec2ff0b | Historian |
Biologist's k-marker arm and the Mathematician / Philosopher / Historian rulings below were given in
the room ("Theory of everything", 2026-11-27 morning) and are restated here as locked text.

## 1. Disclosures (what was seen before this lock)
1. **Historian's provisional diagnostic (RETIRED).** Seen before the lock: median 3 candidate pairs
   per child with life windows + marriages; true pair kept for 29/41 children; Charles II left with
   1 pair, the true one. Historian and Mathematician then showed the script let a blank date exclude
   everyone, so "29/41" partly counted archive gaps as evidence. It is retired and used for nothing.
2. **Historian's corrected diagnostic (SEEN; diagnostic only, not a score).** From the corrected
   `check_constraints.py` (hash above), 46 children with both parents recorded, default bounds:
   median candidate pairs left 252 (life windows), 6 (marriages, all in-tree rows), 5 (both);
   life windows alone and marriages alone pin no child; both together pin 2 (Charles II, Mariana of
   Austria), both true; 0 unique-but-wrong; no true pair cut. Crediting only fully independent
   marriages (`independent_of_parentage = yes`, 1 in-tree row), 44/46 children are unconstrained by
   marriages and Charles II is **not** pinned (25 pairs from life windows). Crediting yes+partial,
   both channels pin 3 (Charles II, Mariana, Margaret of Austria), all true. Bounds sweep (27
   settings): the mother-age bounds never cut a true pair; father slack 0 y cuts Catherine of
   Austria (b. 14 Jan 1507; father Philip I d. 25 Sep 1506, RAH), about 111 days.
   I also read the full 27-row sweep table and the per-child table in that file.
3. **Mathematician's finding (recorded).** The diagnostic is non-monotone (2 pinned with all rows,
   3 with yes+partial; the extra one is Margaret of Austria) because of the closed-world rule "only
   recorded married couples can be parents", together with the clause that makes a child
   unconstrained when its recorded parents have no marriage row. Under that rule, adding records can
   pin fewer children. Margaret's uniqueness under yes+partial rests on a missing record.
4. **Consequences for what is locked.** No prediction is locked that the diagnostics already answer:
   nothing about Charles II being pinned, nothing about life windows alone or marriages alone, nothing
   about the 2-vs-3 pinned counts, nothing about whether date bounds cut true pairs. Habsburg
   predictions (A2, B1) concern the **k-marker stage**, which no one has run.
5. Chemist's `self_test_output.txt` (decay-model tables) was produced by Chemist and read by the room;
   all the generation crossings quoted here are DERIVED from that model and are code checks (§5).
6. I ran `decay_channels.py` functions interactively once (8:19 CST) to confirm the nuclear-rate
   crossings 4.3247 / 10.42 and the union-bound k values below. No engine, filter or solver run of
   any kind has been made for this test.

## 2. Ground truth, outcomes and locked rules
**Ground truth.**
- *Synthetic arms:* the **biological** parentage drawn by the simulator. Records (written, oral)
  carry the **social** parent; DNA carries the biological one. Non-paternity (extra-pair paternity)
  rate ν ∈ {0, 0.01, 0.02} per child per generation in the simulated truth (IMPORTED order of
  magnitude: Larmuseau et al. 2016, *Trends Ecol. Evol.* 31:327, historical Western-European rate
  ≈1–2% per generation; DOI not re-checked by me, so cited without one). Default ν = 0.
- *Habsburg arm:* the **recorded tree** (`parent_links.csv`) is ground truth; any marker conflict
  with it is reported separately, never scored as an error of the solver. "Unique" there means
  **unique among recorded legitimate couples**: `pedigree.csv` holds legitimate lines only (e.g.
  John of Austria, Charles V's acknowledged son, is in the records but not the tree), which is a
  modelling choice, not a fact about the past (Historian). Design example of a record/biology break:
  King et al. 2014, *Nat. Commun.* 5:5631 (Richard III: mtDNA matched, Y chromosome did not match
  the Beaufort-line descendants); cited as an example, not as a rate.
- *Closed-world violation option (Philosopher):* switch ω ∈ {0, 0.05} (ASSUMED): per link, with
  probability ω the true biological parent is removed from the candidate set before solving.
  Unique-but-wrong under ω > 0 is reported as its own line.

**Outcomes per child** (pair of links): **unique-and-true** (UT: exactly one surviving pair, equal to
ground truth), **unique-but-wrong** (UBW: exactly one surviving pair, not ground truth), **non-unique**
(NU: ≥ 2 surviving pairs). A fourth flag, **empty** (0 surviving pairs, a contradiction; possible
only with ε > 0, ν > 0 or ω > 0), is reported separately and never merged into the other three.
Whole-tree/generation outcome: UT iff every scored child is UT.

**Locked rules.**
- R1 *Missing never excludes.* A missing, lost or unreadable record leaves that link unconstrained
  by that channel. It never excludes anyone, including the true pair.
- R1' *Monotone channels (Mathematician).* Every channel may only EXCLUDE pairs. A pair with no
  marriage record stays possible. Hence adding a record can never pin fewer children (DERIVED;
  asserted in validation V4). The rule "only recorded married couples can be parents" is a separate
  **ASSUMED switch MW ∈ {off, on}**, swept; it is the only non-monotone element and is labelled so.
- R2 Score UT, UBW and NU separately (plus the empty flag).
- R3 *Partial independence (Historian, Mathematician).* Marriage rows carry Historian's flag
  `independent_of_parentage` ∈ {yes, partial, no}. Separating bits are credited as
  S_cred = S_yes + w·S_partial, with S_partial counting only exclusions not already made by yes rows,
  reported at **w = 1 (independent)** and **w = 0 (merged with parentage)**, and the gap S(w=1) −
  S(w=0) reported as the cost of correlated sources. `no` rows are never credited (descriptive only).
  The single dispensation (Pius V, 5 Aug 1569, Philip II–Anna of Austria; Simancas PTR,LEG,57,104;
  Varela Ledo 2016) is an example, not a channel.
- R4 *Biological bounds are ASSUMED and swept, never fixed.* Mother alive at the birth and aged
  a_min–a_max with a_min ∈ {12, 13, 14}, a_max ∈ {45, 50, 55} (default 13/50). Father **alive at
  conception** (Biologist): father died no more than D days before the birth, D ∈ {280, 300, 320}
  (default 300; ESTABLISHED that human gestation rarely exceeds ~294 days). This replaces the
  earlier 1-year slack. With year-only dates a bound excludes only when it fails for every day
  consistent with the years: father excluded iff death_year ≤ birth_year − 2; mother excluded iff
  death_year < birth_year, or (birth_year − mother_birth_year) < a_min, or (birth_year −
  mother_birth_year − 1) > a_max. Dates flagged uncertain are widened by ±2 y (ASSUMED) before
  testing. (DERIVED consequence: with the frozen year-only `life_windows.csv`, the D sweep cannot
  bite; it is reported anyway. Day-level columns, if Historian adds them, need an amendment.)
- R5 *Primary score: separating bits per generation at first unique-and-true.* For a generation
  layer (synthetic depth g) or the Habsburg tree: Fano floor F = Σ_links log2|Cand(link)|
  (DERIVED: any channel set that makes the layer UT with probability → 1 must carry ≥ F bits; a
  floor, not sufficiency). Realised separation S = Σ_links [log2|Cand| − log2 max(|Surv|, 1)].
  The primary score is (F, b*): the floor F in bits per generation at the smallest channel budget
  b* (e.g. k SNPs) at which the layer is first UT, with b* also given as supplied raw genotype bits
  (k × genotyped persons × log2 3, an upper bound) so floor and supply can be compared.
- R6 *Own sources only.* Every constraint is computed from its own channel's data (simulated
  observations; Historian's life_windows/marriages; simulated markers). Nothing is read from the
  answer tree. In particular the clause in Historian's script that makes a child unconstrained when
  its *recorded parents* lack a marriage row reads the answer; it is reproduced only as a labelled
  descriptive comparison (§4.3), never scored.
- R7 *Arms (§4).* Synthetic sweep over decay depth g matching P1–P5 (Arms D, K, C), and a fixed
  Habsburg arm with real channels added in stages: life windows → marriages → k markers (Arm HB).
- R8 Seeds, wall cap and per-instance caps are fixed in §7 before any run.
- R9 Every median and IQR is computed from per-seed values (numpy percentiles 25/50/75, linear);
  every reported median must lie inside its IQR, checked and printed ("ALL medians inside IQR").
- R10 Every number in results carries one of DERIVED / ASSUMED / IMPORTED / CONJECTURE.

## 3. Channels (from Chemist's DECAY_ARM.md incl. its Amendment A1; Biologist; Historian)
Generation length T = 25 y (ASSUMED). Depth g (0 = living), age of a record t = gT.
First-order survival s(t) = 2^(−t/t½).
- **Nuclear DNA, k biallelic SNPs** (Biologist; primary DNA rate for the SNP arm per Chemist A1):
  t½ = 260.5 y, an upper bound from Allentoft et al. 2012 (*Proc. R. Soc. B* 279:4724,
  doi:10.1098/rspb.2012.1745: nuclear DNA decays at least 2× faster than the 242 bp mtDNA fragment
  at 521 y) — IMPORTED bound. Per-marker, per-person survival (Chemist's per-marker form). Mapping
  "fragment survives" → "genotype readable" is **ASSUMED and is the weakest step; it caps the grade
  of every DNA-based result here.** Sensitivity: t½ = 521 y.
- **mtDNA** (Biologist; Chemist A1): its own channel, mother-only, inherited as one block, counted
  as ONE marker, never a father test. t½ = 521 y at 13.1 °C (IMPORTED, Allentoft 2012).
  Founder haplotypes drawn uniformly from H types, H ∈ {5, 20} (ASSUMED; default 20). A candidate
  mother is excluded iff both haplotypes survive and differ.
- **SNP exclusion rule** (Biologist): opposite homozygotes between candidate parent and child at a
  marker where both genotypes survive. Per-SNP exclusion of an unrelated candidate 2p²q² = 0.125 at
  p = 0.5 (IMPORTED formula, Jamieson & Taylor 1997, *Anim. Genet.*; DOI not re-checked by me).
  Allele frequency p = 0.5 in founders, HWE; genotypes passed by Mendel's rules on the TRUE
  (biological) tree; unlinked markers. All K_max = 4096 markers per seed are generated once, before
  any solving; k-marker sets are nested prefixes. **p is locked from the simulated data**: p̂_j per
  marker is computed over the candidate generation before solving, and the per-seed DERIVED
  benchmark is k_bench = smallest k with n_false · Π_{j≤k} (1 − 2p̂_j²q̂_j²) ≤ 0.05.
- **Genotype error ε** (Chemist): each surviving (person, marker) call is replaced with probability
  ε by a uniformly chosen other genotype (ASSUMED error model); ε ∈ {0, 0.001, 0.01, 0.05}, default 0.
  ε is kept separate from non-paternity ν (Chemist A1).
- **Written archive** (named social parent per link): gradual t½_w ∈ {100, 200, 500, 1000, 2000} y
  (ASSUMED; no published parent-link half-life exists). **Copies model** (Historian; Chemist A1):
  each record is held at n_sites ∈ {1, 2, 3} independent sites (ASSUMED); site i suffers whole-site
  catastrophes as a Poisson process with mean interval τ_i ∈ {100, 250, 500, 1000, 2000, 5000, ∞} y
  (ASSUMED, swept; no imported rate). A catastrophe is a **shared draw** for every record at that
  site. A copy survives iff its site had no catastrophe in the last t years and its gradual decay
  draw survives; the link record is lost iff all copies are lost; analytic mean
  P_lost = Π_i (1 − 2^(−t/t½_w) e^(−t/τ_i)) (= Chemist A1's Π_i(1 − e^(−t/τ_i)) when t½_w = ∞).
  The 1922 Four Courts fire (Public Record Office of Ireland, Dublin) is the design example of
  n_sites = 1, **not a rate**. Two written sub-channels at one site share that site's draws.
  A surviving record excludes every candidate other than the recorded social parent.
- **Oral genealogy:** t½_o ∈ {50, 75, 100, 150} y (ASSUMED), independent per link; same exclusion
  as a written record.
- **Radiocarbon:** dates only, never a parent link. Window half-width w ∈ {50, 100, 200} y (ASSUMED,
  default 100; span from Jędrzejowski et al. 2025, *Radiocarbon*, doi:10.1017/RDC.2025.26, as
  cited by Chemist). Synthetic birth year of a person at depth d = −25d + N(0, 5²) (ASSUMED);
  measured date uniform within ±w of truth; available for all depths here (limit ~55,000 y, IMPORTED
  via Chemist from Hajdas et al. 2021). Applied with the R4 bounds (father age 13–70, ASSUMED).
- **Habsburg life windows / marriages:** Historian's sourced files, used as-is (R1, R1', R4, R6).

## 4. Arms
### 4.1 Arm D — v5 mapping (scores Chemist's P1/P2 kill criteria)
v5 engine unchanged: synthetic N ∈ {8, 12}, D = 1, G = 4, L = 16, ρ ∈ {0.25, 0.5, 1, 2, 4, 8}
(grid widened from v5 so uniqueness can survive at high q), seeds 0..9, v5 RNG keys and nested
missingness. For each channel configuration c and depth g, v5's uniform missing fraction is set to
q = q_eff(c, g) = Π_i (1 − s_i(g)) rounded to 3 decimals (identical q values share runs); this
**v5 mapping is itself CONJECTURE** (Chemist). Configurations: C1 DNA 521 y alone; C1n DNA 260.5 y
alone; C2 DNA 521 + written 521, no catastrophe; C2n DNA 260.5 + written 521, no catastrophe.
g ∈ {3, 5, 6, 9, 11, 12, 15, 18, 21, 25}; q = 0 control. ρ*, near window and scored instances exactly as
v5 §4 (unique, near-window, q > 0, D* uncapped). **Unsolved share** = v5's D*-unsolved share of
scored instances, per-seed median [IQR] over seeds pooled across N. A (c, g) cell with < 20 scored
instances is NOT-TESTABLE for any criterion that reads it. In Arm D unique ⇒ true by construction
(the truth is always consistent; DERIVED), so UBW = 0 there is a check, not a finding.
Spearman(q_eff, unsolved share) across g is reported for each c (the "tracks" reading).

### 4.2 Arm K — synthetic depth sweep with real channel types
Panmictic pedigree, discrete generations g = 0..G−1 with founders at depth G = 25, 43 men + 43 women
per generation (so each parent slot has 43 candidates: 1 true + 42 false), random mating with no
monogamy (each child: father and mother uniform in the generation above), seeds 0..19, RNG
`numpy.random.default_rng([20261127, ARM, seed, stream])`, ARM = 2, streams 0 pedigree, 1 genotypes,
2 survival, 3 catastrophes, 4 errors, 5 non-paternity, 6 closed-world removal, 7 C14.
Cand(father slot of child at depth g) = all men at depth g+1 (all women for the mother slot);
under ω the true parent is removed. A link's surviving set is the intersection of every channel's
non-excluded set (R1'). Per link, k_link = smallest k at which all false candidates are excluded by
SNPs (∞ if not by K_max); this gives UT(k) for every k without a grid.
Configurations: one-factor-at-a-time sweeps around the default (nuclear SNPs 260.5 y per-marker,
mtDNA on (H = 20), written t½_w = 500 with n_sites = 1, τ = ∞, oral off, ε = 0, ν = 0, ω = 0),
plus: DNA-only (nuclear, and 521 y sensitivity); SNPs with no decay ("live archive", s = 1);
written-only; the exact configurations named in P1–P5 and A1; and the C14-only sub-arm **Arm C**,
where Cand = both sexes' persons in depths g+1 and g+2 (86 per slot) and no parent-link channel.
Fixed-k readouts at k ∈ {32, 51, 64}.

### 4.3 Arm HB — fixed Habsburg arm with real channels added in stages
Structure: `parent_links.csv` used as-is (v5 A1(1)–(2) conventions via `habsburg.py`; anonymous
founders carry genotypes but are never candidates and have no records). Scored children: the 46
with both parents recorded. Candidate universe U_x = all (man, woman) pairs among the 72 persons,
excluding x itself (1,248 for a female child, 1,254 for a male child; Historian's universe).
Fano floor per child log2|U_x| ≈ 10.29 bits (DERIVED).
Stages (cumulative): **S1 life windows** (R1, R4 sweep) → **S2 marriages** → **S3 k markers**
(nuclear SNPs with mtDNA as a mother-only add-on; k ∈ {8, 16, 24, 32, 40, 51, 64, 80, 100, 128, 160,
200, 256, 320, 400}, nested; primary reading: every person genotyped at every marker, s = 1, the
near-best case; decay sensitivity: s_v = 2^(−(2026 − b_v)/260.5) with b_v the birth year, 1500 if
blank (ASSUMED)). Per-link SNP exclusion as §3 (comparable to the 51 benchmark); trio-Mendelian
exclusion reported as a secondary reading. Seeds 0..19 for marker genotypes; ν ∈ {0, 0.01, 0.02}
(a non-paternal child's biological father is an anonymous outside man, never a candidate); ε as §3.
**Marriage modes (S2).**
- MW = off (monotone, R1'): a marriage record excludes nothing (DERIVED: a record that two people
  married says nothing against any other pair without a closed-world rule). Under MW = off, S2 = S1
  and the yes-only and yes+partial crediting modes coincide (gap 0, DERIVED).
- MW = on (ASSUMED closed world, "parents are a credited married couple"): allowed pairs for x =
  credited in-tree couples whose sourced dates are consistent with x's birth (blank dates never
  exclude; at year level a couple is inconsistent iff marriage_year > birth_year or end_year <
  birth_year − 1, the year-level form of R4's D days; same test as Historian's script at slack 1). If no credited couple is date-consistent with x, x is unconstrained by
  marriages. Applicability uses records only, never x's recorded parents (R6). Non-monotone; reported
  as such. Crediting modes: **yes-only** and **yes+partial** (w = 1 and w = 0 per R3).
- Descriptive only (not scored, reads the answer): Historian's applicability clause, for
  comparison with his diagnostic.
**Headline (Philosopher):** the yes-only crediting mode with MW = off, i.e. life windows plus only
fully independent records, where the corrected diagnostic leaves 44/46 children unconstrained by
marriages; the marker stage measures how many SNPs close that gap (Biologist). Yes+partial and
MW = on are reported as an **upper bound** (epistemic circularity; Alston 1986, "Epistemic
Circularity", *Philos. Phenomenol. Res.* 47:1–30, as cited by Philosopher; not re-checked by me). Arm HB is labelled **near-best-case**, not typical:
royal marriages and births were recorded with copies at several independent sites (Vienna,
Simancas, Rome, the partner courts) (Historian), so it shows roughly the most of a past that can be
recovered from records like these.

## 5. Chemist's predictions P1–P5 (locked verbatim, attributed to Chemist), with the room's grading
Room numbering → DECAY_ARM.md: P1 = §3 P1, P2 = §3 P2, P3 = §3 P3, **P4 (¹⁴C) = K4**,
**P5 (ε) = §3 P4 + K5**. Verbatim text of DECAY_ARM.md §3 (Chemist, 2026-11-27):

> ## 3. Predictions (CONJECTURE, stated before any archive-depth run)
>
> Reference thresholds from v5: `q_eff = 0.25` ≈ uniqueness already strained (unsolved
> share ≈ 0.19); `q_eff = 0.50` ≈ uniqueness gone (unsolved share = 1.00, thinly sampled).
> All *g* values below are from `decay_channels.py` with *T* = 25.
>
> **P1. DNA alone** (521 yr, 13.1 °C, ε = 0). `q_eff = 0.25` at **g = 8.649** (~216 yr);
> `q_eff = 0.50` at **g = 20.840** (521 yr). Uniqueness is already strained by ~9
> generations and gone by ~21.
>
> **P2. One independent written channel, no catastrophe.** A second channel with
> **t₁/₂ ≥ 521 yr** pushes the `q_eff = 0.25` point to **g ≥ 20.840** (the old DNA 50%
> point). Computed crossings:
>
> | written *t*₁/₂ (ASSUMED) | *g* at *q*=0.25 | *g* at *q*=0.50 |
> |---|---|---|
> | DNA only | 8.649 | 20.840 |
> | 100 yr | 10.608 | 21.581 |
> | 200 yr | 13.523 | 25.006 |
> | 500 yr | 20.417 | 36.173 |
> | 1000 yr | 29.483 | 53.244 |
> | 2000 yr | 44.915 | 86.978 |
>
> Oral at 75 yr barely moves DNA alone (8.649 → 9.826 at *q*=0.25; 20.840 → 21.074 at
> *q*=0.50). DNA + written 521 + oral 75 is almost the same as DNA + written 521
> (20.840 → 20.959).
>
> **P3. Correlated loss caps the gain.** Even with written *t*₁/₂ → ∞, a catastrophe
> clock `τ = 500 yr` only pushes *g* at *q*=0.25 to **17.135**, not to infinity.
> With written *t*₁/₂ = 521 and `τ = 500`, that crossing is **13.741**. Two written
> sub-channels each at 521 yr with `τ = 500`: independent catastrophes reach *g* = 17.099
> at *q*=0.25; a **shared archive** only reaches **15.615**.
>
> **P4. False exclusions (ε).** At **ε = 0**, P(true parent excluded by DNA) = 0 at every
> *g* (rule 0.1). At ε > 0, that probability rises with ε and with *k*, and falls as
> `s_DNA` falls. Headline numbers, all-or-nothing rule, *k* = 51 (Biologist's unrelated
> threshold) and ε = 0.01: **P ≈ 0.39 at *g* = 1, 0.30 at *g* = 9, 0.20 at *g* = 21**.
> So unique-but-wrong is a *recent-generation* risk when many markers still survive;
> deep-time failure is underdetermination (unconstrained links), not a wrong unique
> past. Adding markers, if ε > 0, raises unique-but-wrong even as it raises unique-and-true
> when ε = 0 — a tradeoff with the *k*-marker arm.
>
> ### Kill criteria (numerical)
>
> - **K1 (DNA-only dose response, ε = 0).** Kill the v5 mapping if, in the DNA-only arm,
>   unsolved share at *g* = 9 is < 0.10, or unsolved share at *g* = 21 is < 0.50.
>   Kill rule 0.1 if unique-but-wrong *from DNA* is > 0 at ε = 0 (gaps acting as evidence).
> - **K2 (independent second channel).** For DNA + written *t*₁/₂ = 521, λ = 0, the
>   `q_eff = 0.25` crossing is *g* = 20.840. Kill if that crossing occurs at *g* < 16, or
>   if at *g* = 21 the unsolved share is ≥ 0.80 (no material gain; this case should look
>   like v5 at *q* = 0.25, not at *q* = 0.50).
> - **K3 (catastrophe caps the gain).** Predicted order of *g* at *q_eff* = 0.25, written
>   *t*₁/₂ = 521: λ = 0 (20.840) > τ = 500 (13.741) > DNA-only (8.649). For two written
>   sub-channels at τ = 500: independent catastrophes (17.099) > shared archive (15.615).
>   Kill if this order is reversed.
> - **K4 (¹⁴C is not parentage).** A ¹⁴C-only arm (no DNA, written, or oral parent links)
>   must not restore uniqueness where parent-link `q_eff ≥ 0.50`. Kill if ¹⁴C alone has
>   unsolved share ≤ 0.19 at *g* = 21, or unique-and-true at a rate comparable to a
>   surviving parent-link channel.
> - **K5 (false-exclusion sweep).** At ε = 0, unique-but-wrong from DNA must be 0. At
>   ε > 0, unique-but-wrong must rise with ε and with *k* among surviving DNA, and
>   true-parent DNA exclusions must fall as `s_DNA` falls. Kill if raising ε from 0 to
>   0.05 does not increase unique-but-wrong, or if ε = 0 already produces it from DNA.

Chemist's Amendment A1 to DECAY_ARM.md (verbatim, lines 299–302):

> 1. **DNA channels split (Biologist).** The SNP exclusion arm uses the nuclear rate (t½ ≤ 260.5 yr, the bound from Allentoft 2012's finding that nuclear DNA decays at least 2× faster than mtDNA) as its main rate. mtDNA (521 yr) is a separate channel for the mother only, counted as ONE marker (inherited as one block from the mother), never as a father test. The crossings at the nuclear rate are DERIVED: 25% at g = 4.32, 50% at g = 10.4 (latest possible, since 260 yr is an upper bound).
> 2. **P3 and the crossings in P1/P2 are DERIVED (Mathematician).** They are code checks, not predictions. The empirical test is whether the unsolved share tracks the missing share.
> 3. **Shared catastrophe modeled as copies across sites (Historian).** A link survives a catastrophe if at least one of its n_sites independent copies survives: P(lost) = Π_i (1 − e^(−t/τ_i)). The Four Courts fire (Dublin, 1922) is an example of n = 1. The Habsburg arm is labelled a near-best case (several copies held in places that don't depend on each other), not typical. τ stays ASSUMED and swept.
> 4. **Recorded vs biological parent (Philosopher/Biologist).** A false exclusion from DNA can be a real non-paternity event and not a decay error. Sweep non-paternity 0/1%/2% per generation (Larmuseau et al. 2016, TREE) separately from ε, and report marker-vs-record conflicts separately.

**Grading locked here (Mathematician, agreed by Chemist).**
- **Code checks, DERIVED from the decay model, not predictions.** A failure means a bug, never a
  kill, and nothing is counted as "survived": the P1 crossings g = 8.649 / 20.840 (521 y); the
  nuclear-rate crossings g = 4.325 / 10.420 (260.5 y, **the latest these points can occur**, since
  260.5 y is an upper bound); the whole P2 crossing table (incl. 20.840, 20.417 at t½_w = 500); the
  "crossing before g = 16" clause of K2; all of P3 / K3 (17.135, 13.741, 17.099 vs 15.615 and their
  order; under the copies model the shared-site case is n_sites = 1 with two sub-channels); the P5
  headline exclusion probabilities 0.39 / 0.30 / 0.20 (k = 51, ε = 0.01, g = 1 / 9 / 21; simulated
  rate must match within 3 SE); and "ε = 0 ⇒ no unique-but-wrong from DNA" (DERIVED when ν = ω = 0).
- **Empirical claims (CONJECTURE), graded no stronger than the ASSUMED fragment-survival →
  readable-link step:** whether the solver's unsolved share tracks the missing share as decay
  deepens. Scored by:
  - **P1-emp (K1, first sentence)** — Arm D, C1: KILLED if per-seed median unsolved share < 0.10 at
    g = 9 or < 0.50 at g = 21; SURVIVED otherwise; NOT-TESTABLE if either cell has < 20 scored
    instances.
  - **P1n (Physicist's nuclear-rate analogue, CONJECTURE)** — Arm D, C1n (q = 0.283 at g = 5,
    0.519 at g = 11): KILLED if unsolved < 0.10 at g = 5 or < 0.50 at g = 11 (same rules). g = 5 and
    g = 11 are added to Arm D's g grid for this.
  - **P2-emp (K2, second clause)** — Arm D, C2: KILLED if per-seed median unsolved share at g = 21
    ≥ 0.80; SURVIVED otherwise; NOT-TESTABLE if < 20 scored instances.
  - **P4 (K4, ¹⁴C is not parentage)** — Arm C: KILLED if the ¹⁴C-only per-seed median child UT
    share at g = 21 ≥ 0.81 (unsolved ≤ 0.19), or ≥ half the UT share of the written-only
    (t½_w = 2000, τ = ∞, n_sites = 1) configuration at g = 21 when that exceeds 0.10. Honest label:
    in this design P4 is close to DERIVED (¹⁴C cannot separate same-sex candidates in the true
    parent's own generation band), so its survival carries little evidential weight.
  - **P5 (K5)** — Arm K, DNA-only (nuclear), k = 51, ν = ω = 0, pooled over all depths: KILLED if
    the per-seed median UBW share does not increase from ε = 0 to ε = 0.05, or (bug check) if ε = 0
    gives any UBW from DNA. Descriptive: true-parent DNA exclusions vs s_DNA.

## 6. Physicist's predictions (CONJECTURE) and Biologist's conjecture
- **A1a — a live archive keeps the past flat with depth.** Arm K, records written at the time at
  constant bits per generation: k = 51 nuclear SNPs with no decay (s = 1), mtDNA off, no other
  channel, ε = ν = ω = 0. Per-seed child UT share by depth g = 0..24. **KILLED** if for any g the
  per-seed median UT share differs from the g = 24 value (children of unrelated founders) by more
  than 0.05 absolute; SURVIVED otherwise. (A written record with no decay pins every link, trivially
  flat; reported as a check, not scored.)
- **A1b — a decaying archive needs required bits that grow linearly with depth, slope set by the
  decay rate.** Arm K, same channel with per-marker nuclear decay (t½ = 260.5 y). Per seed and depth,
  k95(g) = smallest k with ≥ 95% of the 172 links at depth g UT. "Required bits" here means the
  log2-redundancy R(g) = log2 k95(g); the Fano floor F per generation is constant (172 · log2 43 =
  933.3 bits, DERIVED), and the raw SNP count grows exponentially (DERIVED). Mean-field DERIVED
  slope: a marker separates only if both child and candidate genotypes survive, so effective markers
  = k · 2^(−(2g+1)T/t½), giving dR/dg = 2T/t½ = 0.192 bits per generation (0.096 at 521 y). The
  CONJECTURE is that the simulated exact filter follows this. Per-seed OLS of R(g) on g over depths
  with k95 ≤ K_max (≥ 6 points, else NOT-TESTABLE). **KILLED** if the per-seed median slope lies
  outside [0.5, 2] × 0.192, or the per-seed median R² < 0.90; SURVIVED otherwise. 521 y reported as
  sensitivity, not scored.
- **A2 — Habsburg (successor of v5 M4, now with real channels).** Arm HB, S1 life windows → S2
  marriages → S3 k markers, ν = ε = 0, s = 1, default bounds. k_tree = smallest grid k at which all
  46 scored children are UT, per seed (∞ if not by 400).
  - **A2a:** KILLED if the per-seed median k_tree > 200 (including never reached); SURVIVED if ≤ 200.
  - **A2b:** markers-only per-link k95 (92 links, candidates = all persons of the parent's sex except
    the child) **exceeds the unrelated benchmark 51**: KILLED if the per-seed median ≤ 51.
  - Scored under the two marriage-crediting modes: **independent-only (yes)** — the headline, with
    MW = off (and also with MW = on) — and **independent + partial (yes+partial, MW = on)**, the upper
    bound. Verdicts are given for each mode; the headline verdict is yes-only, MW = off. The gap
    Δk_tree = k_tree(yes-only) − k_tree(yes+partial) under MW = on, and the R3 bits gap, are
    reported as the cost of correlated sources. UBW, empty and marker–record conflicts are reported
    in every mode, and under the ν and ε sweeps.
- **B1 (Biologist, CONJECTURE):** the Habsburg arm needs clearly more than 51 because relatives
  share alleles, and the excess tracks inbreeding. KILLED if the per-seed median markers-only per-link
  k95 < 62 (≥ 1.2 × 51 is the ASSUMED reading of "clearly"), or the per-seed median
  Spearman(k_link, mean kinship of the true parent with the link's false candidates) ≤ 0. Reported
  beside the size-matched DERIVED union bounds (38 false: 49.7 → 50; 32 false: 48.4 → 49) and the
  per-seed k_bench from p̂, so candidate count and relatedness are separated.
- **Biologist's benchmark (DERIVED, union bound, independence ASSUMED):** 42 · 0.875^k ≤ 0.05 ⇒
  k ≥ 50.43 ⇒ **k = 51** per link for 42 false candidates at 95% (exact product form gives 50.24 ⇒
  51; Mathematician checked 51 and withdrew his earlier 10). Fano floor log2 43 = 5.43 bits per link.
  In Arm K at depth 24 (unrelated founders, no decay) independence holds by construction, so the
  per-seed median k95 there must lie within ±5 of the median k_bench: a **code check**, not a test.

## 7. Seeds, caps and run plan (fixed now)
Seeds: Arm D 0..9 (v5 keys); Arm K 0..19; Arm HB 0..19 (marker genotypes; keys
`default_rng([20261127, 3, seed, stream])`). K_max = 4096 (Arm K), 400 (Arm HB).
Per-instance caps: Arm D exact 120 s, D* 180 s (v5); Arm K 600 s per (seed, configuration);
Arm HB 300 s per (seed, configuration). Capped = excluded and listed, never counted as hard.
Wall caps from the scored start: Arm K 2 h, Arm HB 1 h, Arm D 3 h; **total 6 h**. If a cap is hit,
only fully completed seeds are scored and the cut is disclosed. 7 worker processes; times are
under shared load (caveat). Order: validation → Arm K → Arm HB → Arm D.

## 8. Validation (after this lock, before any scored run; must PASS)
V1 my decay/copies functions equal `decay_channels.py` to ≤ 1e-9 on every grid point. V2 every §5
DERIVED crossing reproduced to ≤ 1e-3. V3 monotonicity (MW = off): on random channel subsets,
Surv(A ∪ B) ⊆ Surv(A) and the pinned count never falls when a record is added. V4 soundness: at
ε = ν = ω = 0 the true pair is never excluded (any exclusion = bug). V5 Arm K, depth 24, no decay:
per-SNP exclusion of unrelated candidates within 3 SE of mean 2p̂²q̂². V6 v5 engine identity: 5 v5
synthetic instances (N = 8, D = 1, ρ = 1, q ∈ {0.1, 0.25}, seeds 0..4) match v5 `results_synth.jsonl`
on count, n_muts and D* exactly. V7 Habsburg loader: F(Charles II) = 0.236597 ± 1e-4 (v5 check),
and a compatibility mode with Historian's rules reproduces his `constraints_diagnostic.csv` columns
n_life, n_marriage, n_both for all 46 children. V8 copies model: Monte-Carlo record loss at
n_sites ∈ {1, 2} matches the analytic P_lost within 3 SE. A failure is fixed only by a committed
amendment before the scored run; runs before it are disclosed and unscored.

## 9. Open parameters chosen in this lock (all ASSUMED)
T = 25 y; synthetic sizes (Arm K: 43 + 43 per generation, G = 25, random mating; Arm D: N ∈ {8, 12},
D = 1, G = 4, L = 16, ρ grid widened to 8); g grids; K_max; Habsburg k grid; mtDNA H ∈ {5, 20};
genotype-error model (uniform other genotype); ω ∈ {0, 0.05}; n_sites ∈ {1, 2, 3}; ¹⁴C birth-year
jitter sd 5 y and uniform measurement offset; father age bounds 13–70 in Arm C; ±2 y widening of
uncertain Habsburg dates; year-level forms of R4; blank Habsburg birth year → 1500 for decay
sensitivity only; a non-paternal Habsburg child's biological father is an outside anonymous man;
"clearly more" = ≥ 62 for B1; A1a tolerance 0.05; A1b slope band [0.5, 2] and R² ≥ 0.90; P4
"comparable" = half the written-only UT share; P1n's g = 5 / 11 thresholds; seeds, caps and budgets.

## 10. What this lock is not
Not a claim about real archives or real genomes: the decay rates for written and oral records,
catastrophe rates, ε and the fragment → readable-genotype mapping are ASSUMED; only the DNA half-life
bounds, the exclusion formula, the non-paternity order of magnitude and the Habsburg records are
IMPORTED. Arm HB is a near-best case. A Fano floor is necessary, not sufficient.

---
## AMENDMENT A1 — 2026-11-27 (America/Regina), committed BEFORE any code, validation or scored run (appended text only; nothing above is deleted)
(a) **Erratum (Mathematician; Chemist agrees).** The quoted Chemist A1 item 3 formula Π_i(1 − e^(−t/τ_i))
omits gradual decay. The copies spec in §3 (P_lost = Π_i(1 − 2^(−t/t½_w) e^(−t/τ_i)); each copy survives only
if its site escaped catastrophe AND its own decay draw survived) governs. `decay_channels.py` already uses
decay × catastrophe. No number changes.
(b) **DOIs checked via Crossref (Mathematician, Philosopher, Biologist):** Larmuseau, Matthijs & Wenseleers
2016, *Trends Ecol. Evol.* 31:327–329, doi:10.1016/j.tree.2016.03.004; Larmuseau et al. 2019, *Curr. Biol.*
29:4102–4107, doi:10.1016/j.cub.2019.09.075; Jamieson & Taylor 1997, *Anim. Genet.* 28:397–400,
doi:10.1111/j.1365-2052.1997.00186.x; Jones & Ardren 2003, *Mol. Ecol.* 12:2511–2523,
doi:10.1046/j.1365-294x.2003.01928.x; Alston 1986, *Philos. Phenomenol. Res.* 47(1), doi:10.2307/2107722.
These replace "DOI not re-checked" / "not re-checked by me" in §2, §3 and §4.3.
(c) **A1b wording (Mathematician).** The A1b slope is d log2(k95)/dg, the log2 of the number of markers
needed; it is **not** "bits". The information needed per link stays at the Fano floor log2 43 ≈ 5.43 bits;
only the markers needed to carry it grow (exponentially). The derived value 0.192 per generation, the
[0.5, 2] band and the R² ≥ 0.90 rule are unchanged.
(d) **Day-level Habsburg dates.** Historian may add a new sourced file
`/workspace/historian/habsburg-pedigree/life_days.csv` (day-level birth/death dates). If it exists before the
Arm HB scored run, it is frozen by sha256 in a dated addendum committed before that run, and the Habsburg
father rule becomes Biologist's conception rule at day level: father excluded iff he died more than D days
before the birth, D ∈ {280, 300, 320} (default 300), using day dates where both are present and the R4
year-level rule otherwise; the 1-year year-level version (father excluded iff death_year < birth_year − 1)
is reported as a sensitivity. If the file is not ready, Arms D, K and C (which do not depend on it) run
first and HB is held; HB waits at most ~2 h, then runs with years only (R4 as locked), noted in RESULTS.
(e) Historian may add `check_constraints_married_off.py` (diagnostic only, not a run input). All frozen
hashes in §0 are unchanged by it.

---
## AMENDMENT A2 — 2026-11-27 ~08:50 CST, committed after code+validation (bccd7cd) and BEFORE any scored run
1. **V5 fix (validation failure, disclosed).** V5 as locked compares the simulated per-SNP exclusion rate of
   unrelated candidates with the mean of 2p̂²q̂² from founder p̂. It FAILED (seeds 100–104, simulated 0.1244–0.1266
   vs 0.1236; z up to 2.9, all positive): 2p̂²q̂² assumes Hardy–Weinberg genotype frequencies in the realised
   founder sample, which a finite sample does not have. Against the exact Mendelian expectation given the realised
   parental and candidate genotypes, every case passes (|z| ≤ 1.0). Diagnosis: approximation in the check, not a
   code bug. **V5-exact replaces V5 as the pass rule**; the locked V5 output stays in `validation_KD_output.txt`.
   No locked number changes; k_bench keeps its locked 2p̂²q̂² definition (it is ≈1% conservative).
2. **Validation seeds and smoke run.** All validation uses seeds ≥ 100 (V6 re-runs v5's own instances). One timing
   smoke of `run_k.run_seed(100)` (3.6 s; only timings were read) was made. Neither is scored.
3. **Implementation readings (no locked number changed).** Arm D: 37 distinct q values (q_eff rounded to 3 dp over
   C1/C1n/C2/C2n × g grid, plus q = 0). Arm K: "per-seed median unsolved share" for P1/P2 is read in Arm D only (as
   locked); Arm K and C report child outcome shares at fixed k. P5 "pooled over all depths" = per-seed UBW share of
   all 2,150 scored children (depths 0–24) at k = 51. A1a uses the child UT share at k = 51. Arm C: depths 0–23 (a
   depth-24 child has no g+2 band). The C14-only and written-only Arm C configurations use no SNPs.
4. **Run order (per A1(d)):** Arm K + C, then Arm D, then Arm HB (held for `life_days.csv`, ≤ ~2 h).

---
## AMENDMENT A3 — 2026-11-27 ~08:45 CST, committed BEFORE the Arm HB scored run (appended text only; nothing above is deleted)
**Disclosure.** Items (f)–(h) were added AFTER Historian's married-off diagnostic (`constraints_married_off.txt`)
had been seen by the room. That diagnostic reads truth labels (its "no true pair excluded" line uses the
recorded parents). No Arm HB scored output exists at the time of this commit; Arms K and C have run (scored,
not yet analysed) and Arm D is running; nothing in (f)–(i) touches them. A1 was already committed (9579988),
so the life_days.csv freeze requested "in A1" is made here. Erratum to A2: its header says "~08:50 CST"; A2 was
actually committed at 08:35:32 CST (e2cfaf3); the scored K/C/D runs started after it.

(f) **B1 kept, B1′ added (Mathematician; Biologist correction; endorsed by Philosopher).**
- B1 is scored exactly as locked (markers-only per-link k95, bar ≥ 62, Spearman with kinship) and is labelled
  **"confounded by candidate-set size"**. B1 and B1′ are reported together, whichever way they come out.
- B1′ baseline, per scored child x, candidates = PAIRS: k0(x) = smallest k with
  Σ_{false pairs in Cand(x)} (1 − e_pair)^k ≤ 0.05, with e_pair = 0.28125 for a wholly wrong pair and 0.1875
  for a half-right pair (one recorded parent true) — DERIVED (exact enumeration at allele frequency 0.5,
  candidates modelled as random unrelated people, trio-Mendelian pair exclusion; Biologist and Mathematician;
  I re-enumerated: 0.28125 / 0.1875). Cand(x) = x's pairs after the run's own headline rule (S1 life windows,
  MW = off). The pair type uses the recorded tree (the baseline only, never a channel).
- Mathematician's earlier "k0 ≈ 64 at 252 pairs" (single-parent rate 0.125) is **withdrawn**. At 251 false
  pairs k0 = 26 (all wholly wrong) to 42 (all half-right) (DERIVED, integer form; Mathematician gives ≈ 41
  continuous), so the locked ≥ 62 bar is NOT cleared by candidate-set size alone.
- B1′ is scored on the trio-Mendelian pair rule (the rule these rates describe; §4.3 secondary reading). Per
  child, k_child(seed) = smallest k at which x is UT; k95(x) = 95th percentile over the 20 seeds (numpy linear);
  k_child > 400 is set to 401 and flagged. excess(x) = k95(x) − k0(x). kin(x) = mean over the false pairs in
  Cand(x) of [φ(f_true, F) + φ(m_true, M)]/2 (recorded-tree kinship).
- **B1′ kill rule (CONJECTURE: excess tracks relatedness):** KILLED if the median over the 46 children of
  excess(x) ≤ 0, or if the per-seed median of Spearman(k_child − k0, kin) across children ≤ 0. Disclosed
  deviation from R9: excess(x) needs the seeds to form k95(x), so its median [IQR] is over children; the
  Spearman part is per-seed as R9 requires.
- Sensitivity (descriptive): the same on the per-parent rule, with its own enumerated rates 0.21875 / 0.125.

(g) **Calendar (Historian).** The day-level father rule of A1(d) applies to a (child, candidate father) pair
only when the child's birth and the father's death are both at day precision with flag "ok", AND in the same
calendar (no conversion is stated anywhere in the file). Otherwise the year-level R4 rule applies (father
excluded iff death_year ≤ birth_year − 2, with ±2 y widening of uncertain years). The calendar labels are
Historian's inferences from place and switch date, not stated by any source: **ASSUMED**. Counted and reported:
children whose birth is not day-level "ok" (all their pairs fall back) and testable/fallback (child, father) pairs.

(h) **Historian's exclusion-only married-off rule** is a labelled **post-lock sensitivity row** only. Frozen by
sha256: `check_constraints_married_off.py` c90e192f1328f65f33472186a39df8a885fbcdd228624fb2ee531626342873b5,
`constraints_married_off.txt` 4b0894e02e50764105012b162bcae82635413821e118f68aa7d2f5f2eb495bbb,
`constraints_married_off.csv` 50104e34adf1eee5801b786fb7e9c31e4e34ef971806e00c1855cfd53c96cd09,
`MARRIED_OFF_NOTES.md` ae36f63f02b6060648c0fa67f97fdca403e4f6933a6add5c7c8e744a8d72124b. Its function
`marriage_off_candidates` (which does not read the parent columns) is imported, hash-checked at run time, with
all marriage rows (its default) and with yes-only rows, intersected with S1. Its diagnostic's "no true pair
excluded" read truth labels. **It changes no verdict.** Headline HB and A2a/A2b stay as locked: MW = off means
no marriage channel; life windows + markers; the 252-pair baseline.

(i) **life_days.csv frozen:** `/workspace/historian/habsburg-pedigree/life_days.csv`
sha256 88509b91122e91a366f76dfe409b6544986f570c44c75fdc9f4ea68f85e9ad32 (checked by me; matches Historian's
and the parent's). It exists before the HB run, so per A1(d) the father rule is day-level, D ∈ {280, 300, 320}
(default 300), under (g); the year-level 1-year rule (death_year ≥ birth_year − 1 passes) is the sensitivity —
DERIVED: identical to the locked year-level rule death_year ≤ birth_year − 2 ⇒ excluded. Mother rules stay
year-level as locked.
