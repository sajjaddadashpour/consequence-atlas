# LOCK — Where does intent begin? Chemistry and quantum measurement (claude-intent-origins-v1)

Locked 2026-12-11 ~21:00 CST before code. Uses the v3 system-level definition unchanged:
I = Gaussian forward/reverse KL of (x_t, x_{t+1}) on top-k PCs (k = min(16, dims)), minus the mean of
5 time-shuffled copies, floored at 0. P2 = LZ-normalised significant paired response x spread
(kick +1 sd on the first quarter of units; 100 trials; 60 samples). A = P2 x I.
Sajjad: "let your imagination run free in the atlas and build and test" (limit-stress program 0009).

## Part C — chemistry (chemical Langevin, reaction-wise noise, volume Omega = 1000 per cell)
A tissue of 16 cells in a ring, each cell's species hopping to neighbours (rate 0.5, both ways).
C-a  Cycle A -> B -> C -> A per cell, forward rate 1, backward rate exp(-dmu/3);
     dmu = 0 is detailed balance (equilibrium); grid dmu in {0, 1, 2, 4, 8}. State = 48 concentrations.
C-b  Brusselator per cell (0 -> X rate 1; X -> Y rate b x; 2X + Y -> 3X rate x^2 y; X -> 0 rate x),
     b in {1.5 (stable fixed point), 2.5, 3.0 (limit cycle; Hopf at b = 2)}. State = 32 concentrations.
dt 0.005, sample every 0.05 time units, 20000 samples after a burn-in of 2000.
C1 (calibration, KNOWN-ANSWER) at dmu = 0, I < 0.05 nats/sample, and I(dmu = 8) > 10 x I(dmu = 0).
C2 I rises monotonically with dmu over the grid.
C3 Brusselator: A(b = 3.0) > A(b = 1.5).
C4 (origin) the driven living-like case beats the equilibrium tissue: A(Brusselator b = 3.0) > 10 x A(dmu = 0).

## Part Z — quantum: continuous measurement of a chaotic spin chain
6 spins, open chain, H = sum sz_i sz_{i+1} + 0.9045 sum sx_i + 0.809 sum sz_i (chaotic Ising).
Continuous homodyne measurement of every sz_i at strength gamma (stochastic Schroedinger equation,
Euler-Maruyama, renormalised each step, dt = min(0.01, 0.02/gamma)). Observed system = the 6 measured
records, binned at 0.05. 8 parallel trajectories x 2500 bins per gamma.
gamma grid {0.05, 0.2, 0.5, 1, 2, 5, 10}. Kick: flip spin 1 (sx_1) on paired trajectories sharing noise;
response = difference of <sz_j>.
Z0 (DERIVED, not run) gamma = 0: closed unitary dynamics, no record, I = 0.
Z1 I has an interior maximum on the grid (strong measurement freezes dynamics: Zeno).
Z2 P2(gamma = 10) < P2(gamma = 0.5).
Z3 A has an interior maximum on the grid.
