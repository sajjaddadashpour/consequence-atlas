# LOCK — Pumps and a nucleus: passive membranes vs active, steered membranes (claude-pumps-nucleus-v2)

Locked 2026-12-11 ~23:10 CST after the v1 crash, before any v2 run. Only the nucleus gain changes. Sajjad: "in cells, the direction and balance of electrons creates
the flow; a lot of pumps decide what comes and goes; for a big system they follow a nucleus, a blueprint,
a constitution, DNA". Follows claude-cells-membranes-evolution-v1 (passive membranes only).

## Model (Euler-Maruyama, dt 0.01, samples every 0.1, 15000 samples after 2000 burn-in; every variable noisy)
16 cells in a ring; per cell: ion level c_i and activity a_i.
dc_i = [L (1 - c_i) + G (c_{i-1} + c_{i+1} - 2 c_i) + 0.5 a_i - pump_i] dt + 0.1 dW
da_i = [-a_i + tanh(2 (c_i - 1) + 0.5 (a_{i-1} + a_{i+1}))] dt + 0.2 dW
L = 0.2 (passive leak toward the outside level 1), G = 0.3 (gap junctions).
pump_i = P * (c_i - 1) * s_i (spends energy pushing c back to 1; acts on top of the leak).
Conditions:
 passive: P = 0.
 pumps: P = 1.0, s_i = 1 (each cell pumps on its own reading).
 nucleus: P = 1.0, s_i = exp(2 (mean(c) - 1)), always positive (a central signal, the blueprint, sets every pump's gain
 from the whole tissue's state).
10 seeds per condition.

## Measures
A = P2 x I (fixed estimator, aw_helpers.py from claude-cells-membranes-evolution-v1; kick +1 sd on the first
quarter of units; 100 trials; 60 samples).
Recovery: from 100 random states, add +1.0 to c in cells 0-7; recovery time = first sample at which
mean(c) over the tissue is back within 10% of the shock size from its baseline (mean over trials).

## Predictions
R1 pumps raise intent: I(pumps) > I(passive) in >= 8/10 seeds.
R2 the nucleus raises spread/integration: P2(nucleus) > P2(pumps) in >= 8/10 seeds.
R3 the nucleus recovers fastest: mean recovery time nucleus < pumps < passive.
R4 A(nucleus) is the highest of the three in >= 8/10 seeds.
Label: CONJECTURE; toy model designed by me (analogy to cells; countries only by further analogy).
