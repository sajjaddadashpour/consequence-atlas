# RESULTS — alpha-knob test: when does silver look like gold?
Written 2026-12-04 (America/Regina), Chemist. All numbers below come from the JSON/log files in this folder; nothing is estimated by hand except the stated ratios computed by analyze.py or the one-line dimer arithmetic.

## 1. Lock integrity
- LOCK.md sha256 (recomputed now): `8cacde40d509e58e66129b570984efc4849120b8ab24e48a41ab8045d6919788`
- Value stored in LOCK.sha256 (written 13:45, before any code): `8cacde40d509e58e66129b570984efc4849120b8ab24e48a41ab8045d6919788`
- **MATCH. The lock was not changed.** Criteria were applied exactly as written (±20% on the relativistic effect Δ; c_match by interpolation; overall P1 PASS only if (a) and (b) both pass).

## 2. Stated deviations from the lock
1. **Basis.** Lock order was x2c-TZVPall, else ANO-RCC (uncontracted if needed), else an uncontracted all-electron basis. x2c-TZVPall is not in PySCF 2.15.1 (checked: "Unknown basis"). ANO-RCC is present but uncontracted it has 2057 primitives on Au, which was too heavy for this box, so I went to the third option: **Dyall v2z and v3z, all-electron and fully uncontracted** (checked: nao = nprimitives, 204 and 272 on Au). Same basis for rel and NR, as the lock requires. Primary = dyall-v3z HF; dyall-v2z HF and dyall-v3z PBE0 are the lock's "check" runs.
2. **Basis was not re-optimised at each c.** The Dyall basis was built for the real α. At c = 81.5 the Ag 1s core is compressed more than the basis was designed for. Effect not quantified.
3. **State exclusions.** At small c the Ag state ordering flips (HF: c = 60; PBE0: c = 65 and 60), i.e. the HOMO is no longer the 5s or the d9s2 excited-state character is lost. analyze.py flags these as "STATE FLIPPED" and excludes them from interpolation. The exclusion rule lives in analyze.py (state check on HOMO character and d/s occupations); it does not affect the P1 test point c = 81.53 or the interpolation window.
4. **Dimer (c) optional.** The first dimer fit for Ag2 at c' landed outside the fit window (R_e = 2.383 Å, window 2.42–2.58). dimer_refine.py re-centred three fits (Au2 NR, Ag2 NR, Ag2 at c'); it ran to completion in this session (about 8 min). It was not needed for the (a)/(b) verdict, which is why it is reported as supplementary.

## 3. Method
PySCF 2.15.1, atoms: UHF (HF) and UKS-PBE0 (check), spin=1, no symmetry. Relativity: sfX2C1e (scalar, one-electron) vs NR (c = 1e6), with `pyscf.lib.param.LIGHT_SPEED` = c = 1/α in atomic units. c scan: 137.036, 120, 110, 100, 90, 81.53, 75, 70, 65, 60 for Ag; Au at 137.036 and NR. s-d excitation = ΔSCF with MOM, d10s1 (2S) → d9s2 (2D, symmetry-broken d-hole; occupations checked 9/5 for Ag, 14/6 for Au). Orbital <r> via numerical grid (level 5). Point nucleus.
Convention: α'/α = 79/47 = 1.681, c' = 137.036·47/79 = 81.53.

## 4. Results (primary: dyall-v3z, HF)
Relativistic effect Δ for each observable. "Au" = Au at real α (c = 137.036). "Ag at α'" = Ag at c = 81.53 (α ≈ 1/81.5).

| observable | Ag @ real α | **Ag @ α' (1/81.5)** | **Au @ real α** | Ag(α')/Au | ±20%? | c_match | α_match/α |
|---|---|---|---|---|---|---|---|
| (a1) s contraction, 1 − <r>rel/<r>NR | 0.0553 | 0.1680 | 0.1646 | 1.020 | PASS | 82.3 | 1.665 |
| (a2) s stabilisation, ε_rel/ε_NR − 1 | 0.0780 | 0.2943 | 0.3160 | 0.931 | PASS | 79.8 | 1.718 |
| (b1) orbital s–d gap shift, eV | −1.169 | −3.789 | −3.666 | 1.034 | PASS | 82.7 | 1.658 |
| (b2) E(d9s2)−E(d10s1) shift, eV | −1.045 | −3.318 | −3.258 | 1.018 | PASS | 82.2 | 1.668 |

(Ag @ real α column: from the scan rows in section 6, computed as 1−0.9447, 1.0780−1, −1.169, −1.045.)

Robustness across the three completed atom scans (Ag(α')/Au ratio; match c; target 81.53):

| run | a1 | a2 | b1 | b2 | c_match range | P1 |
|---|---|---|---|---|---|---|
| dyall-v3z HF (primary) | 1.020 | 0.931 | 1.034 | 1.018 | 79.8–82.7 | PASS |
| dyall-v2z HF | 1.165 | 0.916 | 1.041 | 0.997 | 79.3–87.6 | PASS (a1 is within 3.5 points of the 20% edge) |
| dyall-v3z PBE0 | 1.021 | 0.948 | 1.008 | 1.029 | 80.1–82.5 | PASS |

Absolute levels (not just effects). These are NOT the same: Ag at α' is a close but not exact Au clone.

| v3z HF, eV | Ag @ α' | Au @ real α |
|---|---|---|
| orbital gap ε(ns) − ε(d) | 4.835 | 4.488 |
| E(d9s2) − E(d10s1) | 1.408 | 1.697 |
(PBE0: 1.777 vs 1.760 eV for the excitation.)

Sanity check against real data (nist_reference.txt: NIST ASD J-averaged 2D − 2S: Au 1.745 eV, Ag 3.971 eV). My scalar-rel excitation energies at real α: Au 1.697 (HF) / 1.760 (PBE0); Ag 3.681 (HF) / 4.065 (PBE0). This checks that the machinery is in the right range. Agreement is partly fortuitous: no spin-orbit, no correlation beyond PBE0, and ΔSCF with a symmetry-broken d-hole.

## 5. Supplementary (c): M2 bond length, PBE0 / dyall-v2z (uncontracted), sfX2C1e vs NR
Quadratic fit on 5 points at 0.04 Å spacing. All final fits are inside their windows.

| dimer | R_e NR (Å) | R_e rel (Å) | ΔR_e (Å) |
|---|---|---|---|
| Au2 @ real α | 2.778 | 2.518 | −0.260 |
| Ag2 @ real α | 2.666 | 2.575 | −0.091 |
| **Ag2 @ α' (c = 81.53)** | 2.666 | 2.408 | **−0.258** |

Ag2(α') / Au2 contraction ratio = 0.992 → within ±20%. Supplementary only; not part of the lock's pass rule. Caveats: a 5-point quadratic fit on a flat well (fit uncertainty not quantified), one basis, one functional, no ZPE, and the NR and rel curves use a basis built for real α.

## 6. Verdicts on locked predictions
| item | verdict | numbers |
|---|---|---|
| (a) valence-s contraction + stabilisation | **PASS** | Ag(α')/Au = 1.020 (<r>) and 0.931 (ε) in v3z HF; both inside ±20% in all three runs |
| (b) s–d gap (b1 orbital, b2 ΔSCF) | **PASS** | 1.034 and 1.018 in v3z HF; 1.008–1.041 and 0.997–1.029 across runs |
| (c) dimer bond contraction | PASS (optional, supplementary) | 0.992 |
| **P1 overall** | **PASS** | (a) and (b) both pass in v3z HF, v2z HF and v3z PBE0 |
| c_match | consistent with c' | v3z HF 79.8–82.7 (target 81.53); α_match/α = 1.658–1.718 vs 79/47 = 1.681; across all three runs 79.3–87.6 |

Nothing was INCONCLUSIVE or FAIL for the locked criteria. The only soft spot is the v2z <r> contraction for Au (0.142 vs 0.165 in v3z), which shows the basis sensitivity of the Au target of about 15%. That is why the ratio in v2z reaches 1.165.

## 7. Caveats
- **Scaling law.** The (Zα)² scaling of relativistic effects is ESTABLISHED (Dirac/Breit-Pauli; Pyykkö, Chem. Rev. 1988, 88, 563; Pyykkö, Annu. Rev. Phys. Chem. 2012, 63, 45 on the gold maximum). P1's step "Ag at α·79/47 ≈ Au at α" is the leading-order consequence of it, and the computation confirms it holds to within a few percent for these observables.
- **Counterfactual α is CONJECTURE-level physics.** Changing α in a chemistry code changes only the electrons' Dirac operator. A real universe with α = 1/81.5 would also change nuclear physics, binding energies, stellar nucleosynthesis, element stability and QED corrections, none of which is modelled here. So this test says what Ag's electrons would do on a fixed nucleus, not that such a world has silver or chemistry as we know it. Any atlas card must say so.
- **Method.** Scalar only (no spin-orbit; its size was not computed here). One-electron X2C (no picture-change correction of the two-electron part). HF has no correlation; PBE0 is a check, not a benchmark. Point nucleus. ΔSCF for the d9s2 state uses a symmetry-broken d-hole.
- **Basis.** Uncontracted Dyall v2z/v3z, designed for real α, not re-optimised at c = 81.5 (see deviations). v2z vs v3z changes the Au <r> contraction by about 15%.
- **Out of range.** Below c ≈ 65 (Ag) the orbital ordering flips and the observables are no longer comparable. That is a limit of the "Ag = Au" trend, and the point c′ is well inside the good region.
- Not tested: p-block, 4f and lanthanide contraction, Au's actual 6s–5d coupling beyond scalar level, solid-state or colour of gold (the usual 5d→6s absorption claim), and the effect on Hg/Tl/Pb.

## 8. Files
LOCK.md, LOCK.sha256, atom_scan.py, analyze.py, analysis_output.md (full per-c tables for all three runs), results_dyall-v3z_HF.json, results_dyall-v2z_HF.json, results_dyall-v3z_PBE0.json, dimer_scan.py, results_dimer_PBE0_v2z.json, dimer_refine.py, results_dimer_refine.json, nist_reference.txt, logs.

## Appendix: full analyze.py output
### results_dyall-v3z_HF.json

| atom | 1/alpha (=c) | <r>ns rel/NR | eps_ns rel/NR | orb gap eps(ns)-eps(d) eV | Δgap vs NR eV | E(d9s2)-E(d10s1) eV | Δ(s→d) vs NR eV | state check |
|---|---|---|---|---|---|---|---|---|
| Au | NR (c=1e6) | 1.0000 | 1.0000 | 8.153 | +0.000 | 4.955 | +0.000 | ok |
| Au | 137.036 | 0.8354 | 1.3160 | 4.488 | -3.666 | 1.697 | -3.258 | ok |
| Ag | NR (c=1e6) | 1.0000 | 1.0000 | 8.624 | +0.000 | 4.726 | +0.000 | ok |
| Ag | 137.036 | 0.9447 | 1.0780 | 7.456 | -1.169 | 3.681 | -1.045 | ok |
| Ag | 120.000 | 0.9269 | 1.1063 | 7.069 | -1.556 | 3.340 | -1.386 | ok |
| Ag | 110.000 | 0.9121 | 1.1313 | 6.741 | -1.884 | 3.052 | -1.674 | ok |
| Ag | 100.000 | 0.8923 | 1.1671 | 6.290 | -2.334 | 2.658 | -2.068 | ok |
| Ag | 90.000 | 0.8647 | 1.2215 | 5.643 | -2.981 | 2.097 | -2.629 | ok |
| Ag | 81.528 | 0.8320 | 1.2943 | 4.835 | -3.789 | 1.408 | -3.318 | ok |
| Ag | 75.000 | 0.7980 | 1.3818 | 3.934 | -4.690 | 0.629 | -4.097 | ok |
| Ag | 70.000 | 0.7646 | 1.4824 | 2.970 | -5.654 | -0.194 | -4.921 | ok |
| Ag | 65.000 | 0.7222 | 1.6357 | 1.609 | -7.016 | -1.351 | -6.077 | ok |
| Ag | 60.000 | 0.6676 | 1.8914 | -0.466 | -9.090 | -3.117 | -7.844 | STATE FLIPPED – excluded |

| observable (relativistic effect) | Au @ real α | Ag @ c'=81.53 | Ag/Au | within ±20%? | c_match (Ag=Au) | α_match/α | P1 ±20% window on c |
|---|---|---|---|---|---|---|---|
| <r> contraction 1-ratio | 0.1646 | 0.1680 | 1.020 | PASS | 82.29 | 1.665 | c∈[75.8,91.1] |
| eps_ns stabilization ratio-1 | 0.3160 | 0.2943 | 0.931 | PASS | 79.75 | 1.718 | c∈[75.2,86.0] |
| Δ orbital s-d gap (eV) | -3.6657 | -3.7891 | 1.034 | PASS | 82.67 | 1.658 | c∈[76.9,90.6] |
| Δ s→d excitation (eV) | -3.2580 | -3.3180 | 1.018 | PASS | 82.17 | 1.668 | c∈[76.4,90.3] |

### results_dyall-v2z_HF.json

| atom | 1/alpha (=c) | <r>ns rel/NR | eps_ns rel/NR | orb gap eps(ns)-eps(d) eV | Δgap vs NR eV | E(d9s2)-E(d10s1) eV | Δ(s→d) vs NR eV | state check |
|---|---|---|---|---|---|---|---|---|
| Au | NR (c=1e6) | 1.0000 | 1.0000 | 8.019 | +0.000 | 4.963 | +0.000 | ok |
| Au | 137.036 | 0.8583 | 1.3124 | 4.427 | -3.592 | 1.688 | -3.275 | ok |
| Ag | NR (c=1e6) | 1.0000 | 1.0000 | 8.592 | +0.000 | 4.762 | +0.000 | ok |
| Ag | 137.036 | 0.9451 | 1.0771 | 7.425 | -1.166 | 3.728 | -1.034 | ok |
| Ag | 120.000 | 0.9275 | 1.1048 | 7.041 | -1.551 | 3.391 | -1.371 | ok |
| Ag | 110.000 | 0.9128 | 1.1292 | 6.715 | -1.876 | 3.108 | -1.654 | ok |
| Ag | 100.000 | 0.8932 | 1.1640 | 6.271 | -2.321 | 2.723 | -2.040 | ok |
| Ag | 90.000 | 0.8663 | 1.2165 | 5.636 | -2.955 | 2.174 | -2.588 | ok |
| Ag | 81.528 | 0.8349 | 1.2861 | 4.851 | -3.740 | 1.498 | -3.264 | ok |
| Ag | 75.000 | 0.8032 | 1.3688 | 3.987 | -4.605 | 0.750 | -4.012 | ok |
| Ag | 70.000 | 0.7730 | 1.4626 | 3.074 | -5.518 | -0.042 | -4.804 | ok |
| Ag | 65.000 | 0.7361 | 1.6038 | 1.802 | -6.789 | -1.153 | -5.915 | ok |
| Ag | 60.000 | 0.6902 | 1.8363 | -0.110 | -8.702 | -2.842 | -7.605 | STATE FLIPPED – excluded |

| observable (relativistic effect) | Au @ real α | Ag @ c'=81.53 | Ag/Au | within ±20%? | c_match (Ag=Au) | α_match/α | P1 ±20% window on c |
|---|---|---|---|---|---|---|---|
| <r> contraction 1-ratio | 0.1417 | 0.1651 | 1.165 | PASS | 87.59 | 1.565 | c∈[80.4,97.3] |
| eps_ns stabilization ratio-1 | 0.3124 | 0.2861 | 0.916 | PASS | 79.27 | 1.729 | c∈[74.6,85.6] |
| Δ orbital s-d gap (eV) | -3.5923 | -3.7404 | 1.041 | PASS | 82.94 | 1.652 | c∈[77.0,91.1] |
| Δ s→d excitation (eV) | -3.2750 | -3.2641 | 0.997 | PASS | 81.42 | 1.683 | c∈[75.6,89.5] |

### results_dyall-v3z_PBE0.json

| atom | 1/alpha (=c) | <r>ns rel/NR | eps_ns rel/NR | orb gap eps(ns)-eps(d) eV | Δgap vs NR eV | E(d9s2)-E(d10s1) eV | Δ(s→d) vs NR eV | state check |
|---|---|---|---|---|---|---|---|---|
| Au | NR (c=1e6) | 1.0000 | 1.0000 | 4.850 | +0.000 | 4.994 | +0.000 | ok |
| Au | 137.036 | 0.8520 | 1.3515 | 1.798 | -3.052 | 1.760 | -3.234 | ok |
| Ag | NR (c=1e6) | 1.0000 | 1.0000 | 4.920 | +0.000 | 5.104 | +0.000 | ok |
| Ag | 137.036 | 0.9490 | 1.0907 | 3.965 | -0.955 | 4.065 | -1.039 | ok |
| Ag | 120.000 | 0.9330 | 1.1231 | 3.650 | -1.269 | 3.725 | -1.379 | ok |
| Ag | 110.000 | 0.9197 | 1.1515 | 3.384 | -1.535 | 3.438 | -1.666 | ok |
| Ag | 100.000 | 0.9020 | 1.1920 | 3.020 | -1.900 | 3.030 | -2.074 | ok |
| Ag | 90.000 | 0.8777 | 1.2528 | 2.497 | -2.423 | 2.487 | -2.618 | ok |
| Ag | 81.528 | 0.8490 | 1.3332 | 1.844 | -3.075 | 1.777 | -3.327 | ok |
| Ag | 75.000 | 0.8192 | 1.4285 | 1.117 | -3.802 | 1.009 | -4.095 | ok |
| Ag | 70.000 | 0.7898 | 1.5365 | 0.339 | -4.581 | 0.209 | -4.896 | ok |
| Ag | 65.000 | 0.7188 | 1.8292 | 0.912 | -4.008 | 9.225 | +4.121 | STATE FLIPPED – excluded |
| Ag | 60.000 | 0.6672 | 2.1093 | -1.305 | -6.225 | 8.262 | +3.158 | STATE FLIPPED – excluded |

| observable (relativistic effect) | Au @ real α | Ag @ c'=81.53 | Ag/Au | within ±20%? | c_match (Ag=Au) | α_match/α | P1 ±20% window on c |
|---|---|---|---|---|---|---|---|
| <r> contraction 1-ratio | 0.1480 | 0.1510 | 1.021 | PASS | 82.32 | 1.665 | c∈[75.6,91.4] |
| eps_ns stabilization ratio-1 | 0.3515 | 0.3332 | 0.948 | PASS | 80.14 | 1.710 | c∈[75.4,86.7] |
| Δ orbital s-d gap (eV) | -3.0520 | -3.0752 | 1.008 | PASS | 81.79 | 1.675 | c∈[76.1,89.7] |
| Δ s→d excitation (eV) | -3.2337 | -3.3273 | 1.029 | PASS | 82.51 | 1.661 | c∈[76.7,90.5] |
