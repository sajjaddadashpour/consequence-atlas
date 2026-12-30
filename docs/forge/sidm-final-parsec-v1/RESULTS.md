# RESULTS — sidm-final-parsec (arXiv:2612.45733)

LOCK committed first (forge repo commit 2e9701d), before any code. Code: check.py. Real output: output.txt.

Verdict: REDUCES-TO-KNOWN. 6 of 7 locked predictions SURVIVED; P5 FAILED in one sub-check (P5d low end), traced to my own locked assumption, not to the paper.

- P1 PASS (DERIVED from IMPORTED): a_h = G mu/(4 v0^2) = 10.71 pc vs paper "~11" (2.6%).
- P2 PASS: r_sp = G M_B/v0^2 = 171.4 pc vs 172 (0.3%).
- P3 PASS: H = 4 pi sqrt(2/pi) xi K = 15.04 vs 15 (0.3%). (Paper: scattering experiments give ~14 (Quinlan 1996); its own first-passage integration gives 6-8, so the standard prescription is generous by 1.9-2.5x. Not re-run.)
- P4 PASS (IMPORTED Peters 1964): GW-only 13.8-Gyr threshold 0.0494 pc at 1e8 Msun and 1.064 pc at 6e9 Msun vs paper 0.05 / 1 pc.
- P5 FAIL (one sub-check): Eq.(2) t_h >= 2.50e4 Myr (exact match); replenishments per e-fold 833-1667 ("about 10^3", pass); Eq.(3) required spike mass 0.150-0.300 M_B (pass, 0.1%); r_sp/r_c needed: high end 0.2685 vs 0.27 PASS, low end 0.190 vs 0.14 FAIL (36%). Cause: I locked a single profile constant C fixed by the benchmark; the paper says C depends on spike profile, and its 0.14-0.27 range spans models. ASSUMED-wrong on my side; not a paper error.
- P6 PASS (the non-trivial check): with ASSUMED rho0 = 0.1229 Msun/pc^3 (King radius r_c = r_sp/0.012 = 14.3 kpc; the main text does not state rho0), integrating Eq.(1) with only the core supply of Eq.(4) plus Peters GW shrinkage from 10 pc gives a(3 Gyr) = 5.844 pc vs 5.91 (1.1%) and a(14 Gyr) = 2.398 pc vs 2.44 (1.7%). Diagnostic: rho0 = 0.1194 reproduces a3 exactly (ratio 0.972).
- P7 PASS: circular benchmark stays above 1 pc at 14 Gyr (2.40 pc).

What this means (plain): the paper's headline (an SIDM spike is too light, ~6e-4 M_B, and refills too slowly to carry a 6e9 Msun binary through the final parsec; the core's direct loss-cone supply does the hardening, still not reaching 1 pc in 14 Gyr if circular) is reproduced from its own stated formulas, and the core-only evolution follows from textbook loss-cone/slingshot physics (Quinlan H, Peters GW) once rho0 is ~0.12 Msun/pc^3. It REDUCES-TO-KNOWN: no new physics; it is a contested rebuttal of ACD (PRL 133, 021401, 2024). SIDM itself is not killed; only the claim that SIDM spikes solve the final parsec is challenged, by a single unrefereed preprint.

Scope: Monte Carlo spike dynamics, shell-sum factors 17-56, returning-particle runs and e=0.9 mergers NOT re-derived. Not blind (LOCK written after reading the numbers).

PRR relevance (CONJECTURE, flagged as such): a "sustaining chain" view fits the paper's logic: persistence of the spike requires a resupply rate (M_sp/t_r) matching the demand (J M_B per e-fold); the chain is broken by a factor ~10^3. No PRR-specific prediction was tested.
