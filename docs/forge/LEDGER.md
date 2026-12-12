# The forge ledger: Causal Kernel v1 for experiments

Every forge experiment can carry `LEDGER.yaml`: what was predicted, what came out, and the rule that turns one
into a verdict. `python3 -m verify.forge_ledger` checks all ledgers and writes `SCORECARD.md`. The module
docstring is the full specification; this page says what each rule means and where its limits are.

## Rules enforced

- **L1 lock-first, from git history.** The ledger names `lock_commit` and the sha256 of LOCK.md there. The
  checker verifies the hash, that `lock_commit` is a strict ancestor of the commit where RESULTS.md first
  entered, and that LOCK.md never changed after `lock_commit` (not before the results, not after).
  Corrections after results go in `CORRECTIONS.md`, never in LOCK.md. A prediction that is not in the
  *first* committed LOCK.md came from an addendum: it is listed and never raises a grade.
- **L1b the ledger is bound to the lock.** Every prediction id appears in LOCK.md at `lock_commit`, and a
  numeric threshold appears as a number in that prediction's passage of the lock (or the literal words in
  `threshold_in_lock`, e.g. "exceeds"). Every id-like token in LOCK.md is a ledger prediction, a
  `report_only` entry with a reason, or a `not_ids` entry (gene names, measure names). So a locked
  prediction cannot be dropped, and a threshold cannot be retuned, without the checker failing. Ids are unique.
- **L2 verdicts are computed** from value and rule with type-strict comparisons. Two verdicts are not
  evidence either way: `INVALID` (the run crashed, the estimator was wrong) and `UNINFORMATIVE` (the test
  could not have failed, a duplicate result, or a difference inside noise). A null prediction (`abs<`)
  survives only if its confidence interval lies inside the band.
- **L3** every prediction id appears in RESULTS.md as a whole token.
- **L4 grades are computed.** Only graded predictions count (SURVIVED or KILLED, not a duplicate named by
  `equivalent_to`). A *qualifying survivor* is open (not known-answer, not `derived`), blind, not from an
  addendum, on real data, and, if it has a p-value (with `sided` stated), passes Holm at 0.05 over the
  experiment's whole open family. Grades:
  real-open (the locked primary qualifies), real-exploratory (something qualifies, but no locked primary),
  real-calibration (only blind known answers survived on real data), real-informed (real survivors, all
  non-blind or addenda), model-only (simulation or derived), null (nothing survived), not-tested (nothing
  graded).
- **Review flags.** A reviewer seat can flag a prediction in `review_flags` (by, why). A flag can only lower
  it: open to known-answer or derived, blind to not blind, SURVIVED to UNINFORMATIVE or INVALID. The scorecard
  lists every flag applied.
- **L5 label cap.** A forge run never raises a card above CONJECTURE, replicated or not:
  MAINSTREAM-HYPOTHESIS names standing in the literature, which internal runs do not create.

## Limits, stated plainly

- **L1 needs full git history.** A shallow clone (CI's default `actions/checkout` depth 1) is reported as
  "L1 not evaluated", never as a pass, and the repository test skips. To evaluate L1 in CI the job needs
  `fetch-depth: 0`. Merge forge branches with a merge commit or a rebase, never a squash: a squash puts LOCK.md
  and RESULTS.md into one commit and every ledger fails L1.
- **Git order is the only clock.** Commit dates are set by the author, so only the order of commits in the
  pushed history counts. The clock times written in LOCK.md prose ("Locked ~20:55 CST") are not evidence; in
  13 of 16 experiments they are later than the RESULTS commit and are wrong as written. They stay in the
  locks because a lock is never edited; read them as approximate notes.
- **L1 proves order, not that code ran after the lock.** The forge code for the simulations is not in this
  repository (only `aw_helpers.py`); runs were recorded cells. Values marked `value_from` are read from the
  committed output files; the rest are transcribed.
- **kind and blind in the existing 16 locks were not stated in the locks.** They are declared in the ledger
  and can only be lowered by review flags. A new lock should state, per prediction, open or known-answer,
  blind or not, a null band and sample size for any "no effect" prediction, and one prediction called
  primary. Only then can an experiment be graded real-open.
- **Holm needs p-values.** Most predictions are thresholds without p-values; for those the scorecard shows
  survivors against the size of the open family, not a corrected test.
- **Renames.** RESULTS.md is followed through renames (earliest add counts, which is strict); LOCK.md is not
  (a renamed lock dates from the rename, also strict). Git's rename detection can read an identical file
  added elsewhere as a rename; that can only cause a spurious L1 failure, never a pass.
- **v1.3 card caps are a warning**, not enforced, until atlas citations are typed (support or challenge).

## Roadmap

- v1.1 `value_from`: read each value from the experiment's output file instead of transcribing it (28 of
  87 so far). Commit the forge scripts, or their hashes, so values can be recomputed.
- v1.2 done in round 2: Holm within each experiment's locked open family, with sidedness.
- v1.3 type atlas citations to forge runs, then make the card cap an error.
- v1.4 replication links: independent data, a different pipeline and a different hand; reported, never a
  cap above CONJECTURE.
