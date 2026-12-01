# Arm HB v2: seeds [20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39] (errors []); capped []

## Headline (N = 14, per-parent rule unless trio, MW = off, s = 1, nu = eps = 0)
A2a k_tree (per-parent; >400 coded 401): 100.0 [80.0, 128.0] (n=20) vs bar 200 -> SURVIVED
Links: scored 89 of 92 (pinned by dates alone 3; true parent cut by the rule 0); false candidates per link 6.0 [4.8, 9.0] (n=92); capped (k_link > 400) cells 0
A2b excess k95_link - k0_link (median over links) 6.4 [-3.0, 18.0] (n=89) vs 0 -> SURVIVED; k0 38.0 [35.0, 39.0] (n=89); k95 44.0 [33.5, 53.5] (n=89)
B1 ratio k95/k0 (median over links) 1.191 [0.900, 1.469] (n=89) vs 1.2; Spearman(k_link - k0, kin) per-seed 0.205 [0.158, 0.291] (n=20) -> KILLED
v1-form per-seed k95 over links: 50.0 [47.8, 54.0] (n=20) (v1 bar 51/62, descriptive)
B1' (trio, rates 0.28125/0.1875): children scored 46 (true pair cut 0, pinned by dates 0); k0 28.0 [27.0, 28.0] (n=46); k95 29.0 [24.5, 32.4] (n=46); excess 1.7 [-2.6, 5.1] (n=46); Spearman 0.145 [-0.009, 0.234] (n=20); capped cells 0 -> SURVIVED
B1' per-parent sensitivity (0.21875/0.125): excess 9.1 [1.5, 20.8] (n=46); Spearman 0.208 [0.102, 0.290] (n=20) -> SURVIVED (descriptive)

## N sweep (ASSUMED; headline N = 14). N = 0 is pure time order, descriptive only
| N | A2a k_tree | A2b excess | B1 ratio / Spearman | B1' excess / Spearman | median pairs | true pairs cut | k_tree trio | UT@51 / UT@400 (per-parent) |
|---|---|---|---|---|---|---|---|---|
| 0 | 128 [121, 136] (n=20) | 11.2 [0.5, 26.0] (n=90) | 1.27 [1.01, 1.72] (n=90) / 0.304 [0.200, 0.348] (n=20) | 2.5 [-1.2, 8.2] (n=46) / 0.155 [0.046, 0.354] (n=20) | 91 | 0 | 51 [40, 51] (n=20) | 38.0 [35.0, 40.0] (n=20) / 46.0 [46.0, 46.0] (n=20) |
| 12 | 100 [80, 128] (n=20) | 7.3 [-3.0, 18.3] (n=89) | 1.19 [0.90, 1.50] (n=89) / 0.249 [0.183, 0.330] (n=20) | 2.0 [-1.7, 7.4] (n=46) / 0.165 [0.038, 0.275] (n=20) | 57 | 0 | 51 [40, 51] (n=20) | 41.0 [40.0, 42.2] (n=20) / 46.0 [46.0, 46.0] (n=20) |
| 13 | 100 [80, 128] (n=20) | 7.3 [-3.0, 18.0] (n=89) | 1.19 [0.90, 1.50] (n=89) / 0.216 [0.177, 0.342] (n=20) | 1.7 [-1.8, 5.1] (n=46) / 0.173 [0.017, 0.262] (n=20) | 54 | 0 | 51 [40, 51] (n=20) | 41.0 [40.8, 42.2] (n=20) / 46.0 [46.0, 46.0] (n=20) |
| 14 | 100 [80, 128] (n=20) | 6.4 [-3.0, 18.0] (n=89) | 1.19 [0.90, 1.47] (n=89) / 0.205 [0.158, 0.291] (n=20) | 1.7 [-2.6, 5.1] (n=46) / 0.145 [-0.009, 0.234] (n=20) | 54 | 0 | 51 [40, 51] (n=20) | 42.0 [41.0, 43.0] (n=20) / 46.0 [46.0, 46.0] (n=20) |
| 16 | 100 [80, 128] (n=20) | 6.3 [-3.0, 17.1] (n=89) | 1.18 [0.90, 1.45] (n=89) / 0.218 [0.167, 0.316] (n=20) | 1.6 [-1.9, 5.1] (n=46) / 0.147 [0.032, 0.251] (n=20) | 54 | 0 | 46 [40, 51] (n=20) | 42.0 [41.0, 43.0] (n=20) / 46.0 [46.0, 46.0] (n=20) |
A2a: N14 SURVIVED; N12/13/16 {12: 'SURVIVED', 13: 'SURVIVED', 16: 'SURVIVED'} -> final SURVIVED
A2b: N14 SURVIVED; N12/13/16 {12: 'SURVIVED', 13: 'SURVIVED', 16: 'SURVIVED'} -> final SURVIVED
B1: N14 KILLED; N12/13/16 {12: 'KILLED', 13: 'KILLED', 16: 'KILLED'} -> final KILLED
B1p: N14 SURVIVED; N12/13/16 {12: 'SURVIVED', 13: 'SURVIVED', 16: 'SURVIVED'} -> final SURVIVED

## Unsolved share (non-unique, unique-but-wrong and empty all count as unsolved; no solver caps exist in HB)
N14 k=51: unsolved 0.087 [0.065, 0.109] (n=20); UBW 0.0 [0.0, 0.0] (n=20); EMPTY 0.0 [0.0, 0.0] (n=20)
N14 k=400: unsolved 0.000 [0.000, 0.000] (n=20); UBW 0.0 [0.0, 0.0] (n=20); EMPTY 0.0 [0.0, 0.0] (n=20)
N14_trio k=51: unsolved 0.000 [0.000, 0.000] (n=20); UBW 0.0 [0.0, 0.0] (n=20); EMPTY 0.0 [0.0, 0.0] (n=20)
N14_trio k=400: unsolved 0.000 [0.000, 0.000] (n=20); UBW 0.0 [0.0, 0.0] (n=20); EMPTY 0.0 [0.0, 0.0] (n=20)

## Full siblings of the true parent as candidates (N = 14, per-parent; reads the tree: diagnostic, labelled)
links with >= 1 full-sib candidate after S1: 10 of 92 (10 sib candidates); per-marker exclusion rate, sibs 0.0600 [0.0569, 0.0624] (n=20) vs unrelated (phi = 0) candidates 0.1218 [0.1189, 0.1225] (n=20); median k to exclude every sib 11.8 [8.4, 16.5] (n=20); links whose hardest candidate is a sib 4.0 [3.0, 5.0] (n=20)

## Cost of record gaps (N = 14)
links whose child birth is blank (rule cannot run): 0; links with >= 1 false candidate whose birth is blank: 46 (46 candidate slots); gap-limited links (hardest candidate has a blank birth), per seed 3.5 [2.8, 5.5] (n=20)
nosupp: k_tree 401 [401, 401] (n=20); trio 51 [51, 64] (n=20); median pairs (seed 20) 120; true pairs cut 0; links blank-child 10; links with blank-birth false candidate 92; UT@400 37.0 [37.0, 37.0] (n=20); lost births 0.0 [0.0, 0.0] (n=20)
ranges_blank: k_tree 401 [401, 401] (n=20); trio 51 [40, 51] (n=20); median pairs (seed 20) 60; true pairs cut 0; links blank-child 2; links with blank-birth false candidate 72; UT@400 45.0 [45.0, 45.0] (n=20); lost births 0.0 [0.0, 0.0] (n=20)
alt_contested: k_tree 100 [80, 128] (n=20); trio 51 [40, 51] (n=20); median pairs (seed 20) 54; true pairs cut 0; links blank-child 0; links with blank-birth false candidate 46; UT@400 46.0 [46.0, 46.0] (n=20); lost births 0.0 [0.0, 0.0] (n=20)
unc_blank: k_tree 401 [401, 401] (n=20); trio 51 [40, 51] (n=20); median pairs (seed 20) 80; true pairs cut 0; links blank-child 2; links with blank-birth false candidate 92; UT@400 45.0 [45.0, 45.0] (n=20); lost births 0.0 [0.0, 0.0] (n=20)
unc_widen: k_tree 100 [80, 128] (n=20); trio 51 [40, 51] (n=20); median pairs (seed 20) 54; true pairs cut 0; links blank-child 0; links with blank-birth false candidate 46; UT@400 46.0 [46.0, 46.0] (n=20); lost births 0.0 [0.0, 0.0] (n=20)
recdecay: k_tree 401 [401, 401] (n=20); trio 80 [64, 100] (n=20); median pairs (seed 20) 1248; true pairs cut 0; links blank-child 50; links with blank-birth false candidate 92; UT@400 10.5 [8.0, 13.0] (n=20); lost births 39.0 [36.0, 40.0] (n=20)
v1rule: k_tree 401 [401, 401] (n=20); trio 72 [64, 85] (n=20); median pairs (seed 20) 275; true pairs cut 0; links blank-child 10; links with blank-birth false candidate 92; UT@400 13.0 [13.0, 13.0] (n=20); lost births 0.0 [0.0, 0.0] (n=20)
decay: k_tree 401 [401, 401] (n=20); median pairs (seed 20) 54; true pairs cut 0; links blank-child 0; links with blank-birth false candidate 46; UT@400 12.0 [11.0, 14.2] (n=20); lost births 0.0 [0.0, 0.0] (n=20)
decay_recdecay: k_tree 401 [401, 401] (n=20); median pairs (seed 20) 1248; true pairs cut 0; links blank-child 50; links with blank-birth false candidate 92; UT@400 2.0 [1.0, 2.2] (n=20); lost births 39.0 [36.0, 40.0] (n=20)
verdicts under alt_contested (sensitivity, not scored): {'A2a': 'SURVIVED', 'A2b': 'SURVIVED', 'B1': 'KILLED', 'B1p': 'SURVIVED'}
verdicts under unc_blank (sensitivity, not scored): {'A2a': 'KILLED', 'A2b': 'SURVIVED', 'B1': 'KILLED', 'B1p': 'SURVIVED'}
verdicts under unc_widen (sensitivity, not scored): {'A2a': 'SURVIVED', 'A2b': 'SURVIVED', 'B1': 'KILLED', 'B1p': 'SURVIVED'}
verdicts under ranges_blank (sensitivity, not scored): {'A2a': 'KILLED', 'A2b': 'SURVIVED', 'B1': 'SURVIVED', 'B1p': 'SURVIVED'}
verdicts under nosupp (sensitivity, not scored): {'A2a': 'KILLED', 'A2b': 'SURVIVED', 'B1': 'SURVIVED', 'B1p': 'SURVIVED'}
verdicts under recdecay (sensitivity, not scored): {'A2a': 'KILLED', 'A2b': 'SURVIVED', 'B1': 'SURVIVED', 'B1p': 'SURVIVED'}

# Arm K-open v2: seeds [20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39] (errors []); capped []
m = 0.0: UT@51 depth 0 0.645 [0.558, 0.701] (n=20), depth 24 0.924 [0.895, 0.942] (n=20); delta(0-24) -0.302 [-0.346, -0.195] (n=20); max|dev| 0.337 [0.291, 0.372] (n=20); mean kinship(true father, false fathers) depth 0 0.1281 [0.1270, 0.1310] (n=20), depth 24 0.0000 [0.0000, 0.0000] (n=20); k95 depth 0 70.5 [67.8, 73.2] (n=20), depth 24 50.5 [48.8, 52.0] (n=20); native children at depth 12 86.0 [86.0, 86.0] (n=20)
   per-depth median UT@51: 0.645 0.663 0.709 0.651 0.663 0.709 0.703 0.744 0.733 0.738 0.750 0.721 0.773 0.779 0.814 0.814 0.797 0.820 0.843 0.860 0.855 0.872 0.884 0.872 0.924
m = 0.2: UT@51 depth 0 0.895 [0.849, 0.907] (n=20), depth 24 0.932 [0.898, 0.948] (n=20); delta(0-24) -0.037 [-0.094, 0.006] (n=20); max|dev| 0.127 [0.096, 0.165] (n=20); mean kinship(true father, false fathers) depth 0 0.0094 [0.0083, 0.0109] (n=20), depth 24 0.0000 [0.0000, 0.0000] (n=20); k95 depth 0 52.5 [50.8, 55.5] (n=20), depth 24 50.0 [48.0, 52.0] (n=20); native children at depth 12 68.0 [66.8, 70.2] (n=20)
   per-depth median UT@51: 0.895 0.888 0.867 0.886 0.867 0.891 0.889 0.878 0.880 0.892 0.894 0.877 0.886 0.880 0.889 0.875 0.891 0.867 0.878 0.895 0.869 0.887 0.895 0.912 0.932
m = 0.05: UT@51 depth 0 0.802 [0.779, 0.826] (n=20), depth 24 0.921 [0.896, 0.942] (n=20); delta(0-24) -0.130 [-0.159, -0.070] (n=20); max|dev| 0.178 [0.158, 0.216] (n=20); mean kinship(true father, false fathers) depth 0 0.0439 [0.0418, 0.0488] (n=20), depth 24 0.0000 [0.0000, 0.0000] (n=20); k95 depth 0 60.5 [57.8, 62.0] (n=20), depth 24 50.0 [48.0, 52.0] (n=20); native children at depth 12 82.5 [80.8, 83.2] (n=20)
   per-depth median UT@51: 0.802 0.829 0.806 0.804 0.821 0.817 0.819 0.817 0.831 0.817 0.828 0.824 0.800 0.828 0.826 0.835 0.840 0.843 0.860 0.848 0.879 0.877 0.888 0.890 0.921
A1a-open: SURVIVED (open delta -0.037 vs -0.05 (closed -0.302)); v1 strict criterion (max |dev| <= 0.05) in the open arm: KILLED; m = 0.05 sensitivity delta -0.130 [-0.159, -0.070] (n=20)

# Arm D2: seeds completed [10, 11, 12, 13, 14, 15, 16, 17] (8/10); records 3552; errors 0; exact caps 161; D* caps 1; budget stop True

## Arm D2, headline counting (non-unique, exact-capped, D*-capped and D*-unsolved all = unsolved)
| config | g | q | n instances | unsolved per-seed median [IQR] | excess over q=0 control |
|---|---|---|---|---|---|
| C1 | 3 | 0.095 | 48 | 0.333 [0.333, 0.542] (n=8) | -0.083 [-0.167, 0.000] (n=8) |
| C1 | 5 | 0.153 | 48 | 0.500 [0.500, 0.542] (n=8) | 0.000 [0.000, 0.000] (n=8) |
| C1 | 6 | 0.181 | 48 | 0.500 [0.500, 0.542] (n=8) | 0.000 [0.000, 0.000] (n=8) |
| C1 | 9 | 0.259 | 48 | 0.333 [0.167, 0.375] (n=8) | -0.167 [-0.333, -0.083] (n=8) |
| C1 | 11 | 0.306 | 48 | 0.417 [0.333, 0.667] (n=8) | -0.167 [-0.167, 0.250] (n=8) |
| C1 | 12 | 0.329 | 48 | 0.667 [0.500, 0.667] (n=8) | 0.167 [0.000, 0.250] (n=8) |
| C1 | 15 | 0.393 | 48 | 0.917 [0.792, 1.000] (n=8) | 0.500 [0.250, 0.500] (n=8) |
| C1 | 18 | 0.45 | 48 | 0.833 [0.792, 1.000] (n=8) | 0.333 [0.292, 0.500] (n=8) |
| C1 | 21 | 0.503 | 48 | 1.000 [1.000, 1.000] (n=8) | 0.500 [0.458, 0.500] (n=8) |
| C1 | 25 | 0.565 | 24 | 1.000 [1.000, 1.000] (n=8) | 0.500 [0.500, 0.500] (n=8) |
| C1n | 3 | 0.181 | 48 | 0.500 [0.500, 0.542] (n=8) | 0.000 [0.000, 0.000] (n=8) |
| C1n | 5 | 0.283 | 48 | 0.333 [0.333, 0.500] (n=8) | -0.167 [-0.167, 0.042] (n=8) |
| C1n | 6 | 0.329 | 48 | 0.667 [0.500, 0.667] (n=8) | 0.167 [0.000, 0.250] (n=8) |
| C1n | 9 | 0.45 | 48 | 0.833 [0.792, 1.000] (n=8) | 0.333 [0.292, 0.500] (n=8) |
| C1n | 11 | 0.519 | 48 | 1.000 [1.000, 1.000] (n=8) | 0.500 [0.500, 0.500] (n=8) |
| C1n | 12 | 0.55 | 24 | 1.000 [1.000, 1.000] (n=8) | 0.500 [0.500, 0.500] (n=8) |
| C1n | 15 | 0.631 | 0 | n/a | n/a |
| C1n | 18 | 0.698 | 0 | n/a | n/a |
| C1n | 21 | 0.753 | 0 | n/a | n/a |
| C1n | 25 | 0.81 | 0 | n/a | n/a |
| C2 | 3 | 0.009 | 48 | 0.500 [0.500, 0.500] (n=8) | 0.000 [0.000, 0.000] (n=8) |
| C2 | 5 | 0.023 | 48 | 0.500 [0.500, 0.500] (n=8) | 0.000 [0.000, 0.000] (n=8) |
| C2 | 6 | 0.033 | 48 | 0.500 [0.500, 0.500] (n=8) | 0.000 [0.000, 0.000] (n=8) |
| C2 | 9 | 0.067 | 48 | 0.500 [0.500, 0.667] (n=8) | 0.083 [0.000, 0.167] (n=8) |
| C2 | 11 | 0.094 | 48 | 0.333 [0.333, 0.542] (n=8) | -0.083 [-0.167, 0.000] (n=8) |
| C2 | 12 | 0.108 | 48 | 0.333 [0.333, 0.542] (n=8) | -0.083 [-0.167, 0.000] (n=8) |
| C2 | 15 | 0.154 | 48 | 0.500 [0.500, 0.542] (n=8) | 0.000 [0.000, 0.000] (n=8) |
| C2 | 18 | 0.203 | 48 | 0.333 [0.333, 0.375] (n=8) | -0.167 [-0.167, -0.167] (n=8) |
| C2 | 21 | 0.253 | 48 | 0.417 [0.333, 0.542] (n=8) | 0.000 [-0.167, 0.042] (n=8) |
| C2 | 25 | 0.319 | 48 | 0.583 [0.458, 0.667] (n=8) | 0.083 [-0.167, 0.250] (n=8) |
| C2n | 3 | 0.017 | 48 | 0.500 [0.500, 0.500] (n=8) | 0.000 [0.000, 0.000] (n=8) |
| C2n | 5 | 0.043 | 48 | 0.500 [0.500, 0.542] (n=8) | 0.000 [0.000, 0.042] (n=8) |
| C2n | 6 | 0.06 | 48 | 0.500 [0.500, 0.542] (n=8) | 0.000 [0.000, 0.167] (n=8) |
| C2n | 9 | 0.117 | 48 | 0.500 [0.333, 0.542] (n=8) | 0.000 [-0.042, 0.000] (n=8) |
| C2n | 11 | 0.159 | 48 | 0.500 [0.500, 0.542] (n=8) | 0.000 [0.000, 0.000] (n=8) |
| C2n | 12 | 0.181 | 48 | 0.500 [0.500, 0.542] (n=8) | 0.000 [0.000, 0.000] (n=8) |
| C2n | 15 | 0.248 | 48 | 0.417 [0.333, 0.542] (n=8) | 0.000 [-0.167, 0.042] (n=8) |
| C2n | 18 | 0.314 | 48 | 0.583 [0.458, 0.667] (n=8) | 0.083 [-0.167, 0.250] (n=8) |
| C2n | 21 | 0.378 | 48 | 0.833 [0.667, 0.875] (n=8) | 0.333 [0.125, 0.500] (n=8) |
| C2n | 25 | 0.458 | 48 | 0.917 [0.833, 1.000] (n=8) | 0.417 [0.333, 0.500] (n=8) |
q = 0 control (headline): n 48; unsolved 0.500 [0.500, 0.500] (n=8)

## Arm D2, scored counting (v1 rule, sensitivity)
| config | g | q | n instances | unsolved per-seed median [IQR] | excess over q=0 control |
|---|---|---|---|---|---|
| C1 | 3 | 0.095 | 28 | 0.000 [0.000, 0.000] (n=8) | n/a |
| C1 | 5 | 0.153 | 27 | 0.125 [0.000, 0.250] (n=8) | n/a |
| C1 | 6 | 0.181 | 27 | 0.125 [0.000, 0.250] (n=8) | n/a |
| C1 | 9 | 0.259 | 36 | 0.000 [0.000, 0.213] (n=8) | n/a |
| C1 | 11 | 0.306 | 34 | 0.225 [0.200, 0.375] (n=8) | n/a |
| C1 | 12 | 0.329 | 32 | 0.450 [0.312, 0.600] (n=8) | n/a |
| C1 | 15 | 0.393 | 24 | 0.833 [0.500, 1.000] (n=8) | n/a |
| C1 | 18 | 0.45 | 30 | 0.775 [0.667, 1.000] (n=8) | n/a |
| C1 | 21 | 0.503 | 20 | 1.000 [1.000, 1.000] (n=7) | n/a |
| C1 | 25 | 0.565 | 9 | 1.000 [1.000, 1.000] (n=4) | n/a |
| C1n | 3 | 0.181 | 27 | 0.125 [0.000, 0.250] (n=8) | n/a |
| C1n | 5 | 0.283 | 36 | 0.200 [0.200, 0.250] (n=8) | n/a |
| C1n | 6 | 0.329 | 32 | 0.450 [0.312, 0.600] (n=8) | n/a |
| C1n | 9 | 0.45 | 30 | 0.775 [0.667, 1.000] (n=8) | n/a |
| C1n | 11 | 0.519 | 22 | 1.000 [1.000, 1.000] (n=6) | n/a |
| C1n | 12 | 0.55 | 9 | 1.000 [1.000, 1.000] (n=4) | n/a |
| C1n | 15 | 0.631 | 0 | n/a | n/a |
| C1n | 18 | 0.698 | 0 | n/a | n/a |
| C1n | 21 | 0.753 | 0 | n/a | n/a |
| C1n | 25 | 0.81 | 0 | n/a | n/a |
| C2 | 3 | 0.009 | 24 | 0.000 [0.000, 0.000] (n=8) | n/a |
| C2 | 5 | 0.023 | 24 | 0.000 [0.000, 0.000] (n=8) | n/a |
| C2 | 6 | 0.033 | 24 | 0.000 [0.000, 0.000] (n=8) | n/a |
| C2 | 9 | 0.067 | 22 | 0.000 [0.000, 0.000] (n=8) | n/a |
| C2 | 11 | 0.094 | 28 | 0.000 [0.000, 0.000] (n=8) | n/a |
| C2 | 12 | 0.108 | 28 | 0.000 [0.000, 0.000] (n=8) | n/a |
| C2 | 15 | 0.154 | 27 | 0.125 [0.000, 0.250] (n=8) | n/a |
| C2 | 18 | 0.203 | 34 | 0.000 [0.000, 0.200] (n=8) | n/a |
| C2 | 21 | 0.253 | 31 | 0.100 [0.000, 0.333] (n=8) | n/a |
| C2 | 25 | 0.319 | 32 | 0.367 [0.237, 0.525] (n=8) | n/a |
| C2n | 3 | 0.017 | 24 | 0.000 [0.000, 0.000] (n=8) | n/a |
| C2n | 5 | 0.043 | 23 | 0.000 [0.000, 0.000] (n=8) | n/a |
| C2n | 6 | 0.06 | 23 | 0.000 [0.000, 0.000] (n=8) | n/a |
| C2n | 9 | 0.117 | 28 | 0.000 [0.000, 0.062] (n=8) | n/a |
| C2n | 11 | 0.159 | 27 | 0.125 [0.000, 0.250] (n=8) | n/a |
| C2n | 12 | 0.181 | 27 | 0.125 [0.000, 0.250] (n=8) | n/a |
| C2n | 15 | 0.248 | 31 | 0.100 [0.000, 0.333] (n=8) | n/a |
| C2n | 18 | 0.314 | 34 | 0.367 [0.237, 0.525] (n=8) | n/a |
| C2n | 21 | 0.378 | 28 | 0.633 [0.500, 0.812] (n=8) | n/a |
| C2n | 25 | 0.458 | 30 | 0.917 [0.788, 1.000] (n=8) | n/a |
q = 0 control (scored): n 25; unsolved 0.000 [0.000, 0.000] (n=8)
P1-emp (D2): headline ('SURVIVED', 'C1 g=9 0.333, C1 g=21 1.000'); scored-only sensitivity ('KILLED', 'C1 g=9 0.000 < 0.1'); excess-over-control secondary ('KILLED', 'C1 g=9 -0.167 < 0.1')
P1n (D2): headline ('SURVIVED', 'C1n g=5 0.333, C1n g=11 1.000'); scored-only sensitivity ('SURVIVED', 'C1n g=5 0.200, C1n g=11 1.000'); excess-over-control secondary ('KILLED', 'C1n g=5 -0.167 < 0.1')
P2-emp (D2): headline ('SURVIVED', 'C2 g=21 0.417'); scored-only sensitivity ('SURVIVED', 'C2 g=21 0.100'); excess-over-control secondary ('SURVIVED', 'C2 g=21 0.000')
Chemist selection conjecture (headline C1 g=9 unsolved > scored-only): SURVIVED (0.333 [0.167, 0.375] (n=8) vs 0.000 [0.000, 0.213] (n=8))

IQR check: ALL medians inside IQR
