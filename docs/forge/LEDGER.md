# The forge ledger: Causal Kernel v1 for experiments

Every forge experiment can carry `LEDGER.yaml`: what was predicted, what came out, and the rule that turns one
into a verdict. `python3 -m verify.forge_ledger` checks all ledgers and writes `SCORECARD.md`.

Rules enforced (see the module docstring for detail):
- L1 lock-first, from git history: LOCK.md entered git strictly before RESULTS.md.
- L2 verdicts are computed from value + locked rule; a declared verdict that disagrees is an error.
- L3 the ledger and the prose name the same predictions.
- L4 grades are computed: real-open (real data, an open and blind prediction survived), real-calibration
  (only known answers survived), model-only (simulation), null (nothing survived). Known-answer and
  non-blind predictions never raise a grade.
- L5 label cap: anything citing an experiment stays at CONJECTURE until a second real-open experiment
  replicates it.

Roadmap:
- v1.1 `value_from`: read each value from the experiment's output file instead of transcribing it.
- v1.2 multiple-comparisons accounting: report how many survivals a batch of predictions would yield by
  chance, so a scorecard cannot look better than its size allows.
- v1.3 connect to the atlas: a card that cites a forge experiment gets its label capped by `verify` (CI).
- v1.4 replication links and decay: a result not replicated within N experiments is flagged.
