# RESULTS — GWTC-5.0 population bound on cosmological coupling k (arXiv:2612.06749), forge 2026-12-07-0100-gwtc5-ccbh

LOCK: 1568b48 (committed 2026-12-07 01:19:42 CST, before reading the paper body and before any code; the LOCK header's "~01:30" was a guess — the commit time is the true one).
Test: test.py → output.txt (real run, python3 + scipy).
Paper: Jie Wu, Mengfei Sun, Jin Li, "Population Constraints on Cosmological Coupling and Gas Accretion from Binary Black Hole Mergers in GWTC-5.0", arXiv:2612.06749v1 (gr-qc, Mon 7 Dec 2026 list).

## Paper numbers used (IMPORTED, quoted from the PDF)
- Mass law M(t) = M_b (a/a_b)^k, χ(t) = χ_b (a/a_b)^(−2k), "cosmological coupling does not change J directly" (Eq. 1); k ≥ 0 prior.
- 259 BBHs (O1–O3: 69; O4a+O4b: 190); flat ΛCDM H0 = 67.9, Ωm = 0.3065 (Planck 2015).
- k: O1–O3 median 0.51 (+0.91/−0.34), 95% upper ~1.74 (MC s.e. ~0.08); O1–O4 median 0.22 (+0.15/−0.13), 68% [0.09, 0.37], 95% upper ~0.48 (MC s.e. ~0.015);
  "the width of the central 68% credible interval decreases from 1.25 to 0.28, a reduction of about 78%".
- "Increasing k from 0.125 to 0.75 lowered the log likelihood by about 20.3 with event spin measurements and by about 8.7 without them."
- GW231123 bound (k = 3, Δ ≥ 50 Myr; Eq. 8–9: u_max = min[(M_b^max/m_i)², g_Δ^(−2)], S = Σ m_i ∫ du/ℓ+(u)): cap 70 Msun → median ≈ 45 Msun (68% ≈ 35–54; TPHM 48, XO4a 36); cap 150 → median 0.
- Paper's own caveat: coupling "is a property of particular BH models rather than a necessary consequence of cosmic expansion".
- GW231123 point values (IMPORTED, LVK arXiv:2507.08219 abstract): m1 = 137 (+23/−18), m2 = 101 (+22/−50) Msun, χ1 = 0.9, χ2 = 0.80, z = 0.40. (LOCK's memory values 103 / 0.39 corrected.)
- Farrah et al. 2023 (arXiv:2302.07878): k = 3.11 (+1.19/−1.33) (IMPORTED via atlas reg.ccbh).

## Scored predictions (outputs from output.txt)
- P1 (Gaussian 95% within ±0.06 of 0.48): **SURVIVED.** 0.22 + 1.645×0.14 = 0.450 (−0.030); using the upper-side 0.15, 0.467 (−0.013). Posterior mildly right-skewed, as expected with a k ≥ 0 prior.
- P2 (Farrah vs GWTC-5 = 2.16 ± 0.05σ, ≥ 2): **SURVIVED.** 2.161σ (2.159σ with the +0.15 side). Farrah's 1σ lower edge (1.78) sits far above the new 95% bound (0.48),
  but because Farrah's own error is wide the formal clash is only ~2.2σ.
- P3 (w_eff(k95) > −0.2; k = 3 above the paper's 95% bound): **SURVIVED.** w_eff = −k/3 = −0.160 at k = 0.48 (−0.073 at the median; was −0.58 at the O1–O3 bound). A population of
  BHs with k ≤ 0.48 dilutes almost like matter; it cannot be the w ≈ −1 dark energy. Consistent with our 2026-11-17 forge (k ≤ 2.5 KILLED as the DE source).
- P4 (growth z 2→0.2 at k = 0.22 in [1.15, 1.30]; no detection claimed): **SURVIVED.** 1.2233 (+22%); k = 0.09/0.37/0.48 → 1.086/1.404/1.552; k = 3 → 15.6×.
  Median/σ = 1.57 (1.69 with the lower-side 0.13): k > 0 is preferred at < 2σ, and the paper does not claim a detection (its conclusion: the catalog "limits strong cosmological coupling").
- P5 (g_Δ in [1.005, 1.03]; 0 ≤ 45 ≤ m1+m2−140 g_Δ; zero at cap 150): **SURVIVED as written.** g_Δ = 1.0130 (z_m 0.40 → z_b 0.406; 1.0129 at z 0.39; Planck18 vs paper cosmology differ by 1e-5);
  mass ceiling 96.2 Msun ≥ 45 ≥ 0; both masses < 150 → zero. **Honest caveat:** my mass-only ceiling is the wrong mechanism. The paper's bound is driven by SPIN (coupling grows M at fixed J,
  diluting χ ∝ a^(−2k); a high merger spin with a capped birth mass needs angular momentum from prograde gas). The ceiling is a loose heuristic, not a theorem.

## Post-hoc (not locked)
- Eq. 8–9 at the LVK median point values, my own Bardeen–Press–Teukolsky ISCO code (r(0) = 6, r(0.998) = 1.237, r(−1) = 9; ℓ(0) = 2√3 checks): cap 70 → **S = 44.39 Msun**
  (primary 32.30 + secondary 12.09) vs paper median ≈ 45; with χ1 = 0.71 (LVK lower 90% edge) 33.3; cap 150 → 0.00. A point estimate is not a posterior median, but the match is close.
- O1–O3: Gaussian-upper-side 95% = 2.007 vs paper 1.74 (skewed, prior-bounded posterior). 68% width 1.25 → 0.28 = 77.6% reduction (paper "about 78%"). √N scaling (69 → 259) alone would give 0.645:
  the O1–O3 posterior was prior-dominated and spins add most of the information (ΔlnL 20.3 vs 8.7, 2.33×).
- Not reproduced: the hierarchical population inference itself (needs LVK posterior samples + injection sets; outside tonight's compute budget).

## What fails / limits
- Nothing in the arithmetic fails. The physics conclusion is MODEL-DEPENDENT: it assumes coupling keeps J fixed (the authors themselves list "cosmological coupling directly changes spin" as an
  untested alternative), a single accretion window, a power-law+peak birth-mass model and a delay index γ. A CCBH variant in which J also scales would escape the spin lever (the
  no-spin likelihood still penalises k, but ~2.3× more weakly). Single preprint, not refereed.

## Verdict
**REDUCES-TO-KNOWN** (Friedmann time–redshift + the CCBH mass law + Kerr ISCO thin-disk accretion). 5/5 locked predictions SURVIVED (P5 with a mechanism caveat).
For the atlas: a.prog.ccbh (k ≈ 3 as the dark-energy source, CONJECTURE, contested) gets a second, independent line of evidence against it — GW masses + spins, k < 0.48 at 95% —
on top of our 2026-11-17 cosmology kill. It stays CONJECTURE/contested (not "dead"): the result is one preprint inside one spin model.
