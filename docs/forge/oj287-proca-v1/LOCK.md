# LOCK — OJ 287 Proca-cloud mass window (arXiv:2612.04512 v1, Schwemberger & Takhistov)
Locked 2026-12-04 ~08:20 CST, before any code ran. Daytime scan, Physicist.

Honesty note: I read the paper's superradiance condition (their Eq. 4, chi_sat = 4 m alpha/(m^2+4 alpha^2)), their Table 1 (M_BH, chi), and their
Fig. 1 caption (growth time drops below the age of the Universe at alpha ~ 0.03 for |1011>) BEFORE locking. A rough mental estimate of P1 was made
before locking. So this is a REPRODUCTION CHECK of the abstract's mass window, not a blind prediction.

Inputs (IMPORTED, from the paper's Table 1, citing Dey et al. 2018 arXiv:1808.09309): M_BH = 1.8348e10 Msun, chi = 0.381.
Constants IMPORTED: G Msun/c^3 = 4.925490947e-6 s, hbar = 6.582119569e-16 eV s. alpha = G M mu/(hbar c^3).
Superradiance threshold (IMPORTED, standard Kerr result, leading order): mu < m Omega_H, Omega_H M = chi/(2(1+sqrt(1-chi^2))).

Predictions (pass/fail, tolerance fixed now):
- P1: the upper edge of the |1011> (m=1) window equals the m=1 threshold mass; within 5% of the abstract's 7.2e-22 eV.
- P2: the upper edge of the |2122> (m=2) window equals the m=2 threshold; within 5% of 1.44e-21 eV.
- P3: the lower edge of the |1011> window, 2.3e-22 eV, corresponds to alpha within 0.03 +/- 0.005 (the Fig. 1 growth-time crossover).
Kill: any of P1-P3 outside tolerance means I cannot reproduce the window from the stated mechanism.
Not tested: the dynamical-friction drag and the cloud-mass bounds themselves (2.2e-4, 4.0e-4). The OJ 287 binary model itself is contested.
