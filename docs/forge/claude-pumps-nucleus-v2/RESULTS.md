# RESULTS — pumps and nucleus v2: all four KILLED

Lock e2105ea. Cell recorded in Claude Science. No run diverged.
| condition | intent I | P2 | spread | A | recovery time |
|---|---|---|---|---|---|
| passive | 0.050 | 0.118 | 0.88 | 0.0062 | 12.0 |
| pumps | 0.0015 | 0.354 | 1.00 | 0.0005 | 3.2 |
| nucleus | 0.032 | 0.122 | 0.93 | 0.0028 | 9.4 |
R1 pumps raise intent: KILLED (0/10; pumps cut intent ~30x). R2 nucleus raises P2 over pumps: KILLED (0/10).
R3 recovery nucleus < pumps < passive: KILLED (pumps fastest). R4 nucleus highest A: KILLED (2/10).

The lesson is about my model, and it matters: I wrote the pumps as a linear force pulling each cell back to
its set point. Thermodynamically that is not a pump; it is a stronger spring. It makes the dynamics closer to
equilibrium (more time-reversible), so intent FELL, while recovery got 4x faster and responses spread
further. Real pumps spend ATP in driven cycles that move ions one way around a loop, breaking detailed balance
and creating circulating currents (Sajjad's "direction and balance creates the flow"). v3 must model pumps as
directed cycles, not springs. The nucleus effect (recovery 9.4 vs pumps 3.2) was not examined further.
