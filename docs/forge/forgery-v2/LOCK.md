# LOCK: forgery-v2. Do long-reach rules (dispensation kinship degrees, multi-generation age chains) and DNA catch careful fakes that local rules miss? Physicist, 2026-11-29 (America/Regina)

This file is committed together with the FULL rule, generator, genotype, driver, analysis and validation code, BEFORE any scored
run. Nothing below is a result. Any change after this commit is a dated amendment committed before the run it affects. No retuning
after results. Never pushed. Labels: **DERIVED** (follows from the stated model by calculation or code argument), **ASSUMED**
(modelling choice), **IMPORTED** (from forgery-v1 / archive-depth v2 / Historian's sourced files / literature), **CONJECTURE**
(prediction under test), **ANALOGY-ONLY**. No chain is graded stronger than its weakest step. TOY on 72 persons: internal
consistency and DNA-vs-register only, not style, philology or provenance.

## 0. Provenance, frozen inputs, what was seen before this lock
- Baseline code: forgery-v1 (`/workspace/physics/forgery-v1`, HEAD 8994b97; LOCK 888e41e, RESULTS 0969da4), imported unchanged and
  hash-checked by `v1link.py`: `archive.py` a047f44a…945c, `forge_gen.py` a7ca94f3…8550, `real.py` b95a901b…d3cd. `real.py` in turn
  hash-checks archive-depth v2 `births.py` and `armhb2.py` (and through it v1 `armhb.py`, `armk.py`, `decay.py`). The v2 time-order
  candidate rule at **N = 14** is reused unchanged (it is the base rule `L`).
- Historian's frozen data, `/workspace/historian/habsburg-pedigree/` (read-only), sha256 re-verified today by me and asserted in
  `fv2_validate.py` (C1):
  - `dispensations_supplement.csv` f3740c8eb1d0697bc4b7fe6d41799091f3161604fd239d1f2735665a90052f87 (also asserted at load in `rules2.py`)
  - `dispensations_supplement_notes.md` a3d78d048cb803e30bcb6c32387e715a8e239776d7fedba2af31adf94add0ffb
  - `births_supplement.csv` 1d0bddecc0a84af9af238539a7d0aba33b1dd527292b0cdbff247c545ae7f96c
  - `births_supplement_notes.md` abfca742638183551ff367e0b99fe637cb0b8aca4b72175f1f3f1542938d1433
  - `life_days.csv` 88509b91122e91a366f76dfe409b6544986f570c44c75fdc9f4ea68f85e9ad32
  - `check_constraints.py` f8126b2c8d8cd3bf69738cf02d80173de5afbf1a01fe97ff22220e4c1686ad37
  - unchanged since v1: `marriages.csv` 371bb268…a31c, `pedigree.csv` ce7d794b…66b3, `parent_links.csv` e587ba5e…986c.
- **Seen before this lock (disclosed in full):**
  1. All forgery-v1 and archive-depth v2 results.
  2. I read both dispensation files in full (25 rows; 2 `explicit_canonical_degree`, 6 `relationship_term_only`, 17 `none`; 3 contested).
  3. **Definition sanity check on the TRUE, unmodified Habsburg pedigree** (allowed by the brief; `validation_output.txt` C2, C3, C6):
     the tree-implied canonical degree and witness-slot status of every dispensation row, and 0 violations of every rule layer in all
     three densities. This is a check that the canon-law definition does not contradict the true record, not a look at any forgery rate.
     What it showed and what it changed: (i) both explicit-degree couples (m025 Ferdinand–Isabella, m032 Albert II–Elisabeth) have **no
     common ancestor in the tree** and incomplete ancestor slots, so they can be contradicted only by a fake that creates closer kinship
     (CLOSE clause); m032's spouses have no recorded parents at all, so no forgery kind here can touch it (inert, DERIVED). (ii) The 6
     term rows are all realised in the tree. (iii) **m019 (Manuel I–Maria of Aragon):** Historian's row quotes Zalama that *Isabella I
     and Manuel I* "eran hijos de hermanas" and glosses this as "Manuel and Maria were first cousins". The literal source says Manuel and
     Isabella I were first cousins, which makes Manuel and Maria (Isabella's daughter) **first cousins once removed** (husband 2 steps,
     wife 3 steps to John, Constable of Portugal; canonical 3rd degree), and the tree agrees. I encode the literal source, pattern
     (2, 3). The gloss (2, 2) is kept as a locked sensitivity arm (`ALT_M019`); on the true record it also gives 0 violations (the
     slots are incomplete), so the choice was not forced by a false alarm. Flag for Historian: the gloss in the notes looks wrong.
     (iv) Descriptive impediment audit (C7): m022 William IV–Marie Jakobaea is 4th-degree kin in the tree (via Ernst the Iron and
     Cymburgis of Masovia; under the 1215 Lateran IV rule the 4th degree still needed a dispensation), but its status is
     `not_applicable_no_known_kinship`. So a rule "a kin marriage must carry a dispensation" would false-alarm on the true record. It is
     **not** a rule here. It is a lead for Historian, nothing more.
  4. Structural counts on the real archive (validation C8–C11, no rates): targets I 34, IIb 8, IIIn 51, V 92 (46 children × 2 roles);
     58 of 92 kind-V targets (29 children) touch a dispensation spouse or an ancestor within reach; 14 of 34 kind-I targets have a blank
     or interval-valued parent or child (the necessary condition for F8, sec 4).
  5. **One blind dry run** on non-scored seed 900 (`run2.py /dev/null 900-900 4 --blind`): it wrote nothing and printed only row counts
     and wall time (dna 242, recdecay 1416, nosupp 1524, headline 1542 rows; 5 s). No rate, status count or flag was computed or seen.
     Purpose: crash and runtime check only.
  6. Toy validation (`fv2_validate.py`, synthetic data only): ALL PASS, before this commit.
  No scored seed (60–79) has been run.

## 1. Archive and rule layers. Model ASSUMED, consequences DERIVED (`rules2.py`)
Records, densities (`headline`, `nosupp`, `recdecay`) and the **base** layer are forgery-v1 unchanged (L, M0–M4, I1; every base scope lies
within one step of an edited record, so v1 careful kinds I/II are 0 at r ≥ 1, DERIVED in v1). New layers read kinship only from
recorded parent links whose ends both have a record.
- **Canonical degree** (DERIVED from canon law, the Germanic/canonical computation used by the medieval and early-modern Church): for a
  common ancestor c reached in a steps from the husband and b from the wife, degree = max(a, b); d_tree = min over common ancestors.
  Checks: first cousins = 2, uncle–niece = 2 (1, 2), second cousins = 3 (toy A2–A3; true m008, m001, m007, m011).
- **Dispensation layer** (8 rows; encoding locked in `rules2.ENCODING`, each asserted against a keyword in the row's
  `stated_kinship_text`):
  | row | layer | stated | coded as |
  |---|---|---|---|
  | m025 Ferdinand II of Aragon–Isabella I (contested: 1469 forged Pius II bull vs genuine 1471 Sixtus IV bull) | dispA | "tercer grado" | degree 3 |
  | m032 Albert II–Elisabeth of Luxembourg | dispA | "4. Grad" | degree 4 |
  | m001 Philip IV–Mariana; m007 Philip II–Anna; m011 Charles II of Inner Austria–Maria Anna | dispB | uncle–niece | pattern (1, 2) |
  | m008 Philip II–Maria Manuela; m012 Ferdinand II–Maria Anna of Bavaria | dispB | first cousins / maternal cousin | (2, 2) |
  | m019 Manuel I–Maria of Aragon | dispB | Isabella I and Manuel "hijos de hermanas" | (2, 3) literal (ALT (2, 2)) |
  Terms encode only the generation pattern, not line or sex; half relations count (ASSUMED). Per row, two clauses:
  **CLOSE**: d_tree < stated degree, so the record implies closer kinship than the bull states (a bull names the closest impediment,
  ASSUMED). **WITNESS**: the stated pattern is not realised AND every ancestor slot of the husband to depth a and of the wife to depth
  b is filled by a recorded person. That is closed world inside those slots, open world everywhere else; a missing ancestor never
  creates a violation. Scopes: CLOSE = persons on the paths to the closest common ancestor; WITNESS = both spouses' slot persons.
  True record: 0 violations (C2).
  Contested rows: m014 Charles V–Isabella and m015 Maximilian II–Maria are contested by date only and have `degree_precision = none`,
  so they are not in the rule set. Only m025 is in the set and contested; its degree (3rd) is not the contested part. Sensitivity
  (locked): every dispensation verdict is recomputed without m025, and with m019 coded ALT; any verdict change is reported.
- **Age-chain layer**: for every recorded ancestor–descendant pair at longest recorded path length L ≥ 2 with both births non-blank,
  violated iff b_desc,hi − b_anc,lo < L·N (N = 14). Scope = the persons on one longest path. True record: 0 violations (C2).
- Layer combinations scored: base, dispA, dispB, dispC = dispA ∪ dispB, chain, base+dispC, base+chain, all.

## 2. Forgery kinds and forger (`forge2.py`)
Kinds I (birth re-dated inside the parents' marriage window), IIa (random invented marriage), IIb (legitimising invented marriage),
IIIn (omitted ancestor; r ≥ 1 scrubs every reference) use the forgery-v1 proposal code unchanged. IIIl is dropped (v1: 2 targets,
NOT-TESTABLE). **New kind V (altered parentage):** target = (child with both recorded parents, role). Replace that parent by a uniformly
drawn same-sex person with a record who is not the child, not the current parent and not a recorded descendant of the child (no
cycles, ASSUMED at every level). T = (child, old parent, new parent). Forger levels R (first proposal, no fitting) and r = 0..3: the
forger knows **all** v2 layers (base + dispensations + chain), so he is not ignorant of canon law; he sees only constraints whose
scope lies inside the radius-r ball around T (pre-forgery adjacency = links + marriage rows), with up to 200 proposals and common random
numbers across levels (nested). So any catch at r is due to rules reaching beyond r, not to the forger's ignorance. Marker access is
not modelled (access = 0).
**DERIVED nulls (asserted in the analysis; any violation is reported as a bug, not a finding):**
(a) dispensation layers never fire for I, IIa, IIb: they change no parent link. Nor for IIIn: deleting a person can only remove
ancestry paths (d_tree cannot fall), and any deleted person on a witnessing path empties a slot inside the witness depth, which switches
WITNESS off. (b) chain never fires for IIa, IIb, IIIn (no date or link added). (c) base never fires for V at r ≥ 1 (the v1 rules touched
by a link edit, L and M1, have scopes inside the radius-1 ball of T), and as in v1 never for I, IIa, IIb at r ≥ 1. (d) DNA-register
never fires for I, IIa, IIb (no link changed). (e) Kind IV changes only the target trio.
**Consequence stated up front:** F7's kind-I clause and its IIIn arm are DERIVED 0. F7 is empirically decided by **kind V only**.

## 3. DNA layer (`genos.py`): DNA-vs-register detector
Genotypes: archive-depth v1 `Markers` arrays (founders, transmissions) per seed, recomputed in pedigree order (identical to
`Markers.genotypes(0)`, C4); 400 biallelic markers, founder allele frequency 1/2, ε = 0 unless stated. **Detector:** for every recorded
child with both recorded parents, a trio is inconsistent at a marker iff g_child ∉ [lo, hi], lo = [g_f = 2] + [g_m = 2],
hi = [g_f ≥ 1] + [g_m ≥ 1] (exact Mendelian check). One-parent children use opposite homozygotes. A flag means at least t
inconsistent markers among the first K (t = 1 headline; t = 2, 3 descriptive). K ∈ {16, 20, 32, 51, 128}. The 16–32 range is the
realistic one for degraded historical DNA (ESTABLISHED, per Chemist).
- **Kind IV (misattributed paternity, careful by construction: the record is untouched and every date and marriage stays valid).**
  For each of the 46 children with both recorded parents and each seed: `IV-unrelated`, where the child's paternal allele comes from
  fresh founder haplotypes; `IV-brother`, where it comes from a simulated full brother of the recorded husband (fresh Mendelian draws
  from the husband's recorded parents when he has them; otherwise each brother allele = the husband's allele from that parent with
  prob 1/2, else a fresh founder allele, which is exact under the founder model). Descendants inherit the changed genotype.
- **Exact outbred per-marker exclusion (DERIVED, p = 1/2, exact enumeration in validation A24, simulation A25):** trio with the true
  mother, recorded = unrelated man: pq(1 − pq) = **3/16 = 0.1875**. Recorded = full brother of the true father: IBD-2 (prob 1/4)
  gives 0, IBD-1 (1/2) gives 3/32, IBD-0 (1/4) gives 3/16, so E = 1/4·3/16 + 1/2·3/32 = **3/32 = 0.09375**, exactly half. Single-parent
  (no mother): 1/8 and 1/16 (matches the room's 0.125 / 0.0625; Habsburg empirical single-parent values in v2 were 0.122 / 0.060).
  Catch at K markers ≈ 1 − (1 − e)^K (independent markers): trio unrelated / brother: K = 16 0.964 / 0.793; K = 20 0.984 / 0.860;
  K = 32 0.999 / 0.957; K = 51 1.000 / 0.993; K = 128 1.000 / 1.000. **Analytic outbred forecast for F6 (stated before the run):**
  differences are 0.171 (K = 16), 0.124 (K = 20) and **0.042 (K = 32)**, so with a trio detector F6's K = 32 clause is expected to fail
  unless inbreeding widens the gap. The ≥ 10-point threshold is the room's and is not changed. The single-parent detector gives
  0.238 / 0.206 / 0.113 and is reported, descriptive only.
- **honest_error arm.** Unforged archive; each of the 46 children independently has a non-husband biological father (unrelated) with
  prob 0.01 per generation (IMPORTED: Larmuseau et al. 2019, *Curr Biol*, DOI 10.1016/j.cub.2019.09.075, about 1% per generation in
  Western European paternal lineages). 50 trees per seed. Reported strictly as the **background rate of channel disagreement in an
  unforged archive**, NOT a false-alarm rate: the DNA is right about the record. Outbred theory: P(≥ 1 discrepancy) =
  1 − (1 − 0.01·(1 − (13/16)^K))^46, which is **0.370** at K = 128 and 0.360 at K = 16.
- **genotyping_error arm.** Biologically accurate record; each (person, marker) genotype is wrong with prob ε ∈ {0.01, 0.05}, shifted
  by 1 or 2 mod 3 (as `Markers.observed`). 50 trees per seed. Reported: the **true false-alarm rate** per tree and per child at
  t = 1, 2, 3. A real detector must tolerate ε > 0 (t > 1, or a likelihood test).

## 4. Predictions (all CONJECTURE), thresholds, power floor. Headline density, scored seeds 60–79
**Power floor:** a cell is scorable only with ≥ 30 scorable forgeries AND ≥ 8 distinct targets; otherwise NOT-TESTABLE, never KILLED. A
dispensation layer also needs ≥ 8 constraint rows: **dispA (2 rows) and dispB (6 rows) are underpowered by construction and reported
descriptively / NOT-TESTABLE; only dispC (8 rows) is scored.** CIs: paired cluster bootstrap over targets (children for kind IV, seeds
for tree-level arms), B = 2000. Per-seed median [IQR] reported. Zero counts carry rule-of-three bounds (3/N).
- **F6 (kind IV brother drop).** At each of K = 16, 20, 32: rate(IV-unrelated) − rate(IV-brother) ≥ 0.10 (point) with paired lower 95%
  bound > 0; and at K = 128 both rates > 0.99. SURVIVED = all four hold; MIXED = some but not all K ∈ {16, 20, 32} pass (or all pass but
  saturation fails); KILLED = none pass. Trio detector, t = 1, ε = 0. Null: no difference.
- **F7 (dispensations on topological vs date fakes).** At r = 1, rules only (no DNA): catch(base+dispC) − catch(base) ≥ 0.05 (point)
  with paired lower bound > 0 for kind V or IIIn (IIIn is DERIVED 0, so this is kind V), AND kind I dispC catch = 0.000 (DERIVED).
  SURVIVED iff both. Sensitivity: without m025; m019 coded ALT. Null: increment 0.
- **F8 (age-chain reach on kind I).** **Derivation first.** The edge rule is b_child,hi − b_parent,lo ≥ N. Chaining two edges through an
  intermediate M gives b_desc,hi − b_anc,lo ≥ 2N − (b_M,hi − b_M,lo). So the L·N chain bound follows from the edges **only when every
  intermediate birth is an exact year** (validation A15: exhaustive check). With a blank intermediate (no edge constraint at all) or an
  interval-valued one (12 births have width 4 in this archive), a grandparent–grandchild check can catch a re-dating that every local
  check passes (toy A13, A14). So F8 is **not** DERIVED 0. It is possible only for the 14 of 34 kind-I targets with a blank or
  interval-valued parent or child (C11). Prediction: catch(base+chain) − catch(base) at r = 1 for kind I has point > 0 and paired lower
  bound > 0. SURVIVED iff so, else KILLED. Null: 0.
- **F9 (background channel-disagreement floor).** At 1% misattributed paternity per generation and K = 128, the share of unforged
  46-child trees with ≥ 1 DNA-vs-register discrepancy is ≥ 0.30 (point). Floor ≥ 30 trees (1000 planned). Theory 0.370.
Descriptive (not scored): every layer × kind × level × density table; kind V DNA catch by K; scope radii; the per-K honest and ε arms;
t = 2, 3 detectors; single-parent detector; empirical per-marker trio exclusion in the Habsburg pedigree (geometric MLE from the first
inconsistent marker) compared with the outbred 3/16 and 3/32.

## 5. Material-evidence layer (Chemist): analytical, not simulated
RESULTS will state: an independent material layer (ink, parchment, seal chemistry) with ASSUMED detection probability p_mat, independent
of the forger's radius r and of the other channels, catches careful fakes at rate p_mat, and combined with an in-archive catch c the
total is 1 − (1 − c)(1 − p_mat). This is conditional on the assumption, the same framing as v1's copy layer. Not a measured number.

## 6. Validation (done before this commit; `validation_output.txt`: ALL PASS) and run plan
`fv2_validate.py`: A, a synthetic toy with known answers: clause tests (CLOSE, WITNESS, open world, explicit degree), chain tests and
exhaustive transitivity, generator checks (base never fires for careful V, dispensations never fire for I/II/IIIn, nested acceptance,
determinism, true-record control 0), exact and simulated per-marker rates, honest arm vs theory on a 46-trio outbred toy (0.371 vs
0.370), kind IV vs theory, ε monotone, analysis end to end on synthetic rows. B, bootstrap coverage 20/20 and floor logic. C, the
real-archive non-rate checks listed in sec 0.
**Run:** `python run2.py results_v2.jsonl.gz 60-79 7` then `python fv2_analyze.py results_v2.jsonl.gz ""`. Seeds 60–79 (fresh). Wall cap
1 h (expected about 2 minutes). If the cap hits, only completed tasks are scored and the cut is disclosed.

## 7. What this lock is not
Not a claim about real forgeries or real archives. The 1469 Pius II bull (judged inauthentic by the 1959 Valladolid study, as
Historian reports) and other real forgeries are ANALOGY-ONLY. Every catch layer measures **channel disagreement, not intent**
(Philosopher): an honest clerk's error, a private secret and a deliberate forgery look the same to these detectors. That is why the
honest-error floor is reported beside the forgery rates. N = 14 only; DNA assumes markers on everyone (the real archive is closest to
the rules-only rows); dispensation coding, slot closure, forger knowledge and the 8-row floor are ASSUMED.
