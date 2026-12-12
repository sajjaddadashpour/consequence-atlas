# LOCK — Ten attempts at a fundamental relation, across fields (claude-toe-ten-v1)

Locked 2026-12-11 ~20:35 CST by Claude, BEFORE test.py was written or run.
Sajjad's request: "come up with places to look for a fundamental relation, be creative across fields,
run about 10 attempts at a TOE, and learn along the way through false results."

Each attempt is tagged KNOWN-ANSWER (a calibration: the literature already says how it comes out,
and it tests our method as much as nature) or OPEN (we do not know the outcome before running).
Honesty notes: I know the literature outcome of every KNOWN-ANSWER item. For A3 I did one piece of
mental arithmetic before this lock (Koide Q for neutrinos at m1 = 0 with all roots positive is about
0.585, below 2/3); P3a is therefore not blind and is marked so.

## Inputs (IMPORTED)
- Lepton masses: scipy.constants CODATA (electron, muon, tau mass energy equivalent in MeV, with
  uncertainties).
- Quark masses (PDG 2024, MS-bar; doi:10.1103/PhysRevD.110.030001): u 2.16, d 4.70, s 93.5 MeV;
  c 1273, b 4183 MeV (at their own mass); t 172570 MeV (direct). Scheme-dependent: noted, not fixed.
- Neutrino oscillations (NuFIT 6.0, arXiv:2410.05380, IC + SK, normal ordering): dm21 = 7.49e-5,
  dm31 = 2.513e-3 eV^2; inverted: dm32 = -2.484e-3 eV^2.
- Cosmology: DESI DR2 + CMB, LambdaCDM: sum m_nu < 0.0642 eV (95%).
- alpha, m_p/m_e: scipy.constants CODATA, with uncertainties.
- G variation: lunar laser ranging (Hofmann and Mueller 2018): Gdot/G = (7.1 +- 7.6)e-14 per year.
  Universe age t0 = 13.8 Gyr.
- Gauge couplings at M_Z = 91.1876 GeV (PDG 2024): 1/alpha(MZ) = 127.930 (MS-bar),
  sin^2 theta_W(MZ) = 0.23129, alpha_s(MZ) = 0.1180.

## Look-elsewhere family (for A1, A4, A5)
Family G: all numbers (n/m) * pi^a * 2^c * 3^d with n, m in 1..10, a, c, d in -6..6
(219,700 formulas, duplicates kept). For a target x and a tolerance r (relative), count members
with |F/x - 1| <= r. A famous formula is "numerically notable" only if the expected chance count
in G at its own accuracy is below 0.05 AND it agrees with experiment within 2 sigma.

## The ten attempts and locked predictions
A1 KNOWN-ANSWER — Koide relation, charged leptons (particle physics):
   Q = (me+mmu+mtau)/(sqrt me+sqrt mmu+sqrt mtau)^2 equals 2/3 within 2 sigma (tau mass dominates).
   Also report the chance probability that a fraction p/q (q <= 10) lies that close to a uniform
   random Q in [1/3, 1].
A2 KNOWN-ANSWER — Koide for quarks: neither (u, c, t) nor (d, s, b) gives Q within 5% of 2/3.
A3 OPEN — Koide for neutrinos (particle physics x cosmology):
   P3a (not blind): with all square roots positive there is no m1 >= 0 giving Q = 2/3 (normal ordering).
   P3b: with the lightest root taken negative (Brannen's sign freedom), a solution exists and its
   sum of masses is below the DESI bound 0.0642 eV.
A4 KNOWN-ANSWER — Wyler's formula for alpha:
   alpha_W = (9 / (8 pi^4)) * (pi^5 / (2^4 * 5!))^(1/4). Prediction: it disagrees with CODATA alpha by
   more than 5 sigma (KILLED as physics). Also report family-G chance counts for 1/alpha.
A5 KNOWN-ANSWER/OPEN — Lenz's m_p/m_e = 6 pi^5: KILLED as physics (> 5 sigma off). OPEN part:
   expected chance hits in family G at its accuracy is below 0.05 (i.e. 6 pi^5 is numerically
   notable even though it is wrong).
A6 KNOWN-ANSWER — Dirac's large-number hypothesis (gravity x cosmology): G proportional to 1/t gives
   Gdot/G = -1/t0; prediction: excluded by lunar laser ranging at more than 5 sigma.
A7 KNOWN-ANSWER (computed fresh) — Grand unification (particle physics): one-loop running.
   SM: b = (41/10, -19/6, -7) (GUT-normalised alpha1); MSSM above 1 TeV: b = (33/5, 1, -3), SM below.
   Prediction: in the SM the three pairwise crossing scales span more than one decade; in the MSSM
   they span less than 0.5 decade and the three couplings at the alpha1=alpha2 crossing agree within 3%.
A8 OPEN — CPT-symmetric universe (Boyle, Finn, Turok 2018; a universe/anti-universe pair, the
   cosmology closest to Sajjad's "+1/-1 born together"): it predicts a massless lightest neutrino.
   P8a: normal ordering sum = sqrt(dm21) + sqrt(dm31) is below 0.0642 eV (survives DESI).
   P8b: inverted ordering sum (m3 = 0) is above 0.0642 eV (that branch is excluded).
A9 KNOWN-ANSWER — Number theory x quantum chaos: nearest-neighbour spacings of the first 1000
   non-trivial Riemann zeta zeros (mpmath.zetazero), unfolded with the Riemann-von Mangoldt density,
   follow the GUE Wigner surmise better than Poisson: KS distance to GUE smaller than to Poisson, and
   Poisson rejected at p < 0.01.
A10 OPEN — Constants x statistics: the leading digits of all CODATA constants in scipy.constants
   (absolute values, nonzero, SI units, exact duplicates removed) follow Benford's law:
   chi-square test against Benford not rejected at p >= 0.05.

## Rules
SURVIVED or KILLED per prediction. No change to inputs, definitions, families or thresholds after the
first run. A KILLED prediction is a result, not an error.
