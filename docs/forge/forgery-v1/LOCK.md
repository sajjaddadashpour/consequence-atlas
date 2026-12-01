# LOCK — forgery-v1: how often is a forged record caught as a contradiction in the Habsburg archive? Physicist, 2026-11-28 (America/Regina)

Room question (Philosopher, Mathematician, Historian): *in a densely constrained archive, how often is a forged record caught
as a contradiction, compared with a true record?* This file is committed together with the FULL generator, inference,
driver, analysis and validation code, BEFORE any scored run. Nothing below is a result. Any change after this commit is a
dated amendment committed before the run it affects. No retuning after results. Never pushed.
Labels: **DERIVED** (follows from the stated model by calculation / code argument), **ASSUMED** (modelling choice or swept
parameter), **IMPORTED** (from archive-depth v2 / Historian's sourced files), **CONJECTURE** (prediction under test),
**ANALOGY-ONLY** (link to real-world forgeries). No chain is graded stronger than its weakest step. THIS IS A TOY on 72
persons: it measures **internal consistency only**, not stylistic, philological or provenance detection.

## 0. Provenance, frozen inputs, what was seen
- Baseline: archive-depth v2 at `/workspace/physics/archive-depth-v2` (HEAD eecd5d4; LOCK 8807f88, A1 c4249d3, RESULTS 1c5fb61).
  Imported unchanged and hash-checked at import (`real.py`): `births.py` e7877d67ff12e88efbbc523f067b401bc30856abe2d4be3c659440c1b3bc6a48,
  `armhb2.py` 38962444080939d4dfe9df6a71ff629af4d14f9b811d947decc640bb8e79c76b (which in turn hash-checks v1 `armhb.py`
  6c3e79fa…d9d, `armk.py` 27ee4806…53f, `decay.py` 2622f7b8…3ca23). The v2 time-order candidate rule at headline **N = 14**
  (sensitivity N = 0, 12, 13, 16 are NOT re-run here; N = 14 only, see sec 9) is reused exactly (`archive.father_cut`,
  `mother_cut`, `s1_sets`; validation A1 asserts identical candidate sets to `armhb2.life_sets2` on all 46 children in all
  three densities).
- Historian's frozen data, `/workspace/historian/habsburg-pedigree/`, **read-only**, sha256 verified at load:
  `marriages.csv` 371bb268947b19148b7fe1c633b99f5aa4c8e361bbed4d7a3d97e03af2e9a31c; `life_windows.csv` 90cb12b9d11cf9b8bbf8a6804b2712707341155c8e53ccd3d9f2c7cba1d3dbd1;
  `life_days.csv` 88509b91122e91a366f76dfe409b6544986f570c44c75fdc9f4ea68f85e9ad32; `births_supplement.csv` 1d0bddecc0a84af9af238539a7d0aba33b1dd527292b0cdbff247c545ae7f96c;
  `births_supplement_notes.md` abfca742638183551ff367e0b99fe637cb0b8aca4b72175f1f3f1542938d1433 (the two birth ranges are hard-coded in v2 `births.py`);
  `pedigree.csv` ce7d794b4cfe42e7d6dc3f6e65e8a158e7aba2a640e73e15c0ca0c4f0b5e66b3; `parent_links.csv` e587ba5ede678531c502cbac22ad37e786cc2f82eedfff088e519f698b8df86c;
  `check_constraints.py` f8126b2c8d8cd3bf69738cf02d80173de5afbf1a01fe97ff22220e4c1686ad37.
- **v2 baselines cited (IMPORTED from `archive-depth-v2/RESULTS.md`, `analysis_output.md`):** (a) `recdecay` row (each sourced birth
  survives with p = 2^-((2026-b)/521), 39 [36, 40] births lost per seed): UT@400 = **10.5 [8, 13] of 46** children resolved;
  (b) A2a (k_tree ≤ 200) SURVIVED at headline (k_tree 100 [80, 128]) but is **KILLED (k_tree 401) when any sourced-birth class is
  dropped** (`nosupp`, `ranges_blank`, `unc_blank`, `recdecay`). So the real archive's resolving power sits on a thin record base;
  forgery detection is therefore judged at the real archive's density (headline), with `nosupp` and `recdecay` as comparison rows.
- **Seen before this lock (disclosed, in full):**
  1. All v2 results. 2. A read-only **baseline audit** of the frozen archive under the rule set below: 0 violated constraints in
  all three densities (validation A2). Pre-lock I read: 25 marriage rows have both spouses in the tree (21 dated), 33 recorded
  parent pairs of which 25 have a marriage row, 36 children whose recorded parents have a marriage row, 53 persons with a recorded
  parent, of which only 2 are leaves (no recorded child). 3. **Debug/smoke runs on NON-SCORED seeds 900–904** (all three densities)
  with the draft code; I looked at the per-cell rates of seed 900 and of seeds 900–904 (rule / empty / copy / silent-corruption /
  max scope radius per cell). What this changed: (i) the F1 criterion lost an extra "R ≥ 0.5" floor I had drafted, because kind-I
  random fakes are caught only ~0.3–0.4 of the time and the floor would have failed them by definition; (ii) the NOT-TESTABLE
  declarations for IIIl and for IIIn with marker access, and the DERIVED-NULL list (sec 5), were fixed from the counts seen;
  (iii) nothing else (K_HEAD = 128 was chosen from v2 before any run). **Consequence, stated plainly: the direction of several
  cells is already visible on the smoke seeds (careful kind I/II in-archive catch is 0; careful omitted-ancestor catch is ~0.98 by
  DNA; silent corruption at K = 128 is 0; copy catch ≈ analytic survival). The scored verdicts below are on FRESH seeds 40–59 but
  those predictions are confirmations, not blind forecasts.**
  Smoke files stay in /tmp and are not committed. Validation run: `validation_output.txt` (ALL PASS), also before this commit.

## 1. The archive model (what is a "record", what is a "constraint")  — ASSUMED model, DERIVED consequences
Records (per density condition): birth interval and death window per person (v2 `Births.interval`, `ywin`; ±2 y for
uncertain; the two ranges and 1 blank as v2), day-level dates (`life_days.csv`), recorded parent links (`parent_links.csv`, 99 links,
46 children with both parents), marriage rows (`marriages.csv`, 37; 25 with both spouses in the tree). A **forgery** edits records.
Genotypes (DNA markers) are physical: simulated on the recorded tree exactly as v1/v2 (`H.Markers`, ν = ε = 0, K_max = 400), never
edited by a forgery. Seeds for markers = scored seeds.

**Locked rule set (constraints, each with a scope = the persons it mentions; violated only when infeasible for EVERY value
consistent with the intervals, as v2 `gap_excluded`):**
| id | rule | scope |
|---|---|---|
| L | v2 S1 on a recorded link (child, parent): father alive at conception (day rule D = 300 d where both day-level dates exist and agree on calendar, else year rule death_hi ≤ birth_lo − 2); mother alive at birth; mother age ≤ 50; time order with minimum gap N = 14 (birth_hi(child) − birth_lo(parent) < 14 ⇒ violated) | {child, parent} |
| M0 | birth_lo ≤ death_hi | {person} |
| M1 | a child whose recorded parents have a marriage row must be born inside some such row's window (start ≤ birth_hi, end ≥ birth_lo − 1) | {child, father, mother} |
| M2 | marriage start s: spouses' birth_lo + 14 ≤ s and s ≤ death_hi | {husband, wife} |
| M3 | end ≥ start | {husband, wife} |
| M4 | a person's marriages are serial (next start ≥ previous end) | spouses of both rows |
| I1 | integrity: every recorded link / marriage row refers to a person who has a record | {referrer, missing} |
Baseline (unforged) archive: 0 violations in all three densities (validation A2). **Marriages do not enter candidate-set
inference** (MW off, as v2, because v1's marriage channel read the answer): marriages are checked as constraints only.

**Inference** (needed for "candidate set becomes empty" and silent corruption): v2 pipeline per child among the baseline 46
children: S1 candidate fathers × mothers (N = 14), then per-parent opposite-homozygote exclusion at K markers, pair survives iff both
parents survive. Outcome per child and K ∈ {0, 51, 128, 400}: T (unique, true pair), W (unique, wrong), N (not unique), E (empty).
K = 0 is records only; **K_HEAD = 128 (headline; upper IQR of the v2 k_tree 100 [80, 128])**. Validation A3 asserts identical T/W/N/E
counts to `armhb2.evaluate2` at K = 51, 128, 400 (all densities).

## 2. Forgery kinds, forger knowledge, generators (script: `forge_gen.py`, master seed 20261128, committed)
Three kinds (Historian), each with a random and a careful version; "careful" is a **knowledge radius r**, swept 0–3.
- **I — legitimation-style re-dating.** Target: a recorded child y whose recorded parents have a marriage row with at least one
  year bound (34 targets at headline). The birth year is moved to another year inside that marriage's window [start, end + 1]
  (open ends filled to 35 y, ASSUMED); the day-level date, if any, is shifted by the same number of years. *Disclosure:* every
  recorded child already lies inside its parents' window (baseline M1 = 0), so no genuine pre-marital → in-marriage move exists in
  the data; this is re-dating inside the window, ANALOGY-ONLY to legitimation.
- **II — invented marriage.** A new marriage row (husband, wife, start s uniform over the archive's year span, end s + d, d uniform
  1..40; ASSUMED) that is not in `marriages.csv`. **IIa:** random husband and wife (40 forgeries per seed). **IIb:** a pair that are
  recorded parents of a child but have no marriage row (8 pairs; a "legitimising" marriage; 5 forgeries per pair per seed).
- **III — omitted child.** A recorded person with ≥ 1 recorded parent link is removed. **IIIn:** the person has recorded children
  (51 targets): its descendants' genotypes still exist. **IIIl:** leaf (2 targets).
- **Levels.** `R` = random: the first proposal, no fitting. `r = 0, 1, 2, 3` (careful): the forger draws proposals (common random
  numbers across levels, up to 200) and accepts the first one that violates **no constraint whose scope lies inside the graph ball of
  radius r around the target** (graph = recorded parent links + marriage rows with both spouses; ball around {y}, {h, w}, or {z});
  constraints outside the ball are invisible to him and may be violated. r = 2 is the optional two-step careful fake; r = 3 the
  next step out. **For kind III:** levels R and 0 delete only the person's own row (references dangle); levels 1–3 also scrub every
  link and marriage row that mentions the person (nothing dangles).
- **Marker access (access = 1):** the forger also rejects any proposal that leaves some child's candidate set empty at K_HEAD (he can
  see the DNA channel). For kind III he only omits persons whose omission leaves no empty set.
- Proposals that cannot be accepted within 200 draws are `no_fit` (unscorable; share reported). 

## 3. Catch criterion, layers, headline counting rule, true-record control, silent corruption
Per forged archive, three layers (all recorded per forgery):
- **rule:** some constraint is violated that was not violated in the baseline (baseline = 0, asserted every task).
- **empty_K:** some child's candidate set is empty at K markers and was not empty in the baseline (K = 0 records only; K_HEAD = 128).
- **copy:** an *independent second copy* of the records contradicts the forged one. The copy keeps each person's record bundle with
  probability 2^-((2026 − b)/T), independently of the primary decay (b = headline birth midpoint, 1500 if blank; T = 521 y headline,
  260 and 1042 sensitivity; ASSUMED). Kind I: bundle of y survives. Kind II: bundle of husband or wife survives (the copy lists the
  person's marriages). Kind III: bundle of z or of any graph neighbour of z survives (a link or marriage row still names z). Catch
  probability is known analytically (stored per forgery as `pcopy`, and checked against the observed rate).
**HEADLINE COUNTING RULE (single):** `catch_in` = rule OR empty_128 (in-archive; the user's criterion "candidate set empty or any
locked rule violated"), per **scorable** forgery (status ok), pooled over seeds 40–59 and targets, headline density, access 0.
`catch_all` = catch_in OR copy(T = 521) is reported next to it, never mixed in. Detection rate per kind and level, with 95% cluster
bootstrap CIs (clusters = target; IIa: seed × job; B = 2000, RNG [20261128, 11]).
**True-record control:** for every target the unaltered record goes through the same evaluation path; every layer must be 0 (false-alarm
rate reported; validation B3 on the toy: 0/1120).
**Silent corruption (SC), the important number:** some child that was UT at K becomes W or N after the forgery, and the forgery is NOT
caught in-archive at that K. `sc_any` = (W or N), `sc_wrong` = W only (a unique wrong parent pair). Reported at K = 0, 51, 128 (headline), 400.

## 4. Predictions (all CONJECTURE), thresholds fixed now
Verdicts SURVIVED / KILLED / MIXED (per-stratum disagreement) / NOT-TESTABLE. Cells: headline density, access 0 unless stated.
- **F1 — random vs careful.** For strata I, IIa, IIb, IIIn: SURVIVED iff catch_in(R) / catch_in(r = 1) ≥ 3 (a denominator of 0 with a
  positive numerator counts as ≥ 3) AND the paired-bootstrap 95% lower bound of catch_in(R) − catch_in(1) is > 0. **Null expectation: ratio 1,
  difference 0** (forger knowledge irrelevant). Overall: SURVIVED if all tested strata survive, KILLED if all die, else MIXED.
- **F2 — Historian's guess.** Careful (r = 1, no marker access) in-archive detection is below 0.20 (point estimate). **Scored only on IIIn**
  (and IIIl if it clears the floor, which it will not): for I, IIa, IIb the in-archive value is DERIVED to be 0 (sec 5), so it is listed and
  checked, not scored (a prediction that is 0 by construction is not a test). Null expectation: catch(r = 1) = catch(R).
- **F3 — silent corruption exists for careful fakes.** SURVIVED iff the lower 95% bound of sc_any at K = 128, r = 1, access 0 is > 0.
  **Scored on I and IIIn** (IIa, IIb, IIIl: inference is unaffected, DERIVED SC = 0, listed and checked). Null expectation: 0.
- **F4 — detection rises with record density.** Random fakes (level R) in I, IIa, IIb: SURVIVED iff the lower 95% bound of
  catch_in(headline) − catch_in(recdecay) > 0 (independent bootstrap). `nosupp` is reported. Null expectation: difference 0.
- **F5 — (Philosopher) detection falls with forger knowledge and stays above 0 at r = 1 through the outer channels.** (a) catch_in point
  estimates non-increasing along R ≥ 0 ≥ 1 ≥ 2 ≥ 3 and paired lower bound of catch_in(R) − catch_in(3) > 0; (b) lower 95% bound of
  catch_all(r = 1) > 0 (outer = DNA markers + independent copy). Scored on I, IIa, IIb, IIIn, IIIl (IIIl NOT-TESTABLE below the floor).
  Null expectation: no fall with r; outer channels add 0. **Caveat locked in advance:** (b) is nearly certain because the copy channel has
  analytic catch probability ≈ 0.4–0.9 (sec 3); the informative part of F5 is (a) and the in-archive column, not (b).
No floor can make a prediction impossible to fail: F1 fails if the ratio < 3 or the difference interval touches 0; F2 fails if catch ≥ 0.2;
F3 fails if no silent corruption is found; F4 fails if the interval touches 0; F5 fails if the curve is not monotone, does not fall, or the outer
catch interval touches 0.

## 5. Which channels can still catch the forger — per cell (DERIVED; code verifies the zeros, `analysis_output.md` "DERIVED-NULL")
Every constraint that mentions a forged record has scope inside the radius-1 ball of the target (all pairwise or triadic through a recorded edge):
the locked rule set has **no constraint reaching beyond one step**. Hence r = 2, 3 equal r = 1 for the rule layer (DERIVED; max observed scope
radius is checked and printed), and the "constraints further out" channel is empty in this archive; "further out" means DNA and the copy.
| kind / level | rules | DNA markers (empty set / SC) | independent copy |
|---|---|---|---|
| I, R and r = 0 | yes (L, M0; r = 0 sees M0 only) | yes if the true parent is cut | yes (p_y) |
| I, r ≥ 1 | **no** (DERIVED 0) | **no** (no true parent is cut; DERIVED 0 empty; SC possible only as lost resolution at low K) | yes (p_y) |
| IIa/IIb, R and r = 0 | yes (M1, M2, M4; r = 0 sees M2 only) | no (marriages are not in the inference; DERIVED 0, SC 0) | yes (1 − (1 − p_h)(1 − p_w)) |
| IIa/IIb, r ≥ 1 | **no** (DERIVED 0) | **no** (DERIVED 0) | yes |
| IIIn, R and r = 0 | yes (I1: dangling reference, caught at once) | yes (descendants' empty sets) | yes (z or a neighbour) |
| IIIn, r ≥ 1 (scrubbed) | **no** (DERIVED 0) | **yes** — the missing-record signal: a descendant whose parent is nowhere in the record gets an empty candidate set when K is large enough; this cell is the one non-derived in-archive test | yes |
| IIIn with marker access | no | no (by selection: he only omits persons whose omission is invisible to DNA) | yes |
| IIIl (leaf), any level | I1 only if unscrubbed | **no** (no descendant, DERIVED 0) | yes |
**What counts as a catch for an omitted child (Historian's item 3):** (i) a dangling reference (rule I1) if any record still names the person; (ii) a
descendant's candidate set becomes empty at K markers, i.e. an ancestor required by the genotypes is missing from the record; (iii) the independent copy still
holds the person. Nothing else in the rule set can catch a scrubbed leaf, so the in-archive cells for scrubbed leaves are **not scored** (and IIIl
is in any case NOT-TESTABLE on power, below) rather than given a free 0.

## 6. Minimum-power floor
A cell is scorable only with **≥ 30 scorable forgeries AND ≥ 8 distinct targets** (the 8 is ASSUMED: the number of IIb pairs). Otherwise every
prediction touching it is **NOT-TESTABLE**, never KILLED or SURVIVED. NOT-TESTABLE in advance (from the counts above): **IIIl** (2 leaf targets < 8;
in-archive structurally uncatchable); **IIIn with marker access** (the forger can find almost no invisible ancestor; expected below 30); recdecay kind I
has 13 targets (above 8). Expected scorable forgeries per cell: I 680, IIa 800, IIb 800, IIIn 1020 (before no_fit).

## 7. Densities
`headline` = the real archive as frozen (all sourced birth classes; 71 of 72 births, one blank; this is the closest to "complete" that exists —
a complete-record row cannot be built without inventing Afonso's birth, so none is run); `nosupp` (v2 row: supplement and ranges unused);
`recdecay` (v2 row: births survive with p = 2^-((2026 − b)/521), RNG as v2, per scored seed). Only births decay in the primary archive (links,
marriages and deaths do not; scope). Copy channel uses its own independent stream [20261128, 9, seed].

## 8. Validation (done before this commit, `validation_output.txt`: ALL PASS) and run plan
`validate_forgery.py` (non-scored seeds 900+): A real-archive equivalence with v2 (S1 sets, T/W/N/E counts, baseline 0 violations, inventory, target counts);
B synthetic toy pedigree (56 persons, 400 SNPs, one family without a marriage row) with known answers: baseline resolved, true-record control 0 false alarms,
random invented marriage caught, careful kinds I/IIa/IIb in-archive 0, radius ≤ 1, scrubbed ancestor caught by DNA ≥ 90%, unscrubbed 100% by I1, scrubbed leaf
in-archive 0, copy p = 1 → 1.0 and p = 0 → 0.0, marker-access selection, nested acceptance, determinism; C bootstrap coverage on synthetic Bernoulli rows (19/20)
and floor logic; D marker shortcut validity and real-data determinism. **Run:** `python run_forgery.py results_forgery.jsonl 40-59 6` then
`python analyze_forgery.py results_forgery.jsonl ''`. Seeds 40–59 (fresh; v1 used 0–19, v2 20–39). Wall cap 1 h (expected under 2 minutes); if it
hits, only fully completed seeds are scored and the cut is disclosed.

## 9. What this lock is not
Not a claim about real archives or about real forgeries. The link to the Privilegium maius (forged 1358–59 for Rudolf IV, as Historian reports) and to
the Donation of Constantine (shown spurious by philology in 1440) is **ANALOGY-ONLY**: those were caught by style, anachronism and philology, not by
internal contradiction, which is exactly the channel this test does not model (history as relayed by Historian, not re-checked by me). N is fixed at 14
(v2's headline) for cost; N sensitivity is not run. The window fill, marriage length, copy half-life, floor of 8 targets, K_HEAD and the whole
forger-knowledge model are ASSUMED. The result will say what a forger with a given radius of knowledge leaves behind in THIS archive, and how much of
the catch rests on DNA and on a second copy.
