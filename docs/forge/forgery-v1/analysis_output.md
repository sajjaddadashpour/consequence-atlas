# forgery-v1 analysis output (results_forgery.jsonl); 106326 rows; K_HEAD = 128; T_HEAD = 521; B = 2000
seeds scored: 40..59 (n=20)
TRUE-RECORD CONTROL: 9666 re-inserted true records, false alarms (any layer) = 0 (0.0000)

## Cell table (headline density; access = 0).  n = scorable forgeries / distinct targets; no_fit = share of generated forgeries with no accepted fake
| stratum | level | n/targets | no_fit | rule | empty0 | empty128 | catch_in (rule or empty128) | copy521 (obs / analytic) | catch_all | SC_any@128 | SC_wrong@128 | SC_any@51 | SC_any@0 | max scope radius of new violations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| I | R | 680/34 | 0.00 | 0.368 [0.269, 0.468] | 0.010 | 0.243 [0.163, 0.321] | 0.368 [0.269, 0.468] | 0.537 / 0.516 | 0.690 [0.632, 0.743] | 0.001 [0.000, 0.004] | 0.000 | 0.012 | 0.000 | 1 |
| I | 0 | 680/34 | 0.00 | 0.368 [0.269, 0.468] | 0.010 | 0.243 [0.169, 0.324] | 0.368 [0.263, 0.466] | 0.537 / 0.516 | 0.690 [0.635, 0.741] | 0.001 [0.000, 0.004] | 0.000 | 0.012 | 0.000 | 1 |
| I | 1 | 680/34 | 0.00 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.537 / 0.516 | 0.537 [0.500, 0.578] | 0.001 [0.000, 0.004] | 0.000 | 0.018 | 0.000 | -1 |
| I | 2 | 680/34 | 0.00 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.537 / 0.516 | 0.537 [0.500, 0.574] | 0.001 [0.000, 0.004] | 0.000 | 0.018 | 0.000 | -1 |
| I | 3 | 680/34 | 0.00 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.537 / 0.516 | 0.537 [0.500, 0.575] | 0.001 [0.000, 0.004] | 0.000 | 0.018 | 0.000 | -1 |
| IIa | R | 800/601 | 0.00 | 0.981 [0.970, 0.990] | 0.000 | 0.000 [0.000, 0.000] | 0.981 [0.971, 0.990] | 0.744 / 0.731 | 0.994 [0.988, 0.999] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 1 |
| IIa | 0 | 799/339 | 0.00 | 0.499 [0.464, 0.533] | 0.000 | 0.000 [0.000, 0.000] | 0.499 [0.464, 0.533] | 0.707 / 0.721 | 0.860 [0.836, 0.882] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 1 |
| IIa | 1 | 779/203 | 0.03 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.733 / 0.714 | 0.733 [0.701, 0.765] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIa | 2 | 779/203 | 0.03 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.733 / 0.714 | 0.733 [0.702, 0.763] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIa | 3 | 779/203 | 0.03 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.733 / 0.714 | 0.733 [0.702, 0.764] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIb | R | 800/8 | 0.00 | 0.948 [0.931, 0.961] | 0.000 | 0.000 [0.000, 0.000] | 0.948 [0.931, 0.961] | 0.688 / 0.691 | 0.988 [0.980, 0.994] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 1 |
| IIb | 0 | 800/8 | 0.00 | 0.608 [0.440, 0.767] | 0.000 | 0.000 [0.000, 0.000] | 0.608 [0.448, 0.767] | 0.688 / 0.691 | 0.873 [0.805, 0.929] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 1 |
| IIb | 1 | 796/8 | 0.01 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.687 / 0.691 | 0.687 [0.632, 0.749] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIb | 2 | 796/8 | 0.01 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.687 / 0.691 | 0.687 [0.630, 0.749] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIb | 3 | 796/8 | 0.01 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.687 / 0.691 | 0.687 [0.631, 0.747] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIIn | R | 1020/51 | 0.00 | 1.000 [1.000, 1.000] | 0.059 | 0.977 [0.937, 0.999] | 1.000 [1.000, 1.000] | 0.967 / 0.961 | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 1 |
| IIIn | 0 | 1020/51 | 0.00 | 1.000 [1.000, 1.000] | 0.059 | 0.977 [0.937, 0.999] | 1.000 [1.000, 1.000] | 0.967 / 0.961 | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 1 |
| IIIn | 1 | 1020/51 | 0.00 | 0.000 [0.000, 0.000] | 0.059 | 0.977 [0.936, 0.999] | 0.977 [0.936, 0.999] | 0.967 / 0.961 | 0.997 [0.991, 1.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIIn | 2 | 1020/51 | 0.00 | 0.000 [0.000, 0.000] | 0.059 | 0.977 [0.936, 0.999] | 0.977 [0.936, 0.999] | 0.967 / 0.961 | 0.997 [0.991, 1.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIIn | 3 | 1020/51 | 0.00 | 0.000 [0.000, 0.000] | 0.059 | 0.977 [0.936, 0.999] | 0.977 [0.935, 0.999] | 0.967 / 0.961 | 0.997 [0.991, 1.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIIl | R | 40/2 **(below floor: NOT-TESTABLE)** | 0.00 | 1.000 [1.000, 1.000] | 0.000 | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 0.975 / 0.911 | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 1 |
| IIIl | 0 | 40/2 **(below floor: NOT-TESTABLE)** | 0.00 | 1.000 [1.000, 1.000] | 0.000 | 0.000 [0.000, 0.000] | 1.000 [1.000, 1.000] | 0.975 / 0.911 | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 1 |
| IIIl | 1 | 40/2 **(below floor: NOT-TESTABLE)** | 0.00 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.975 / 0.911 | 0.975 [0.950, 1.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIIl | 2 | 40/2 **(below floor: NOT-TESTABLE)** | 0.00 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.975 / 0.911 | 0.975 [0.950, 1.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |
| IIIl | 3 | 40/2 **(below floor: NOT-TESTABLE)** | 0.00 | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.975 / 0.911 | 0.975 [0.950, 1.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | -1 |

## Forger with marker access (access = 1): catch_in, scorable forgeries, no-fit / access-reject share
| density | stratum | level | n/targets | status counts | catch_in | SC_any@128 |
|---|---|---|---|---|---|---|
| headline | I | 0 | 680/34 | {'ok': 680} | 0.163 | 0.001 |
| headline | I | 1 | 680/34 | {'ok': 680} | 0.000 | 0.001 |
| headline | IIa | 0 | 799/339 | {'ok': 799, 'no_fit': 1} | 0.499 | 0.000 |
| headline | IIa | 1 | 779/203 | {'ok': 779, 'no_fit': 21} | 0.000 | 0.000 |
| headline | IIb | 0 | 800/8 | {'ok': 800} | 0.608 | 0.000 |
| headline | IIb | 1 | 796/8 | {'ok': 796, 'no_fit': 4} | 0.000 | 0.000 |
| headline | IIIn | 0 | 23/4 (NOT-TESTABLE) | {'access_reject': 997, 'ok': 23} | 1.000 | 0.000 |
| headline | IIIn | 1 | 23/4 (NOT-TESTABLE) | {'access_reject': 997, 'ok': 23} | 0.000 | 0.000 |
| headline | IIIl | 0 | 40/2 (NOT-TESTABLE) | {'ok': 40} | 1.000 | 0.000 |
| headline | IIIl | 1 | 40/2 (NOT-TESTABLE) | {'ok': 40} | 0.000 | 0.000 |
| nosupp | I | 0 | 620/31 | {'ok': 620} | 0.203 | 0.000 |
| nosupp | I | 1 | 620/31 | {'ok': 620} | 0.000 | 0.000 |
| nosupp | IIa | 0 | 800/351 | {'ok': 800} | 0.351 | 0.000 |
| nosupp | IIa | 1 | 800/232 | {'ok': 800} | 0.000 | 0.000 |
| nosupp | IIb | 0 | 800/8 | {'ok': 800} | 0.590 | 0.000 |
| nosupp | IIb | 1 | 800/8 | {'ok': 800} | 0.000 | 0.000 |
| nosupp | IIIn | 0 | 44/6 (NOT-TESTABLE) | {'access_reject': 976, 'ok': 44} | 1.000 | 0.000 |
| nosupp | IIIn | 1 | 44/6 (NOT-TESTABLE) | {'access_reject': 976, 'ok': 44} | 0.000 | 0.000 |
| nosupp | IIIl | 0 | 40/2 (NOT-TESTABLE) | {'ok': 40} | 1.000 | 0.000 |
| nosupp | IIIl | 1 | 40/2 (NOT-TESTABLE) | {'ok': 40} | 0.000 | 0.000 |
| recdecay | I | 0 | 386/34 | {'ok': 386} | 0.241 | 0.000 |
| recdecay | I | 1 | 386/34 | {'ok': 386} | 0.000 | 0.000 |
| recdecay | IIa | 0 | 800/548 | {'ok': 800} | 0.244 | 0.000 |
| recdecay | IIa | 1 | 800/521 | {'ok': 800} | 0.000 | 0.000 |
| recdecay | IIb | 0 | 800/8 | {'ok': 800} | 0.340 | 0.000 |
| recdecay | IIb | 1 | 796/8 | {'ok': 796, 'no_fit': 4} | 0.000 | 0.000 |
| recdecay | IIIn | 0 | 372/31 | {'ok': 372, 'access_reject': 648} | 1.000 | 0.000 |
| recdecay | IIIn | 1 | 372/31 | {'ok': 372, 'access_reject': 648} | 0.000 | 0.000 |
| recdecay | IIIl | 0 | 40/2 (NOT-TESTABLE) | {'ok': 40} | 1.000 | 0.000 |
| recdecay | IIIl | 1 | 40/2 (NOT-TESTABLE) | {'ok': 40} | 0.000 | 0.000 |

## Density rows (access 0): catch_in by level
| density | stratum | level | n/targets | catch_in | catch_in@0 (records only) | SC_any@128 |
|---|---|---|---|---|---|---|
| headline | I | R | 680/34 | 0.368 [0.276, 0.465] | 0.368 | 0.001 |
| headline | I | 0 | 680/34 | 0.368 [0.269, 0.466] | 0.368 | 0.001 |
| headline | I | 1 | 680/34 | 0.000 [0.000, 0.000] | 0.000 | 0.001 |
| headline | I | 2 | 680/34 | 0.000 [0.000, 0.000] | 0.000 | 0.001 |
| headline | I | 3 | 680/34 | 0.000 [0.000, 0.000] | 0.000 | 0.001 |
| headline | IIa | R | 800/601 | 0.981 [0.971, 0.990] | 0.981 | 0.000 |
| headline | IIa | 0 | 799/339 | 0.499 [0.464, 0.533] | 0.499 | 0.000 |
| headline | IIa | 1 | 779/203 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| headline | IIa | 2 | 779/203 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| headline | IIa | 3 | 779/203 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| headline | IIb | R | 800/8 | 0.948 [0.931, 0.963] | 0.948 | 0.000 |
| headline | IIb | 0 | 800/8 | 0.608 [0.445, 0.769] | 0.608 | 0.000 |
| headline | IIb | 1 | 796/8 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| headline | IIb | 2 | 796/8 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| headline | IIb | 3 | 796/8 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| headline | IIIn | R | 1020/51 | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| headline | IIIn | 0 | 1020/51 | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| headline | IIIn | 1 | 1020/51 | 0.977 [0.936, 0.999] | 0.059 | 0.000 |
| headline | IIIn | 2 | 1020/51 | 0.977 [0.935, 0.999] | 0.059 | 0.000 |
| headline | IIIn | 3 | 1020/51 | 0.977 [0.936, 0.999] | 0.059 | 0.000 |
| headline | IIIl | R | 40/2 (NOT-TESTABLE) | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| headline | IIIl | 0 | 40/2 (NOT-TESTABLE) | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| headline | IIIl | 1 | 40/2 (NOT-TESTABLE) | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| headline | IIIl | 2 | 40/2 (NOT-TESTABLE) | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| headline | IIIl | 3 | 40/2 (NOT-TESTABLE) | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | I | R | 620/31 | 0.381 [0.277, 0.484] | 0.381 | 0.000 |
| nosupp | I | 0 | 620/31 | 0.381 [0.274, 0.490] | 0.381 | 0.000 |
| nosupp | I | 1 | 620/31 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | I | 2 | 620/31 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | I | 3 | 620/31 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | IIa | R | 800/590 | 0.975 [0.964, 0.985] | 0.975 | 0.000 |
| nosupp | IIa | 0 | 800/351 | 0.351 [0.320, 0.385] | 0.351 | 0.000 |
| nosupp | IIa | 1 | 800/232 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | IIa | 2 | 800/232 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | IIa | 3 | 800/232 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | IIb | R | 800/8 | 0.935 [0.912, 0.958] | 0.935 | 0.000 |
| nosupp | IIb | 0 | 800/8 | 0.590 [0.441, 0.752] | 0.590 | 0.000 |
| nosupp | IIb | 1 | 800/8 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | IIb | 2 | 800/8 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | IIb | 3 | 800/8 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | IIIn | R | 1020/51 | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| nosupp | IIIn | 0 | 1020/51 | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| nosupp | IIIn | 1 | 1020/51 | 0.957 [0.897, 0.998] | 0.000 | 0.000 |
| nosupp | IIIn | 2 | 1020/51 | 0.957 [0.898, 0.997] | 0.000 | 0.000 |
| nosupp | IIIn | 3 | 1020/51 | 0.957 [0.897, 0.997] | 0.000 | 0.000 |
| nosupp | IIIl | R | 40/2 (NOT-TESTABLE) | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| nosupp | IIIl | 0 | 40/2 (NOT-TESTABLE) | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| nosupp | IIIl | 1 | 40/2 (NOT-TESTABLE) | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | IIIl | 2 | 40/2 (NOT-TESTABLE) | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| nosupp | IIIl | 3 | 40/2 (NOT-TESTABLE) | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | I | R | 386/34 | 0.345 [0.251, 0.443] | 0.345 | 0.000 |
| recdecay | I | 0 | 386/34 | 0.345 [0.250, 0.438] | 0.345 | 0.000 |
| recdecay | I | 1 | 386/34 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | I | 2 | 386/34 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | I | 3 | 386/34 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | IIa | R | 800/599 | 0.884 [0.863, 0.906] | 0.884 | 0.000 |
| recdecay | IIa | 0 | 800/548 | 0.244 [0.215, 0.274] | 0.244 | 0.000 |
| recdecay | IIa | 1 | 800/521 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | IIa | 2 | 800/521 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | IIa | 3 | 800/521 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | IIb | R | 800/8 | 0.801 [0.662, 0.910] | 0.801 | 0.000 |
| recdecay | IIb | 0 | 800/8 | 0.340 [0.264, 0.417] | 0.340 | 0.000 |
| recdecay | IIb | 1 | 796/8 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | IIb | 2 | 796/8 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | IIb | 3 | 796/8 | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | IIIn | R | 1020/51 | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| recdecay | IIIn | 0 | 1020/51 | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| recdecay | IIIn | 1 | 1020/51 | 0.635 [0.539, 0.733] | 0.000 | 0.000 |
| recdecay | IIIn | 2 | 1020/51 | 0.635 [0.539, 0.729] | 0.000 | 0.000 |
| recdecay | IIIn | 3 | 1020/51 | 0.635 [0.535, 0.729] | 0.000 | 0.000 |
| recdecay | IIIl | R | 40/2 (NOT-TESTABLE) | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| recdecay | IIIl | 0 | 40/2 (NOT-TESTABLE) | 1.000 [1.000, 1.000] | 1.000 | 0.000 |
| recdecay | IIIl | 1 | 40/2 (NOT-TESTABLE) | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | IIIl | 2 | 40/2 (NOT-TESTABLE) | 0.000 [0.000, 0.000] | 0.000 | 0.000 |
| recdecay | IIIl | 3 | 40/2 (NOT-TESTABLE) | 0.000 [0.000, 0.000] | 0.000 | 0.000 |

## Marker-budget sweep (headline, level 1, access 0): catch_in@K and SC_any@K
| stratum | catch_in@0 | catch_in@51 | catch_in@128 | catch_in@400 | SC_any@0 | SC_any@51 | SC_any@128 | SC_any@400 | SC_wrong@0 | SC_wrong@51 | SC_wrong@128 | SC_wrong@400 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| I | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.018 | 0.001 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIa | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIb | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIIn | 0.059 | 0.931 | 0.977 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIIl | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

## Independent-copy half-life sweep (headline, level 1, access 0): observed copy catch and analytic expectation
| stratum | obs T=260 / analytic | obs T=521 / analytic | obs T=1042 / analytic |
|---|---|---|---|
| I | 0.271 / 0.267 | 0.537 / 0.516 | 0.734 / 0.718 |
| IIa | 0.413 / 0.387 | 0.733 / 0.714 | 0.881 / 0.899 |
| IIb | 0.363 / 0.355 | 0.687 / 0.691 | 0.857 / 0.889 |
| IIIn | 0.734 / 0.753 | 0.967 / 0.961 | 0.994 / 0.996 |
| IIIl | 0.775 / 0.668 | 0.975 / 0.911 | 1.000 / 0.983 |

## DERIVED-NULL verification (LOCK sec 5): in-archive layers must be 0 where scope/inference arguments say so
checked 135 (density, stratum, level, access) groups; groups with a non-zero count where the derivation says 0: 0
max scope radius over ALL new violated constraints in ALL forgeries: 1 (the locked rule set has no constraint whose scope reaches beyond radius 1 of a single forged record; r = 2, 3 are therefore identical to r = 1 for the rule layer, DERIVED)

## PREDICTIONS (all CONJECTURE; thresholds fixed in LOCK sec 6)

### F1  random fakes caught >= 3x more often than careful (r = 1): in-archive catch_in; SURVIVED iff ratio >= 3 (or r1 = 0 < R) AND paired-bootstrap lower bound of (R - r1) > 0
- I: catch_in R = 0.368, r1 = 0.000, ratio = inf, diff 0.368 [0.268, 0.465] -> **SURVIVED**
- IIa: catch_in R = 0.981, r1 = 0.000, ratio = inf, diff 0.981 [0.971, 0.990] -> **SURVIVED**
- IIb: catch_in R = 0.948, r1 = 0.000, ratio = inf, diff 0.948 [0.932, 0.961] -> **SURVIVED**
- IIIn: catch_in R = 1.000, r1 = 0.977, ratio = 1.023, diff 0.023 [0.001, 0.064] -> **KILLED**
F1 overall: **MIXED**  (null expectation: ratio 1, difference 0)

### F2  careful (r = 1, no marker access) in-archive catch < 0.20 (Historian).  Scored only where the null is not derived 0 (IIIn); I, IIa, IIb are DERIVED-NULL (listed, not scored)
- I: DERIVED-NULL (not scored): observed catch_in 0.000 [0.000, 0.000]
- IIa: DERIVED-NULL (not scored): observed catch_in 0.000 [0.000, 0.000]
- IIb: DERIVED-NULL (not scored): observed catch_in 0.000 [0.000, 0.000]
- IIIn: catch_in 0.977 [0.937, 0.999] -> **KILLED**
- IIIl: NOT-TESTABLE (n/targets (40, 2))
F2 overall: **KILLED**  (null expectation: forger knowledge irrelevant, catch(r=1) = catch(R))

### F3  silent corruption > 0 for careful fakes (r = 1, in-archive, K = 128): SURVIVED iff SC_any lower 95% bound > 0.  Scored on I and IIIn; IIa, IIb, IIIl DERIVED-NULL (inference unaffected)
- I: SC_any 0.001 [0.000, 0.004] (1 forgeries with SC), SC_wrong 0.000 [0.000, 0.000] -> **KILLED**
- IIa: DERIVED-NULL (not scored): observed SC_any 0.000
- IIb: DERIVED-NULL (not scored): observed SC_any 0.000
- IIIn: SC_any 0.000 [0.000, 0.000] (0 forgeries with SC), SC_wrong 0.000 [0.000, 0.000] -> **KILLED**
- IIIl: DERIVED-NULL (not scored): observed SC_any 0.000
F3 overall: **KILLED**  (null expectation: 0)

### F4  detection rises with record density: random fakes (level R), catch_in headline vs recdecay; SURVIVED iff lower bound of (headline - recdecay) > 0 (strata I, IIa, IIb)
- I: headline 0.368 vs recdecay 0.345; diff 0.023 [-0.122, 0.159]; nosupp 0.381 -> **KILLED**
- IIa: headline 0.981 vs recdecay 0.884; diff 0.097 [0.074, 0.121]; nosupp 0.975 -> **SURVIVED**
- IIb: headline 0.948 vs recdecay 0.801; diff 0.146 [0.037, 0.279]; nosupp 0.935 -> **SURVIVED**
F4 overall: **MIXED**  (null expectation: difference 0)

### F5  (Philosopher) catch falls with r AND stays above 0 at r = 1 through the outer channels (markers, independent copy). (a) point estimates of catch_in non-increasing R >= 0 >= 1 >= 2 >= 3 and paired lower bound of (R - 3) > 0; (b) catch_all(r = 1) lower 95% bound > 0.  Scored on I, IIa, IIb, IIIn (IIIl NOT-TESTABLE if below floor)
- I: catch_in by r = [0.368, 0.368, 0.0, 0.0, 0.0] monotone=True; (R - r3) 0.368 [0.271, 0.468]; catch_all(r=1) 0.537 [0.500, 0.572] -> **SURVIVED**
- IIa: catch_in by r = [0.981, 0.499, 0.0, 0.0, 0.0] monotone=True; (R - r3) 0.981 [0.970, 0.990]; catch_all(r=1) 0.733 [0.702, 0.763] -> **SURVIVED**
- IIb: catch_in by r = [0.948, 0.608, 0.0, 0.0, 0.0] monotone=True; (R - r3) 0.948 [0.931, 0.963]; catch_all(r=1) 0.687 [0.626, 0.744] -> **SURVIVED**
- IIIn: catch_in by r = [1.0, 1.0, 0.977, 0.977, 0.977] monotone=True; (R - r3) 0.023 [0.001, 0.067]; catch_all(r=1) 0.997 [0.991, 1.000] -> **SURVIVED**
- IIIl: NOT-TESTABLE (floor: [(40, 2), (40, 2)]...)
F5 overall: **SURVIVED**  (null expectation: no fall with r; outer channels add 0)
