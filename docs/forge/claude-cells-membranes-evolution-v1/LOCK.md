# LOCK — Cells, membranes and evolution (claude-cells-membranes-evolution-v1)

Locked 2026-12-11 ~21:45 CST before code. Sajjad: "next stop biology and cells... watch evolution in
action toward more complicated and more aware systems... membrane hypotheses".
Definition unchanged from v3, with the FIXED estimator (claude-intent-origins-v1 addendum):
I = 0.5 (tr(Sr^-1 Sf) - 2k), Sf = covariance of stacked pairs [y_t; y_{t+1}] on top-k PCs
(k = min(16, dims)), minus mean of 5 time-shuffled copies, floored at 0. P2 = LZ-normalised significant
paired response x spread (kick +1 sd on first quarter of units). A = P2 x I.

## M — membranes: how leaky should a boundary be?
16-cell ring tissue, Brusselator chemistry per cell at b = 1.9 (just below the onset of oscillation,
noise-driven), Omega = 1000, chemical Langevin with reaction-wise noise, dt 0.005, samples every 0.05,
15000 samples after 2000 burn-in. Membrane permeability = inter-cell hopping rate
D in {0.01, 0.05, 0.2, 1, 5} for both species (5 = practically no membrane, well mixed).
M1 A has an interior maximum over D (a membrane that is neither sealed nor absent is best).
M2 spread S at D = 0.01 is lower than at D = 1 (a sealed membrane isolates cells).

## X — excitable membranes: near the edge of rhythm vs a clock
Chain of 16 FitzHugh-Nagumo cells, dv = (v - v^3/3 - w + I_ext + g_c * Laplacian(v)) dt + 0.15 dW,
dw = 0.08 (v + 0.7 - 0.8 w) dt, g_c = 0.3, dt 0.01, samples every 0.1, 15000 samples. The single cell
oscillates for I_ext above about 0.33 (classic FHN). Grid I_ext in {0.0, 0.2, 0.3, 0.4, 0.8}.
State = 32 variables (v, w).
X1 P2 is higher on the excitable side (I_ext 0.2 or 0.3) than in the deep oscillating regime (0.8).
X2 A at the best excitable point beats A at I_ext = 0.8 (the edge of rhythm beats the clock).

## E — evolution in action
Agents: 16-unit tanh recurrent networks, 1 input, 1 linear readout; genome = all weights.
Environment signal s_t = 0.6 s_{t-1} + 0.3 s_{t-3} + noise... specifically an AR(3) process
s_t = 0.5 s_{t-1} - 0.4 s_{t-3} + 0.5 eps_t; MEMORY task: predict s_{t+1} from inputs up to t.
NO-MEMORY control task: predict 2 s_t (needs no memory).
Fitness = -MSE over 400 steps (fresh noise each generation). Population 40, 80 generations,
truncation selection (top 10 parents), Gaussian mutation sd 0.05 on all weights, elitism 1.
Drift control: same, but parents chosen at random. 5 replicate runs per condition (seeds 0-4).
A is measured on the best (drift: a random) agent at generations 0, 40 and 80, with the input
driven by the AR(3) signal: T 5000, 100 kick trials, 40 steps.
E1 MEMORY task: A(gen 80) > A(gen 0) in >= 4/5 replicates.
E2 drift: A(gen 80) > A(gen 0) in <= 2/5 replicates.
E3 MEMORY task raises A more than the NO-MEMORY task (mean of A80/A0 ratio).
Prior work: Edlund et al. 2011 (doi:10.1371/journal.pcbi.1002236) found integrated information rising
with fitness in evolving animats; E1 is a replication with a different measure; E2-E3 are the additions.
