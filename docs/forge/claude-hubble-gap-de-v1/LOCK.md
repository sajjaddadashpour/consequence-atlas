# LOCK — Does the dark energy DESI prefers widen or close the Hubble gap? (claude-hubble-gap-de-v1)

Locked 2026-12-11 ~19:55 CST by Claude, BEFORE test.py was written or run.

Honesty note on blinding: DESI DR2 Table V (w0waCDM rows, including their H0 values) and the
abstract of arXiv:2504.04417 (which states that w0 > -1 lowers H0) were read before this lock.
P1 below is therefore a consistency check of published numbers, not a blind prediction.
P2-P4 use our own geometric model, which has not been written or run.

## Question this links
q.physics.dark-energy (rival x.physics.de-rival-evolving-w) and q.physics.hubble-tension.
Proposed typed relation: an answer to one question can strain another (see RESULTS.md).

## Imported numbers (IMPORTED)
DESI DR2 Results II, arXiv:2503.14738, Table V, w0waCDM, mean and 68% interval:
| row | w0 | wa | Omega_m | H0 |
| DESI+CMB | -0.42 +- 0.21 | -1.75 +- 0.58 | 0.353 +- 0.021 | 63.6 +1.6/-2.1 |
| DESI+CMB+Pantheon+ | -0.838 +- 0.055 | -0.62 +0.22/-0.19 | 0.3114 +- 0.0057 | 67.51 +- 0.59 |
| DESI+CMB+Union3 | -0.667 +- 0.088 | -1.09 +0.31/-0.27 | 0.3275 +- 0.0086 | 65.91 +- 0.84 |
| DESI+CMB+DESY5 | -0.752 +- 0.057 | -0.86 +0.23/-0.20 | 0.3191 +- 0.0056 | 66.74 +- 0.56 |
LambdaCDM DESI+CMB: H0 = 68.17 +- 0.28, Omega_m = 0.3027 +- 0.0036.
Local: H0DN Collaboration 2026 (A&A, published 2026-04-10): H0 = 73.50 +- 0.81.

## Definitions (locked)
- Gap in sigma: g = (73.50 - H0) / sqrt(0.81^2 + s^2), s = mean of the two half-widths.
- Geometric model (ASSUMED, our own, deliberately simple): flat universe; radiation density
  omega_r = 4.18e-5 (photons + 3 massless neutrinos, h-independent); physical matter density
  omega_m = Omega_m h^2 fixed at the LambdaCDM value 0.3027 * 0.6817^2; early physics unchanged, so
  the sound horizon is unchanged and the CMB fixes the comoving distance D_M(z* = 1090). CPL:
  w(a) = w0 + wa (1 - a), rho_DE(a) / rho_DE0 = a^(-3(1+w0+wa)) exp(-3 wa (1-a)).
  For each (w0, wa), solve for h such that D_M(1090) equals its LambdaCDM value. Integration:
  scipy.integrate.quad, relative tolerance 1e-10; root find: brentq on h in [0.4, 1.0].
  This model uses the CMB distance only (no BAO, no SN), so it isolates the geometric lever.
- Direction of travel: from the LambdaCDM point (-1, 0) to each DESI row's (w0, wa).
- Gap-closing direction: the gradient of h_model(w0, wa) at (-1, 0), by central differences, step 0.01.
- Angle between the two: arccos of the normalised dot product, in degrees, in the (w0, wa) plane
  with both axes in their natural units (ASSUMED metric; reported, not tuned).

## Locked predictions
P1 (IMPORTED, consistency): all four w0waCDM H0 values in Table V are below 68.17, and each has a
   larger gap in sigma than LambdaCDM's. Tolerance: strict inequality.
P2 (DERIVED-UNDER-ASSUMPTION): the geometric model puts the four DESI rows in the same H0 order as
   Table V, and each model H0 is within 2.0 km/s/Mpc of the Table V value except DESI+CMB (no SN),
   for which only the order is required.
P3 (DERIVED-UNDER-ASSUMPTION): for the three rows with supernovae, the angle between the direction
   of travel and the gap-closing direction is greater than 90 degrees (DESI's preferred move pushes
   H0 down, away from the local value).
P4 (DERIVED-UNDER-ASSUMPTION): at wa = 0, the w0 that makes the model H0 equal 73.50 is below -1
   (phantom), i.e. closing the gap through CPL dark energy alone needs the opposite sign to DESI's w0.

Verdict per prediction: SURVIVED or KILLED. No re-running with changed definitions after the first run.
