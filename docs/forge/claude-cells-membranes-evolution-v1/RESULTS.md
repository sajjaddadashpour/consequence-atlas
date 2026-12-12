# RESULTS — cells, membranes, evolution (v1)

Lock 9ff5c75. Cells recorded in Claude Science; helper module aw_helpers.py (fixed estimator) copied here.

## M membranes: SURVIVED (M1, M2)
| permeability D | I | P2 | spread | A |
|---|---|---|---|---|
| 0.01 (sealed) | 1.67 | 0.11 | 0.75 | 0.19 |
| 0.05 | 0.73 | 0.21 | 0.94 | 0.15 |
| 0.2 | 3.55 | 0.42 | 1.00 | 1.48 |
| 1.0 | 4.36 | 0.64 | 1.00 | 2.77 |
| 5.0 (no membrane) | 3.47 | 0.61 | 1.00 | 2.11 |
A peaks at an intermediate, leaky-but-present membrane; sealed cells isolate (spread 0.75);
a fully mixed tissue loses some intent. The interior peak rests on one step (2.77 vs 2.11), so modest.

## X excitable cells: SURVIVED as locked, but UNRELIABLE
X1, X2 pass (best excitable A 31,052 vs clock 28,632), yet A actually peaks at I_ext = 0.4, which is
already oscillating, and intent reaches ~1e5 nats/sample. The recovery variable w carries no noise, so
its next value is almost deterministic and the Gaussian KL diverges. Not evidence either way.

## E evolution: E1 KILLED (0/5); E2, E3 pass but are uninformative
A FELL from generation 0 to 80 in every replicate of every condition, including neutral drift
(means: memory 1620 -> 118, no-memory 1763 -> 190, drift 1068 -> 65). The memory task was not learned
(best fitness -0.288 -> -0.288), while the no-memory task was (-0.339 -> -0.038). Generation-0 random
networks show inflated intent (~2000 nats): again near-deterministic dynamics driving the estimator up.
So this run did not test "evolution toward awareness"; it tested the estimator, which failed.
Prior work (Edlund et al. 2011) found integrated information rising with fitness when the task
needed memory; our memory task was never solved, so there is no conflict with it yet.

## The lesson of this round
The Gaussian entropy-production estimator diverges whenever a system is close to deterministic
(oscillators, noise-free variables, low-noise random networks). It only behaved where every variable
was noisy (brain models, chemical tissues). v4 must use a bounded estimator of irreversibility
(for example ordinal-pattern / symbolic forward-vs-reverse KL, bounded by log of the number of
patterns) and rerun brains, AI, chemistry and cells on it. Until then the AI ordering, the oscillator
magnitudes and the evolution result should not be relied on.
