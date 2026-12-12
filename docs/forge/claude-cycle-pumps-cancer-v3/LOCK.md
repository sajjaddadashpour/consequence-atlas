# LOCK — Pumps as one-way cycles, a nucleus, and cancer cells (claude-cycle-pumps-cancer-v3)

Locked 2026-12-11 ~23:20 CST before code. Fixes claude-pumps-nucleus-v2 (pumps were springs).
Measures as in v2 (aw_helpers.py: fixed intent estimator; P2 from paired kicks).

## Model (chemical Langevin, reaction-wise noise, Omega = 1000, dt 0.005, samples every 0.05,
## 12000 samples after 2000 burn-in; 16 cells in a ring)
Per cell an ion cycles through three states: inside (x), membrane-bound (y), outside (z), x + y + z = 1 per cell.
Reactions per cell: pump x -> y rate k exp(+dmu_i/2) x, back y -> x rate k exp(-dmu_i/2) y;
release y -> z rate 1, back z -> y rate 1; channel z -> x rate 0.5, back x -> z rate 0.5 (k = 1).
dmu_i is the pump drive (ATP): dmu = 0 is equilibrium; dmu > 0 drives one-way circulation x -> y -> z -> x.
Neighbouring cells exchange outside ions (z hopping, rate 0.3) and, through gap junctions, inside ions
(x hopping, rate g_i between cells i and i+1, g = 0.3 for normal pairs).
State vector = all x, y, z (48 values).
Nucleus: dmu_i = dmu0 * exp(2 (mean(z) - target)), target = the mean(z) of the pumps-only run at dmu0
(estimated in that run's first 2000 samples), so the blueprint raises the drive when the tissue's outside
level is low and lowers it when high (always positive).
Cancer: cells 0-3 have no gap junctions (g = 0 to any neighbour), ignore the nucleus (fixed drive), and
are depolarised (drive dmu0 / 2).

## Conditions and predictions (10 seeds each)
Q1 pumps-only, dmu0 in {0, 2, 4, 8}: tissue I rises monotonically with dmu0 (mean over seeds), and
   I(dmu0 = 0) is below 0.05 nats/sample.
Q2 at dmu0 = 4: nucleus vs pumps-only: P2(nucleus) > P2(pumps-only) in >= 7/10 seeds.
Q3 at dmu0 = 4 with nucleus: tissue A with the 4 cancer cells < A with all cells normal in >= 8/10 seeds.
Q4 cancer orientation: kicking cancer cells 0-3 spreads to fewer of the other cells' units than kicking
   normal cells 8-11 (spread S over units of cells outside the kicked block), in >= 8/10 seeds.
Label: CONJECTURE; toy model designed by me.
