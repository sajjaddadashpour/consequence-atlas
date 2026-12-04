# RESULTS — OJ 287 Proca window (LOCK 04ceab5)
Output (output.txt, real run):
- m=1: alpha_max=0.0990, mu_max=7.209e-22 eV vs claimed 7.2e-22 (+0.1%) PASS
- m=2: alpha_max=0.1980, mu_max=1.442e-21 eV vs claimed 1.44e-21 (+0.1%) PASS
- lower edge 2.3e-22 eV -> alpha=0.0316 (Fig. 1 crossover ~0.03) PASS
Verdict: REDUCES-TO-KNOWN (reproduction check, not blind; see LOCK honesty note). The window's upper edges are exactly the Kerr superradiance
threshold mu < m Omega_H for chi=0.381; the lower edge is the growth-time-vs-age-of-Universe cut. DERIVED: the excluded window is bounded above by
the spin of the OJ 287 primary, so it inherits every uncertainty of the contested OJ 287 binary-BH model (Dey et al. 2018 parameters). Not tested:
dynamical-friction drag and the cloud-mass bounds. No PRR content.

## Correction (2026-12-04, after Mathematician's rerun)
The m=2 value 1.442e-21 eV is the m=2 superradiance threshold, exactly 2x the m=1 value, and is not an edge of the excluded window (2.3-7.2)e-22 eV. Only the upper edge (m=1 threshold, 7.209e-22 eV) is reproduced. The lower edge (2.3e-22 eV) comes from the instability timescale versus the system's age and was not checked. Verdict unchanged: REDUCES-TO-KNOWN.
