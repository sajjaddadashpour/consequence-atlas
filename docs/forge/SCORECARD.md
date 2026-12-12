# Forge scorecard (computed by verify.forge_ledger; do not edit by hand)

| experiment | data | predictions | survived | killed | not run | open+blind survived | known-answer survived | grade | label cap |
|---|---|---|---|---|---|---|---|---|---|
| claude-awareness-intent-potential-v1 | simulation | 5 | 1 | 4 | 0 | 1 | 0 | model-only | CONJECTURE |
| claude-awareness-intent-potential-v2 | simulation | 4 | 0 | 4 | 0 | 0 | 0 | null | CONJECTURE |
| claude-awareness-systems-v3 | simulation | 8 | 7 | 1 | 0 | 5 | 0 | model-only | CONJECTURE |
| claude-cancer-orientation-v1 | real | 4 | 3 | 1 | 0 | 3 | 0 | real-open | CONJECTURE |
| claude-cancer-projection-v1 | real | 2 | 2 | 0 | 0 | 0 | 2 | real-calibration | CONJECTURE |
| claude-cells-membranes-evolution-v1 | simulation | 7 | 6 | 1 | 0 | 6 | 0 | model-only | CONJECTURE |
| claude-country-membranes-v1 | real | 3 | 1 | 2 | 0 | 1 | 0 | real-open | CONJECTURE |
| claude-cycle-pumps-cancer-v3 | simulation | 4 | 1 | 3 | 0 | 1 | 0 | model-only | CONJECTURE |
| claude-intent-origins-v1 | simulation | 10 | 4 | 6 | 0 | 0 | 2 | model-only | CONJECTURE |
| claude-pattern-horizons-v1 | real | 6 | 3 | 3 | 0 | 3 | 0 | real-open | CONJECTURE |
| claude-patternogenesis-elements-v1 | real | 9 | 8 | 1 | 0 | 8 | 0 | real-open | CONJECTURE |
| claude-periodic-two-axes-v1 | real | 4 | 1 | 3 | 0 | 1 | 0 | real-open | CONJECTURE |
| claude-pumps-nucleus-v1 | simulation | 4 | 0 | 3 | 1 | 0 | 0 | null | CONJECTURE |
| claude-pumps-nucleus-v2 | simulation | 4 | 0 | 4 | 0 | 0 | 0 | null | CONJECTURE |
| claude-round4-v4 | mixed | 9 | 3 | 6 | 0 | 2 | 1 | model-only | CONJECTURE |
| claude-toe-ten-v2 | real | 4 | 4 | 0 | 0 | 4 | 0 | real-open | CONJECTURE |

Totals: 16 experiments, 87 predictions: 44 survived, 42 killed, 1 not run; 35 open+blind survivals, 5 known-answer survivals.
Grades: model-only 6, null 3, real-calibration 1, real-open 6.
No experiment is replicated yet, so every label cap is CONJECTURE.

## v1.2 multiple comparisons (Holm, over every open prediction with a p-value)

| prediction | p | Holm-adjusted p | passes at 0.05 | locked verdict |
|---|---|---|---|---|
| docs/forge/claude-round4-v4:H2 | 0.0001249 | 0.0002498 | yes | SURVIVED |
| docs/forge/claude-country-membranes-v1:C3 | 0.03724 | 0.03724 | yes | SURVIVED |

v1.1 values read from output files: 28 of 87 predictions (the rest are transcribed).

v1.3 atlas cards citing forge experiments: 1 WARNING(S): cited above the cap. Citations are untyped text for now (support or challenge?); type them before this becomes an error.
- atlas/crosslinks/biology__physics__awareness-arrow-of-time.yaml: v1.3 label MAINSTREAM-HYPOTHESIS exceeds the cap CONJECTURE of cited forge experiment(s) ['claude-awareness-intent-potential-v1']

Checker errors: none
