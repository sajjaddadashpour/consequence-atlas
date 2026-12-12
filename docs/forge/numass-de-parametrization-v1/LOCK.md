# LOCK — Neutrino-mass bounds vs dark-energy parametrization (arXiv:2612.16569), overnight scan 2026-12-12

Locked 2026-12-12 ~01:25 CST, BEFORE test.py was written or run.

Honesty note on blinding: the abstract, Sections 1–4.1 and Table 2 were read before this lock to quote numbers.
While reading I did rough mental arithmetic on P3 (wa = alpha*w0 looked right to ~0.01) and on P7 (Pantheon+ Delta chi2 6.16 with 2 dof
looked like ~2 sigma, below DESI's 2.8). These are disclosed; P3 and P7 are therefore NOT blind predictions. No code was run before this lock.

## Source
Sonej Alam & Md. Wali Hossain, "Total neutrino mass bounds and evidence for dynamical dark energy: dependence on parametrization and
supernova sample", arXiv:2612.16569v1 (Friday 11 Dec 2026 list; not refereed). Text: paper-2612.16569.md in this folder.
Data in the paper: Planck PR4 (CamSpec, Commander, SimAll, NPIPE lensing) + DESI DR2 BAO + one of Pantheon+ / DESY5 / Union3; CLASS + Cobaya + PolyChord;
3 degenerate massive neutrinos; Sum m_nu free.

## Definitions (IMPORTED from the paper)
- CPL: w(a) = w0 + wa(1-a).                         (Eq. 1)
- PL:  w(a) = w0 a^(-alpha), frozen at z ~ 30.       (Eq. 2)
- MPL: w(a) = 2 w0 / (1 + a^alpha).                  (Eq. 3)
- Effective slopes: wa_PL = alpha w0 (Eq. 4), wa_MPL = alpha w0 / 2 (Eq. 5).
- rho_PL(z)  = rho0 (1+z)^3 exp[(3 w0/alpha)((1+z)^alpha - 1)]       (Eq. 6)
- rho_MPL(z) = rho0 (1+z)^3 ((1+(1+z)^alpha)/2)^(6 w0/alpha)        (Eq. 7); high-z: rho ~ (1+z)^(3+6 w0).
- Table 2 values (chi2_min, Delta chi2, ln Z, Delta ln Z, w0, wa, alpha, Sum m_nu 95% bounds) for 4 models x 3 SN samples: transcribed into test.py verbatim.

## Other inputs
- IMPORTED (NuFIT 6.0, 2024, w/o SK atm): Dm21^2 = 7.49e-5 eV^2; Dm31^2 = +2.513e-3 eV^2 (NO); Dm32^2 = -2.484e-3 eV^2 (IO).
  Minimal sums: NO with m1 = 0; IO with m3 = 0.
- IMPORTED (DESI DR2 Results II, arXiv:2503.14738, as already quoted on card x.physics.dark-energy-question): CPL preference over LCDM,
  CMB+DESI+Pantheon+ 2.8 sigma, +Union3 3.8 sigma, +DESY5 4.2 sigma.
- ASSUMED: Delta chi2 -> two-sided Gaussian sigma via chi2 survival with 2 extra dof (CPL/PL/MPL each add 2 parameters). Same convention DESI uses.
- IMPORTED (Trotta 2008 Jeffreys-like scale): |Delta ln Z| < 1 inconclusive, 1–2.5 weak, 2.5–5 moderate, > 5 strong.

## Locked predictions (tolerances fixed now)
P1 Every Delta chi2_min in Table 2 equals chi2_model - chi2_LCDM within 0.002 (9 cells).
P2 Every Delta ln Z equals lnZ_model - lnZ_LCDM within 0.01 (9 cells).
P3 (not blind) Table wa for PL equals alpha*w0, and for MPL equals alpha*w0/2, using table central values, within 0.03 (6 cells).
   Caveat ASSUMED: products of marginal centres need not equal the marginal centre of the product; 0.03 allows for that.
P4 Eqs. 6 and 7 agree with direct numerical integration of d ln rho / d ln(1+z) = 3(1+w) at z = 0.5, 2, 30 to relative 1e-6
   (w0 = -0.85, alpha = 0.4 PL / 1.2 MPL); MPL local slope at z = 1e4 equals 3+6 w0 within 0.01.
P5 Abstract numbers (Pantheon+ Sum m_nu bounds 0.061/0.090/0.071/0.095; Delta ln Z for all three SN samples) match Table 2 exactly.
P6 All 12 Sum m_nu 95% bounds lie above the normal-ordering floor and below the inverted-ordering floor:
   NO allowed and IO excluded at 95% in every model x SN combination. (This is a statement about the paper's numbers, with the paper's
   3-degenerate-mass prior; ASSUMED that this prior's bound is comparable to the floors at the ~few-meV level.)
P7 (not blind) Converting CPL Delta chi2 with 2 dof reproduces the DESI DR2 CPL significances (2.8 / 4.2 / 3.8 sigma for Pantheon+ / DESY5 / Union3)
   within 0.5 sigma for each sample.
P8 The paper's verbal evidence grades match the Trotta scale: Pantheon+ all three 'moderate against' (2.5 <= |dlnZ| < 5);
   DESY5 all inconclusive; Union3 CPL and MPL inconclusive, PL weak.

Verdict scale: SURVIVED / KILLED per prediction; overall SURVIVED, KILLED, REDUCES-TO-KNOWN, NOT-TESTABLE-YET or UNSCORED.
