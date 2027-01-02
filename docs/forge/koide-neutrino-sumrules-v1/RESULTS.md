# RESULTS: Koide-texture neutrino mass sum rules (arXiv:2612.51154)

LOCK: a3491f1, committed before any code. Code: test.py. Environment: a temporary venv at /tmp/kv with sympy 1.14.0 and numpy 2.6.0. Raw output: output.txt.

## Verdict: SURVIVED on oscillation data, with a cosmology TENSION; the decisive test is NOT-TESTABLE-YET
5 of 5 scored predictions passed as locked (P1–P5). P6 is a forecast.
The silver-ratio relation Δm²31/Δm²21 = (1+√2)^4 = 33.971 sits within 1σ of every current data set.
However, the texture's absolute scale, Σmν ≈ 89 meV, is 39% above the DESI DR2+CMB ΛCDM 95% bound of 64 meV.

## Per prediction (real outputs)
- **P1 DERIVED, PASS (with a method note).** sympy returned exact 0 for (a) R = (1+√2)^4, (b3) the geometric-mean form of m1, (c) 2m1+m2−m3 = 0 and (d) the quadratic Koide ratio 2/3. For (b1), (b2), (e) and (f), sympy left unsimplified nested radicals. Their 50-digit numeric residuals are ≤1.1e-159. They vanish exactly under the elementary denestings √(6±4√2) = 2±√2, √(3±2√2) = √2±1 and √(18±12√2) = √6(√2±1), which I checked by hand: for example, (f) reduces to −12√2−4+4+12√2 = 0. Deviation from the LOCK: it said "simplify to exactly 0" by sympy. The zero is established by hand denesting plus numerics, not by sympy alone.
- **P2 PASS (reproduction of Table 2 from Table 1).** m1 = 16.941 meV, and the three forms span 0.0018 meV (16.9401, 16.9410, 16.9419). m2 = 18.996, m3 = 52.878, Σ = 88.816, mβ = 19.066. mββ at (π,π) / (π,0) / (0,0) = 4.749 / 7.049 / 18.333 meV. R_T1 = 33.9605 and R_th = 33.9706. All are within the locked tolerances. The paper's arithmetic is correct.
- **P3 PASS (silver ratio vs data).** Values are R_obs ± σ_R and the pull:
  - NuFIT 6.0 with SK: 33.551 ± 0.892, pull −0.47.
  - NuFIT 6.0 without SK: 33.832 ± 0.916, pull −0.15.
  - JUNO first result (7.50 ± 0.12) with NuFIT Δm²31: 33.507 ± 0.599, pull −0.78.

  All are below 2. Caveat: the paper's Table 1 value, Δm²21 = 7.388 (attributed to 207.2 JUNO live days), could not be matched to a public JUNO release tonight (UNVERIFIED-SOURCE). The published 59.1-day JUNO value is 7.50 ± 0.12. The paper's "0.03% agreement" comes from that input. With public values the agreement is about 1.2–1.4%, still inside 1σ.
- **P4 PASS as locked → TENSION.** Σ_pred = 88.82 (T1), 88.97 (N1), 89.28 (N2) and 88.97 (J1) meV, all in [85, 92]. That is 38.8–39.5% above the DESI DR2+CMB ΛCDM 95% limit of 64 meV, and below the w0wa limit of 160 meV. Diagnostic: under ΛCDM+DESI DR2 the normal-ordering m1 must be ≤ about 4.1 meV, while the texture needs about 17 meV. So the texture is disfavoured at >95% CL if ΛCDM and DESI DR2+CMB both hold. The bound depends on the model, so this is not a kill. The paper's statement that current cosmological bounds are "≲120 meV" is out of date by the DESI DR2 result (March 2025).
- **P5 PASS (uninformative).** mβ ≈ 19.1 meV is far below 450 meV, and mββ_max ≈ 18.4 meV is below 28 meV. The lab bound values are IMPORTED from memory and not re-fetched tonight.
- **P6 forecast, NOT-TESTABLE-YET.** This assumes IMPORTED JUNO 6-year precisions of 0.3% (Δm²21) and 0.2% (Δm²31), taken from memory, which gives σ_R ≈ 0.121. If today's central values persist, the pull is −3.46 (NuFIT with SK), −1.14 (NuFIT without SK) and −3.84 (JUNO first result). The locked claim, N1 > 3σ, holds. So JUNO's own programme can decide the relation. It depends on which Δm²31 is right.

## What this means (plain)
The paper's algebra and numbers check out. Its central relation fits today's oscillation data within 1σ. The texture, though, makes neutrinos heavier, about 89 meV in total, than the standard-cosmology bound allows (64 meV). Two outcomes would kill it: JUNO precision data moving the ratio away from 33.97, or future cosmology, if ΛCDM holds, confirming Σ < 64 meV. If DESI's dynamical-dark-energy hint is real, cosmology does not exclude it.

## Labels
The texture is CONJECTURE (Koide-type model building, with no accepted mechanism). The data are IMPORTED. The algebra is DERIVED. No PRR-specific prediction was tested. Reading "a discrete ratio fixing the absolute scale" as PRR would be ANALOGY-ONLY.
