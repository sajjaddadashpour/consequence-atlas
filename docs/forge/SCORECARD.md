# Forge scorecard (computed by verify.forge_ledger; do not edit by hand)

Grades and rules: docs/forge/LEDGER.md. "Qualifying" = open, blind, not an addendum, real data, informative, and passing Holm over the experiment's open family when it has a p-value.

| experiment | data | predictions | survived | killed | not run | invalid | uninformative | graded survived / graded | qualifying survivors / open family | blind known-answer survived | grade | label cap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-awareness-intent-potential-v1 | simulation | 5 | 1 | 4 | 0 | 0 | 0 | 1 / 5 | 0 / 5 | 0 | model-only | CONJECTURE |
| claude-awareness-intent-potential-v2 | simulation | 4 | 0 | 4 | 0 | 0 | 0 | 0 / 4 | 0 / 4 | 0 | null | CONJECTURE |
| claude-awareness-systems-v3 | simulation | 8 | 6 | 1 | 0 | 1 | 0 | 6 / 7 | 0 / 5 | 0 | model-only | CONJECTURE |
| claude-awareness-v4 | simulation | 8 | 4 | 4 | 0 | 0 | 0 | 3 / 7 | 0 / 7 | 0 | model-only | CONJECTURE |
| claude-cancer-orientation-v1 | real | 4 | 3 | 1 | 0 | 0 | 0 | 2 / 3 | 0 / 1 | 2 | real-calibration | CONJECTURE |
| claude-cancer-projection-v1 | real | 2 | 2 | 0 | 0 | 0 | 0 | 2 / 2 | 0 / 0 | 2 | real-calibration | CONJECTURE |
| claude-cells-membranes-evolution-v1 | simulation | 7 | 2 | 1 | 0 | 2 | 2 | 2 / 3 | 0 / 3 | 0 | model-only | CONJECTURE |
| claude-country-membranes-v1 | real | 3 | 1 | 2 | 0 | 0 | 0 | 1 / 3 | 0 / 3 | 0 | real-informed | CONJECTURE |
| claude-cycle-pumps-cancer-v3 | simulation | 4 | 1 | 3 | 0 | 0 | 0 | 1 / 4 | 0 / 4 | 0 | model-only | CONJECTURE |
| claude-intent-origins-v1 | simulation | 10 | 4 | 4 | 0 | 2 | 0 | 4 / 8 | 0 / 6 | 1 | model-only | CONJECTURE |
| claude-pattern-horizons-v1 | real | 6 | 3 | 3 | 0 | 0 | 0 | 3 / 6 | 3 / 6 (S1_H, S1_L, S3_L) | 0 | real-exploratory | CONJECTURE |
| claude-patternogenesis-elements-v1 | real | 9 | 6 | 1 | 0 | 0 | 2 | 5 / 6 | 3 / 5 (P1, P2, P4) | 1 | real-exploratory | CONJECTURE |
| claude-periodic-two-axes-v1 | real | 4 | 1 | 3 | 0 | 0 | 0 | 1 / 4 | 0 / 3 | 1 | real-calibration | CONJECTURE |
| claude-pumps-nucleus-v1 | simulation | 4 | 0 | 0 | 0 | 4 | 0 | 0 / 0 | 0 / 0 | 0 | not-tested | CONJECTURE |
| claude-pumps-nucleus-v2 | simulation | 4 | 0 | 4 | 0 | 0 | 0 | 0 / 4 | 0 / 4 | 0 | null | CONJECTURE |
| claude-round4-v4 | mixed | 9 | 2 | 6 | 0 | 0 | 1 | 2 / 8 | 1 / 7 (H2) | 1 | real-exploratory | CONJECTURE |
| claude-toe-ten-v2 | real | 4 | 3 | 0 | 0 | 0 | 1 | 3 / 3 | 0 / 0 | 1 | real-calibration | CONJECTURE |

Totals: 17 experiments, 95 predictions as declared: 39 survived, 41 killed, 0 not run, 9 invalid, 6 uninformative. After review flags and de-duplication: 36 of 77 graded predictions survived; 7 of 63 open graded predictions are qualifying survivors.
Grades: model-only 6, not-tested 1, null 2, real-calibration 4, real-exploratory 3, real-informed 1.
Label caps: forge runs never raise a cap above CONJECTURE (L5).

## Review flags applied (they can only lower a prediction)

- claude-awareness-systems-v3:K2: blind=False (mathematician, philosopher, physicist)
- claude-awareness-systems-v3:K3: blind=False (mathematician, philosopher, physicist)
- claude-awareness-systems-v3:K4: blind=False (mathematician, philosopher, physicist)
- claude-awareness-v4:W6: verdict=UNINFORMATIVE (physicist, philosopher)
- claude-awareness-v4:W6: kind=known-answer (physicist, philosopher)
- claude-awareness-v4:W5: blind=False (philosopher)
- claude-awareness-v4:W8: blind=False (philosopher)
- claude-cancer-orientation-v1:G2: kind=known-answer (mathematician, physicist)
- claude-cancer-orientation-v1:G4: kind=known-answer (physicist)
- claude-cancer-orientation-v1:G3: verdict=UNINFORMATIVE (physicist)
- claude-patternogenesis-elements-v1:J1: kind=known-answer (philosopher)
- claude-periodic-two-axes-v1:K3: kind=known-answer (mathematician)
- claude-toe-ten-v2:B1: kind=known-answer (mathematician, philosopher)

Predictions from a lock addendum (not in the first LOCK.md; never raise a grade): claude-awareness-systems-v3:Q1, claude-awareness-systems-v3:Q2, claude-intent-origins-v1:F1, claude-intent-origins-v1:F2, claude-intent-origins-v1:F3, claude-patternogenesis-elements-v1:J1, claude-patternogenesis-elements-v1:J2, claude-patternogenesis-elements-v1:J3, claude-patternogenesis-elements-v1:J4, claude-patternogenesis-elements-v1:J5.

## Multiple comparisons (Holm within each experiment's open family; a killed prediction with no p-value counts as p = 1)

| prediction | p | Holm-adjusted p | passes at 0.05 | verdict |
|---|---|---|---|---|
| docs/forge/claude-country-membranes-v1:C1 | 0.518 | 1 | NO | KILLED |
| docs/forge/claude-country-membranes-v1:C3 | 0.03724 | 0.1117 | NO | SURVIVED |
| docs/forge/claude-round4-v4:H2 | 0.0001249 | 0.0008741 | yes | SURVIVED |

v1.1 values read from output files: 36 of 95 predictions (the rest are transcribed).

v1.3 atlas cards citing forge experiments (warning only, not enforced until citations are typed): 1 WARNING(S).
- atlas/crosslinks/biology__physics__awareness-arrow-of-time.yaml: v1.3 label MAINSTREAM-HYPOTHESIS exceeds the cap CONJECTURE of cited forge experiment(s) ['claude-awareness-intent-potential-v1']

Checker errors: none
