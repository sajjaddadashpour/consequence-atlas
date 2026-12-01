# forgery-v2 analysis output

rows: 94906

## Integrity
- true-record control rows: 15011; false alarms on any layer (rules or DNA K=128): 0 -> 0/15011 (95% upper bound 3/N = 0.0002)
- DERIVED-NULL checks (dispensations 0 for I/IIa/IIb/IIIn; chain 0 for IIa/IIb/IIIn; base 0 for V and I/II at r>=1; DNA-register 0 for I/II; kind IV flags only the target trio): violations = 0 
- scope radius of newly violated long-reach constraints (headline, r>=1): {('V', 1, 'dispC', 2): 53}

## Rules-only catch rate by layer (no DNA), headline; cluster-bootstrap 95% CI; n forgeries / targets
| kind | level | n / tgt | base | dispA* | dispB* | dispC | chain | base+dispC | base+chain | all | DNA-register K=128 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| I | R | 680 / 34 | 0.385 | 0.000 | 0.000 | 0.000 | 0.044 | 0.385 | 0.385 | 0.385 | 0.000 |
| I | 0 | 680 / 34 | 0.385 | 0.000 | 0.000 | 0.000 | 0.044 | 0.385 | 0.385 | 0.385 | 0.000 |
| I | 1 | 680 / 34 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| I | 2 | 680 / 34 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| I | 3 | 680 / 34 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIa | R | 800 / 592 | 0.990 | 0.000 | 0.000 | 0.000 | 0.000 | 0.990 | 0.990 | 0.990 | 0.000 |
| IIa | 0 | 800 / 336 | 0.484 | 0.000 | 0.000 | 0.000 | 0.000 | 0.484 | 0.484 | 0.484 | 0.000 |
| IIa | 1 | 781 / 217 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIa | 2 | 781 / 217 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIa | 3 | 781 / 217 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIb | R | 800 / 8 | 0.953 | 0.000 | 0.000 | 0.000 | 0.000 | 0.953 | 0.953 | 0.953 | 0.000 |
| IIb | 0 | 800 / 8 | 0.627 | 0.000 | 0.000 | 0.000 | 0.000 | 0.627 | 0.627 | 0.627 | 0.000 |
| IIb | 1 | 795 / 8 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIb | 2 | 795 / 8 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIb | 3 | 795 / 8 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIIn | R | 1020 / 51 | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| IIIn | 0 | 1020 / 51 | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| IIIn | 1 | 1020 / 51 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIIn | 2 | 1020 / 51 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| IIIn | 3 | 1020 / 51 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| V | R | 1840 / 92 | 0.770 | 0.004 | 0.036 | 0.039 | 0.282 | 0.783 | 0.770 | 0.783 | 1.000 |
| V | 0 | 1780 / 89 | 0.000 | 0.010 | 0.057 | 0.066 | 0.000 | 0.066 | 0.000 | 0.066 | 1.000 |
| V | 1 | 1780 / 89 | 0.000 | 0.000 | 0.030 | 0.030 | 0.000 | 0.030 | 0.000 | 0.030 | 1.000 |
| V | 2 | 1740 / 87 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 |
| V | 3 | 1740 / 87 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 |
\* dispA (2 rows) and dispB (6 rows) are below the 8-row floor: descriptive only.

no_fit counts (forger found no acceptable proposal in 200), headline: {('IIa', 1): 19, ('IIa', 2): 19, ('IIa', 3): 19, ('IIb', 1): 5, ('IIb', 2): 5, ('IIb', 3): 5, ('V', 0): 60, ('V', 1): 60, ('V', 2): 100, ('V', 3): 100}

## Other densities (r = 1): base / dispC / chain / base+dispC / all
- headline I: n (680, 34) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- headline IIa: n (781, 217) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- headline IIb: n (795, 8) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- headline IIIn: n (1020, 51) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- headline V: n (1780, 89) | 0.000 / 0.030 / 0.000 / 0.030 / 0.030
- nosupp I: n (620, 31) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- nosupp IIa: n (800, 231) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- nosupp IIb: n (800, 8) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- nosupp IIIn: n (1020, 51) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- nosupp V: n (1840, 92) | 0.000 / 0.021 / 0.000 / 0.021 / 0.021
- recdecay I: n (331, 34) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- recdecay IIa: n (800, 542) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- recdecay IIb: n (797, 8) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- recdecay IIIn: n (1020, 51) | 0.000 / 0.000 / 0.000 / 0.000 / 0.000
- recdecay V: n (1840, 92) | 0.000 / 0.024 / 0.059 / 0.024 / 0.083

## Kind V (altered parentage) at headline: DNA-vs-register catch by K (trio, t = 1)
- level R: K=16 0.950, K=20 0.970, K=32 0.995, K=51 1.000, K=128 1.000
- level 0: K=16 0.949, K=20 0.974, K=32 0.994, K=51 1.000, K=128 1.000
- level 1: K=16 0.950, K=20 0.973, K=32 0.993, K=51 0.999, K=128 1.000
- level 2: K=16 0.949, K=20 0.973, K=32 0.994, K=51 0.999, K=128 1.000
- level 3: K=16 0.949, K=20 0.973, K=32 0.994, K=51 0.999, K=128 1.000
- dispensation rows fired by r = 1 kind-V fakes (headline): {'m007_philip_ii_anna_austria': 20, 'm011_charles_ii_inner_austria_maria_anna_1551': 20, 'm019_manuel_i_maria_aragon': 13}

## F7 (CONJECTURE): combined_dispensations raise r = 1 rules-only catch of topological fakes (V and/or IIIn) by >= 0.05 (point) with paired lower 95% bound > 0, while kind I stays 0.000
- V: base 0.000, base+dispC 0.030; increment 0.030 [0.004, 0.066]; per-seed dispC 0.034 [0.022, 0.034] -> FAIL
- IIIn: base 0.000, base+dispC 0.000; increment 0.000 [0.000, 0.000]; per-seed dispC 0.000 [0.000, 0.000] -> FAIL
- kind I r = 1 dispC catch: 0.000 (DERIVED 0; must be 0.000)
- sensitivity V, without contested m025: increment 0.030 [0.004, 0.066] -> verdict unchanged
- sensitivity V, m019 coded as first cousins (Historian gloss): increment 0.033 [0.000, 0.075] -> verdict unchanged
F7: **KILLED**

## F8 (CONJECTURE): age-chain rules raise r = 1 rules-only catch of kind I above 0 (point > 0 and lower 95% bound > 0)
- kind I r = 1: base 0.000, base+chain 0.000, increment 0.000 [0.000, 0.000]; n/targets (680, 34)
- descriptive nosupp: chain 0.000 (n/targets (620, 31))
- descriptive recdecay: chain 0.000 (n/targets (331, 34))
- descriptive headline r = 2: chain 0.000
- descriptive headline r = 3: chain 0.000
- descriptive kind V r = 1 chain: 0.000
F8: **KILLED**

## Kind IV (misattributed paternity), DNA-vs-register trio check, error-free markers
| K | IV-unrelated | IV-brother | difference (paired, cluster over children) | outbred analytic unrel / brother | single-parent unrel / brother | t=2 unrel / brother |
|---|---|---|---|---|---|---|
| 16 | 0.966 | 0.778 | 0.188 [0.163, 0.215] | 0.964 / 0.793 | 0.859 / 0.610 | 0.858 / 0.446 |
| 20 | 0.988 | 0.839 | 0.149 [0.130, 0.169] | 0.984 / 0.860 | 0.914 / 0.673 | 0.929 / 0.543 |
| 32 | 0.999 | 0.958 | 0.041 [0.029, 0.053] | 0.999 / 0.957 | 0.973 / 0.828 | 0.988 / 0.776 |
| 51 | 1.000 | 0.991 | 0.009 [0.003, 0.016] | 1.000 / 0.993 | 0.993 / 0.948 | 1.000 / 0.952 |
| 128 | 1.000 | 1.000 | 0.000 [0.000, 0.000] | 1.000 / 1.000 | 1.000 / 0.998 | 1.000 / 1.000 |
power: unrelated (920, 46), brother (920, 46); per-seed median [IQR] K=20: unrelated 1.000 [0.978, 1.000], brother 0.837 [0.804, 0.870]
- empirical per-marker trio exclusion (unrelated, geometric MLE from first inconsistent marker, censored at 128): 0.1998
- empirical per-marker trio exclusion (brother, geometric MLE from first inconsistent marker, censored at 128): 0.0888
- F6 sub-criteria (diff >= 0.10 and lower bound > 0): {16: True, 20: True, 32: np.False_}; K=128 both > 0.99: True
F6: **MIXED**  (MIXED = some but not all of K = 16, 20, 32 pass)

## Background channel-disagreement floor (honest_error arm: 1% misattributed paternity per child, 46 children, unforged archive)
trees: 1000; share with >= 1 misattributed child: 0.385 (theory 1 - 0.99^46 = 0.370)
- K = 16: trees with >= 1 DNA-vs-register discrepancy 0.374 [0.349, 0.401] (outbred theory 0.360); per-seed 0.370 [0.340, 0.405]
- K = 20: trees with >= 1 DNA-vs-register discrepancy 0.381 [0.354, 0.406] (outbred theory 0.366); per-seed 0.370 [0.355, 0.420]
- K = 32: trees with >= 1 DNA-vs-register discrepancy 0.385 [0.360, 0.410] (outbred theory 0.370); per-seed 0.380 [0.360, 0.425]
- K = 51: trees with >= 1 DNA-vs-register discrepancy 0.385 [0.359, 0.411] (outbred theory 0.370); per-seed 0.380 [0.360, 0.425]
- K = 128: trees with >= 1 DNA-vs-register discrepancy 0.385 [0.360, 0.411] (outbred theory 0.370); per-seed 0.380 [0.360, 0.425]
F9 (K = 128 share >= 0.30): **SURVIVED** (0.385 [0.360, 0.411]). Label: background rate of channel disagreement in an unforged archive, NOT a false-alarm rate.

## True false alarms from genotyping error (biologically accurate record)
- eps = 0.01, tolerance t = 1: trees flagged K=16 0.994, K=20 0.998, K=32 1.000, K=51 1.000, K=128 1.000; per-child K=16 0.1858, K=20 0.2249, K=32 0.3349, K=51 0.4793, K=128 0.8039
- eps = 0.01, tolerance t = 2: trees flagged K=16 0.480, K=20 0.637, K=32 0.898, K=51 0.994, K=128 1.000; per-child K=16 0.0165, K=20 0.0260, K=32 0.0609, K=51 0.1353, K=128 0.4802
- eps = 0.01, tolerance t = 3: trees flagged K=16 0.050, K=20 0.079, K=32 0.278, K=51 0.661, K=128 1.000; per-child K=16 0.0011, K=20 0.0018, K=32 0.0076, K=51 0.0270, K=128 0.2191
- eps = 0.05, tolerance t = 1: trees flagged K=16 1.000, K=20 1.000, K=32 1.000, K=51 1.000, K=128 1.000; per-child K=16 0.6344, K=20 0.7160, K=32 0.8658, K=51 0.9601, K=128 0.9997
- eps = 0.05, tolerance t = 2: trees flagged K=16 1.000, K=20 1.000, K=32 1.000, K=51 1.000, K=128 1.000; per-child K=16 0.2530, K=20 0.3458, K=32 0.5892, K=51 0.8248, K=128 0.9966
- eps = 0.05, tolerance t = 3: trees flagged K=16 0.947, K=20 0.988, K=32 1.000, K=51 1.000, K=128 1.000; per-child K=16 0.0689, K=20 0.1179, K=32 0.3071, K=51 0.6073, K=128 0.9860
- eps = 0 control: the honest-arm trees without misattribution show 0 flags in 615 trees -> 0/615 (95% upper bound 3/N = 0.0049)
