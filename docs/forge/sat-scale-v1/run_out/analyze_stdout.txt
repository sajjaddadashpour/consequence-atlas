## Verdicts

- P1: **INCONCLUSIVE**
- P2: **SURVIVED**
- P3: **SURVIVED**
- P4: **KILLED**

### Instance filter (Cadical153, 300 s wall cap)

| n | candidates | SAT | UNSAT | UNDECIDED (dropped) | selected |
|---|---|---|---|---|---|
| 50 | 73 | 50 | 23 | 0 | 50 |
| 100 | 92 | 50 | 42 | 0 | 50 |
| 150 | 104 | 50 | 54 | 0 | 50 |
| 200 | 100 | 50 | 50 | 0 | 50 |
| 250 | 113 | 50 | 63 | 0 | 50 |
| 300 | 115 | 50 | 64 | 1 | 50 |

### hard set, annealing (FMS): steps

| n | N | median | IQR (q1–q3) | failures (cap hit) | median wall s |
|---|---|---|---|---|---|
| 50 | 50 | 988 | 316 – 3202 | 0/50 | 0.000201 |
| 100 | 50 | 5564 | 1313 – 1.336e+04 | 0/50 | 0.00101 |
| 150 | 50 | 7848 | 4010 – 4.073e+04 | 0/50 | 0.00307 |
| 200 | 50 | 1.611e+04 | 5678 – 5.168e+04 | 0/50 | 0.00739 |
| 250 | 50 | 5.22e+04 | 2.172e+04 – 1.434e+05 | 0/50 | 0.0218 |
| 300 | 50 | 6.946e+04 | 3.25e+04 – 3.614e+05 | 0/50 | 0.0269 |

Fit: ΔAIC(P−E) = -1.35; held-out residual at n=300 (ln units): E -0.558, P +0.272; **verdict: INCONCLUSIVE**; exp rate 0.0164/var (cost doubles every 42.3 vars), poly exponent 2.33; bootstrap {'EXPONENTIAL': 27, 'POLYNOMIAL': 14, 'INCONCLUSIVE': 959}

### hard set, CDCL (Minisat22): conflicts

| n | N | median | IQR (q1–q3) | failures (cap hit) | median wall s |
|---|---|---|---|---|---|
| 50 | 50 | 38 | 13.75 – 55.75 | 0/50 | 8.06e-05 |
| 100 | 50 | 182.5 | 92.75 – 270 | 0/50 | 0.000525 |
| 150 | 50 | 1298 | 671.8 – 2269 | 0/50 | 0.00848 |
| 200 | 50 | 9433 | 1735 – 1.818e+04 | 0/50 | 0.0779 |
| 250 | 50 | 6.188e+04 | 2.919e+04 – 1.463e+05 | 0/50 | 0.681 |
| 300 | 50 | 4.956e+05 | 1.475e+05 – 1.495e+06 | 0/50 | 5.5 |

Fit: ΔAIC(P−E) = 24.64; held-out residual at n=300 (ln units): E +0.253, P +2.120; **verdict: EXPONENTIAL**; exp rate 0.0382/var (cost doubles every 18.1 vars), poly exponent 5.17; bootstrap {'EXPONENTIAL': 991, 'POLYNOMIAL': 0, 'INCONCLUSIVE': 9}

### planted set, annealing (FMS): steps

| n | N | median | IQR (q1–q3) | failures (cap hit) | median wall s |
|---|---|---|---|---|---|
| 50 | 50 | 177 | 109.2 – 418.5 | 0/50 | 6.42e-05 |
| 100 | 50 | 548 | 301.8 – 868.8 | 0/50 | 0.000153 |
| 150 | 50 | 842 | 560.8 – 1742 | 0/50 | 0.00027 |
| 200 | 50 | 1466 | 918.5 – 2053 | 0/50 | 0.000418 |
| 250 | 50 | 1525 | 1072 – 1912 | 0/50 | 0.000413 |
| 300 | 50 | 2010 | 1337 – 3256 | 0/50 | 0.000682 |

Fit: ΔAIC(P−E) = -12.43; held-out residual at n=300 (ln units): E -0.549, P -0.114; **verdict: POLYNOMIAL**; exp rate 0.0090/var (cost doubles every 76.9 vars), poly exponent 1.35; bootstrap {'EXPONENTIAL': 0, 'POLYNOMIAL': 343, 'INCONCLUSIVE': 657}

### planted set, CDCL (Minisat22): conflicts

| n | N | median | IQR (q1–q3) | failures (cap hit) | median wall s |
|---|---|---|---|---|---|
| 50 | 50 | 16 | 5.25 – 29.25 | 0/50 | 3.92e-05 |
| 100 | 50 | 41.5 | 19.25 – 85 | 0/50 | 0.000129 |
| 150 | 50 | 158 | 52.25 – 273.2 | 0/50 | 0.000511 |
| 200 | 50 | 306 | 99.25 – 710.8 | 0/50 | 0.00124 |
| 250 | 50 | 944.5 | 309.2 – 2218 | 0/50 | 0.00786 |
| 300 | 50 | 3774 | 1258 – 1.166e+04 | 0/50 | 0.0436 |

Fit: ΔAIC(P−E) = 14.67; held-out residual at n=300 (ln units): E +0.363, P +1.346; **verdict: EXPONENTIAL**; exp rate 0.0213/var (cost doubles every 32.5 vars), poly exponent 2.90; bootstrap {'EXPONENTIAL': 527, 'POLYNOMIAL': 0, 'INCONCLUSIVE': 473}

### Revealed-records arm (annealing steps; paired by instance; random-fix arm = same instance, same k variables, random values, resampled until CDCL-confirmed SAT)

| n | fraction | k | N true | paired N | median true | median random | share paired true<rand | Wilcoxon p (1-sided) | cell |
|---|---|---|---|---|---|---|---|---|---|
| 50 | 0.1 | 5 | 50 | 50 | 270 | 256.5 | 0.50 | 0.332 | FAIL |
| 50 | 0.25 | 12 | 50 | 16 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 50 | 0.5 | 25 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 100 | 0.1 | 10 | 50 | 30 | 1378 | 1446 | 0.57 | 0.492 | NS |
| 100 | 0.25 | 25 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 100 | 0.5 | 50 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 150 | 0.1 | 15 | 50 | 10 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 150 | 0.25 | 37 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 150 | 0.5 | 75 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 200 | 0.1 | 20 | 50 | 1 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 200 | 0.25 | 50 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 200 | 0.5 | 100 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 250 | 0.1 | 25 | 50 | 1 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 250 | 0.25 | 62 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 250 | 0.5 | 125 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 300 | 0.1 | 30 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 300 | 0.25 | 75 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |
| 300 | 0.5 | 150 | 50 | 0 | – | – | – | – | UNAVAILABLE (<20 paired; control not constructible) |

Bonferroni α = 0.05/2 = 0.025. Evaluable cells 2/18.

Secondary (CDCL conflicts, both arms censored at the 20,000-conflict screening cap):

| n | f | paired | median true | median random | p (1-sided) |
|---|---|---|---|---|---|
| 50 | 0.1 | 50 | 5 | 5 | 0.293 |
| 100 | 0.1 | 30 | 12 | 10 | 0.923 |

### Random-fix draws: UNSAT share and resamples (per size, fraction; pooled over instances)

| n | f | instances | instances with accepted SAT draw | total draws | trivially UNSAT (empty clause) | UNSAT (CDCL-proved) | undecided at 20k conflicts | UNSAT share of draws | mean draws per accepted instance |
|---|---|---|---|---|---|---|---|---|---|
| 50 | 0.1 | 50 | 50 | 632 | 28 | 554 | 0 | 0.921 | 12.6 |
| 50 | 0.25 | 50 | 16 | 8345 | 2055 | 6274 | 0 | 0.998 | 96.6 |
| 50 | 0.5 | 50 | 0 | 10000 | 9551 | 449 | 0 | 1.000 | – |
| 100 | 0.1 | 50 | 30 | 5913 | 189 | 5694 | 0 | 0.995 | 63.8 |
| 100 | 0.25 | 50 | 0 | 10000 | 5522 | 4478 | 0 | 1.000 | – |
| 100 | 0.5 | 50 | 0 | 10000 | 9993 | 7 | 0 | 1.000 | – |
| 150 | 0.1 | 50 | 10 | 8873 | 649 | 8214 | 0 | 0.999 | 87.3 |
| 150 | 0.25 | 50 | 0 | 10000 | 6493 | 3507 | 0 | 1.000 | – |
| 150 | 0.5 | 50 | 0 | 10000 | 10000 | 0 | 0 | 1.000 | – |
| 200 | 0.1 | 50 | 1 | 9933 | 1090 | 8842 | 0 | 1.000 | 133.0 |
| 200 | 0.25 | 50 | 0 | 10000 | 8005 | 1995 | 0 | 1.000 | – |
| 200 | 0.5 | 50 | 0 | 10000 | 10000 | 0 | 0 | 1.000 | – |
| 250 | 0.1 | 50 | 1 | 9862 | 1044 | 8817 | 0 | 1.000 | 62.0 |
| 250 | 0.25 | 50 | 0 | 10000 | 8513 | 1487 | 0 | 1.000 | – |
| 250 | 0.5 | 50 | 0 | 10000 | 10000 | 0 | 0 | 1.000 | – |
| 300 | 0.1 | 50 | 0 | 10000 | 1490 | 8510 | 0 | 1.000 | – |
| 300 | 0.25 | 50 | 0 | 10000 | 9223 | 777 | 0 | 1.000 | – |
| 300 | 0.5 | 50 | 0 | 10000 | 10000 | 0 | 0 | 1.000 | – |

### Densities left after fixing (mean over instances; per free variable; 3-clause density of the untouched instance is 4.27)

| n | f | free vars | arm | mean 2-clause density | mean 3-clause density | mean 1-clause count |
|---|---|---|---|---|---|---|
| 50 | 0.1 | 45 | true (N=50) | 0.511 | 3.431 | 0.58 |
| 50 | 0.1 | 45 | rand (N=50) | 0.528 | 3.431 | 0.54 |
| 50 | 0.25 | 38 | true (N=50) | 1.074 | 2.431 | 4.14 |
| 50 | 0.25 | 38 | rand (N=16) | 1.123 | 2.408 | 3.62 |
| 50 | 0.5 | 25 | true (N=50) | 1.435 | 1.006 | 12.72 |
| 100 | 0.1 | 90 | true (N=50) | 0.514 | 3.456 | 1.64 |
| 100 | 0.1 | 90 | rand (N=30) | 0.532 | 3.454 | 1.43 |
| 100 | 0.25 | 75 | true (N=50) | 1.095 | 2.374 | 9.94 |
| 100 | 0.5 | 50 | true (N=50) | 1.447 | 1.056 | 25.06 |
| 150 | 0.1 | 135 | true (N=50) | 0.521 | 3.455 | 2.30 |
| 150 | 0.1 | 135 | rand (N=10) | 0.513 | 3.492 | 2.10 |
| 150 | 0.25 | 113 | true (N=50) | 1.049 | 2.426 | 13.66 |
| 150 | 0.5 | 75 | true (N=50) | 1.417 | 1.064 | 38.58 |
| 200 | 0.1 | 180 | true (N=50) | 0.521 | 3.444 | 3.68 |
| 200 | 0.1 | 180 | rand (N=1) | 0.550 | 3.328 | 2.00 |
| 200 | 0.25 | 150 | true (N=50) | 1.089 | 2.374 | 19.26 |
| 200 | 0.5 | 100 | true (N=50) | 1.412 | 1.063 | 49.94 |
| 250 | 0.1 | 225 | true (N=50) | 0.520 | 3.454 | 3.92 |
| 250 | 0.1 | 225 | rand (N=1) | 0.551 | 3.444 | 5.00 |
| 250 | 0.25 | 188 | true (N=50) | 1.053 | 2.395 | 21.68 |
| 250 | 0.5 | 125 | true (N=50) | 1.443 | 1.051 | 61.40 |
| 300 | 0.1 | 270 | true (N=50) | 0.507 | 3.461 | 5.70 |
| 300 | 0.25 | 225 | true (N=50) | 1.070 | 2.415 | 28.18 |
| 300 | 0.5 | 150 | true (N=50) | 1.431 | 1.045 | 74.96 |

### True-answer-fix arm: annealing median steps (all instances; context, not a decision)

| n | f=0 (hard set) | f=0.1 | f=0.25 | f=0.5 |
|---|---|---|---|---|
| 50 | 988 | 270 | 104.5 | 28.5 |
| 100 | 5564 | 1216 | 311 | 62 |
| 150 | 7848 | 1870 | 507 | 107.5 |
| 200 | 1.611e+04 | 2768 | 558.5 | 129.5 |
| 250 | 5.22e+04 | 4832 | 981.5 | 197.5 |
| 300 | 6.946e+04 | 6435 | 892.5 | 200.5 |
