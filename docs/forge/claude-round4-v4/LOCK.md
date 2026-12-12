# LOCK — Round 4: timescales, cancer and environment, pan-cancer orientation, adaptive dosing (claude-round4-v4)

Locked 2026-12-11 ~23:40 CST before any code. Sajjad approved the three queued steps and the dosing idea.
Model and measures as claude-cycle-pumps-cancer-v3 unless stated (aw_helpers.py: fixed intent estimator).

## T1 Intent depends on the observation timescale
Pumps-only cycle tissue, dmu0 in {0, 2, 4, 8}, seeds 0-4. Sample EVERY step (dt 0.005), 60000 samples after
2000 burn-in. True entropy production (EP) rate from the fluxes: 16 cells x J x dmu0, J = time-mean of
(e^{dmu0/2} x - e^{-dmu0/2} y) per cell. Intent estimator I on the series decimated by stride s in {1, 2, 5, 10, 20}.
W1 true EP rate rises monotonically with dmu0 (KNOWN-ANSWER physics calibration).
W2 at stride 1, I rises monotonically with dmu0 (mean over seeds).
W3 at dmu0 = 8, I at stride 1 > I at stride 10 (the v3 sampling) in 5/5 seeds.

## T2 Cancer as losing touch with the shared environment
Nucleus tissue at dmu0 = 4 (target as in v3), seeds 0-9. Cancer cells 0-3: (a) junctions cut (as v3);
(b) junctions cut AND no outside-ion exchange with neighbours (z hopping to and from cells 0-3 set to 0).
Spread = fraction of units of cells 4-15 significantly affected by a kick to cells 0-3 (variant) vs a kick to
cells 8-11 measured outside 8-11 (as v3).
E1 in (b), spread from the cancer block < spread from the normal block in >= 8/10 seeds.
E2 spread from the cancer block is lower in (b) than in (a) in >= 8/10 seeds.

## T3 Pan-cancer orientation with a background control
cBioPortal TCGA PanCancer Atlas 2018 studies: brca, luad, lusc, coadread, ucec, skcm, stad, blca, hnsc, lihc,
gbm, prad (12; whole-exome). Truncating share T pooled over the 12 studies, as in claude-cancer-orientation-v1.
Groups: boundary CDH1, CTNNA1, FAT1, FAT4, GJA1, NF2, SCRIB, PTPRT; guardians TP53, RB1, BRCA1, BRCA2, ATM,
ARID1A, ARID2, PTEN, CDKN2A, KMT2D; machinery ATP1A1, ATP1B1, ATP2A2, SLC2A1, HK2, PKM, LDHA, ATP5F1A,
ATP5F1B, GAPDH, ENO1, PGK1; background (long passenger genes) TTN, MUC16, OBSCN, RYR2, SYNE1, DNAH5.
H1 median T: guardians > boundary > background, and machinery <= background.
H2 Mann-Whitney: guardians T > background T (p < 0.05); machinery T not greater than background (p >= 0.05 one-sided).

## T4 Adaptive vs maximum-tolerated dosing (Lotka-Volterra competition, Zhang/Gatenby-style)
dS/dt = 0.035 S (1 - (S + R)/10000) (1 - 1.5 D); dR/dt = rR R (1 - (R + S)/10000); S0 = 5000, R0 = 50.
Drug D: MTD always 1; adaptive: 1 until S+R <= 50% of start, then 0 until S+R >= start. Progression = first
time S+R > 1.2 x start (max 5000 days, Euler step 0.1 day).
A1 base (rR = 0.027, resistant cells pay a fitness cost): adaptive time to progression >= 1.3 x MTD.
A2 no cost (rR = 0.035): the adaptive advantage is smaller than in A1 (ratio closer to 1).
Labels: T1/T4 calibrations; T2/T3 CONJECTURE / descriptive.
