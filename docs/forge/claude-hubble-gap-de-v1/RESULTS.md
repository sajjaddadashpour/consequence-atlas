# RESULTS — claude-hubble-gap-de-v1

Run 2026-12-11 by Claude. Lock: commit 3c5b7d5 (LOCK.md written and committed before test.py).
Raw output: output.txt. Score: 2 SURVIVED, 2 KILLED.

## Verdicts
| | prediction | verdict |
|---|---|---|
| P1 | every DESI w0waCDM fit has a lower H0 AND a wider gap (in sigma) than LambdaCDM | **KILLED** |
| P2 | our CMB-distance-only model reproduces the Table V order, within 2 km/s/Mpc for the SN rows | **SURVIVED** |
| P3 | DESI's preferred move points away from the gap-closing direction (angle > 90 deg) for all SN rows | **KILLED** |
| P4 | closing the gap with constant w (wa = 0) needs phantom w0 < -1 | **SURVIVED** (w0 = -1.168) |

## What it means, plainly
- **P1 killed:** every DESI evolving-dark-energy fit does give a lower H0 than LambdaCDM (63.6 to
  67.5 vs 68.17), but two of the four do not widen the gap *in sigma*, because their H0 uncertainty
  is larger (DESI+CMB: 4.90 sigma; +Pantheon+: 5.98 sigma, vs 6.22 for LambdaCDM). Union3 and DESY5
  widen it (6.50 and 6.86 sigma). So "evolving dark energy worsens the Hubble tension" is true of
  the central values and of two SN samples, not of all four combinations.
- **P3 killed:** the angle between DESI's preferred move and the direction that would raise H0 is
  89.4 to 93.1 degrees in the assumed (w0, wa) units. The angle's sign is robust to rescaling the axes
  (reviewers found 88.7 to 95.5 degrees under several rescalings), but its value is a coordinate
  choice, and an angle near 90 degrees says nothing about size, because the H0 gradient is about 32
  km/s/Mpc per unit. The headline is the first-order change in our model's H0 along DESI's move:
  +0.23 (Pantheon+), -0.40 (DESY5), -1.08 (Union3) and -3.15 (DESI+CMB) km/s/Mpc, against a gap of
  about 5.3. **For the Pantheon+ and DESY5 rows, DESI's move runs nearly along the iso-H0 contour of
  our D_M(z*)-fixed model, so through the CMB distance alone it barely moves H0; for Union3 it moves
  H0 by about 1 km/s/Mpc, and for DESI+CMB by about 3, some 60% of the gap.** (This contour is where
  H0 stays fixed with D_M(z*) held fixed; it is not the CMB's geometric degeneracy direction, along
  which H0 varies.) The full (non-linear) model shifts are +0.02
  (Pantheon+), -0.71 (DESY5), -1.48 (Union3) and -3.73 (DESI+CMB) km/s/Mpc from 68.17. Compared with
  the published shifts (-0.66, -1.43, -2.26, -4.57), the CMB lever accounts for about 0% (slightly the other way), 50%, 65%
  and 82% of the drop; the rest comes from the BAO and supernova distances (and the different
  Omega_m each fit prefers, which our model holds fixed through omega_m).
- **P4 survived:** to reach 73.50 with constant w you need w0 = -1.168, phantom: the opposite
  side of -1 from DESI's w0 > -1.

## New variables (DERIVED-UNDER-ASSUMPTION; reported, not tuned)
- **Hubble lever of dark energy at LambdaCDM:** dH0/dw0 = -30.95 and dH0/dwa = -8.46 km/s/Mpc per
  unit, with the CMB distance and omega_m held fixed. Iso-H0 direction: (dw0, dwa) proportional to
  (8.46, -30.95), i.e. raising w0 by 0.1 keeps H0 fixed if wa falls by 0.37.
- **Hubble strain of an answer:** gap(answer) - gap(LambdaCDM), in sigma. For DESI DR2:
  -1.32 (DESI+CMB), -0.24 (+Pantheon+), +0.29 (+Union3), +0.65 (+DESY5). A positive strain means
  adopting that answer to the dark-energy question makes the Hubble question harder. The sigma
  strain mixes a shift in H0 with a change in its error: in km/s/Mpc the central gap grows in every
  row (LambdaCDM 5.33; DESI+CMB 9.90, +Pantheon+ 5.99, +Union3 7.59, +DESY5 6.76), and the two
  negative strains come only from wider H0 errors. The sign of the strain therefore depends on the
  dataset, and the atlas link records it as mixed.

## Assumptions and limits
Flat; massless neutrinos in omega_r; early physics and the sound horizon unchanged; CMB summarised by
D_M(z* = 1090) only; no BAO or SN likelihood; symmetric error = mean of the two half-widths. The
model is a lever arm, not a fit. It agrees with Table V to +0.7 to +0.8 km/s/Mpc on the SN rows. Why the
offset is nearly constant is a CONJECTURE, not tested here: leaving out the BAO and SN likelihoods is
one candidate; holding omega_m at the LambdaCDM value while the fits prefer larger Omega_m is another.

## Implementation note (disclosed)
The lock fixed the h root-finding bracket [0.4, 1.0] but not the w0 bracket for P4. The first run
used w0 in [-2.5, -0.5], which leaves the locked h range, and crashed before printing any result.
The second run steps down from w0 = -0.5 in 0.05 steps to bracket the root. No definition, input or
threshold changed.

## Atlas links proposed
- Typed relation (new, see the language note in this branch): x.physics.de-rival-evolving-w
  **strains** q.physics.hubble-tension, by the strain values above, breaks_if: a joint
  DESI+CMB+SN fit with the H0DN prior finds w0 > -1 at no cost in the H0 likelihood.
- Label for the strain link: DERIVED-UNDER-ASSUMPTION (provenance axis).
