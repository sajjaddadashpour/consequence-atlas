# LOCK — complete three-loop binding coefficient C50 of the Lamb shift (arXiv:2612.26383)
Locked: 2026-12-17 ~01:30 CST, before any code was run.
Paper: Zhengwen Liu (Southeast University), "Complete Three-Loop Binding Correction to the Lamb Shift", arXiv:2612.26383v1 [hep-ph], submitted 2026-12-16 11:23 UTC (05:23 CST), Thursday 17 Dec list. Single author, not refereed. The author states LLMs assisted with scripts and editing.
Disclosure: NOT BLIND. I read the abstract, Eq. 1-5, Table I, Table II and the spectroscopic-implications paragraph before locking, and did rough mental arithmetic on the prefactor (≈32 Hz per unit C50), the 0.34/11 kHz figures and the He+ finite-size sensitivity (P8) before writing this file. Text copy: paper-v1.txt (pdftotext of v1).

## Inputs (IMPORTED)
From the paper:
- Eq. 1: ΔE_nS^(L) = (α^L/π^L) (Zα)^4 m_r^3/(n^3 m^2) [X41 L + X40 + Zα X50 + ...], X = A, B, C for L = 1, 2, 3.
- Table I (contributions to C50): (a) SE −7.81874639891726; (b) VP ≤1 radiative photon 8.32168890361643; (c) −0.45158728805038; (d) −1.02296953256799; VP subtotal 6.84713208299806; (e) −0.77382611334296; (f) 0.23017447506705; (g) −1.08791372244818; (h) −0.06965814864970; (i) −0.11745817418354; LbL subtotal −1.81868168355733; C50 = −2.7902959994765(1).
- Text: sets (a),(c)-(i) sum to −11.1119849030930; (a)+(b) = +0.50, "6% of (b)"; LbL = 65% of C50; LbL = 2% of B50; SE = 97% of A50; Π2(C) "2.19π ≃ 6.88 ... offsets 88% of the self-energy contribution".
- Table II (subsets of (b), in units of π): −0.021458354622, −0.390151740487, 1.012985056350, 0.077245964134, 2.191245641513, 0.037331399526, −0.012608357732, −0.245713760916; sum 2.648875847767; earlier sum 2.6519(6).
- A50 = (139/32 − 2 ln 2)π + 5π/48; B50 (this work) = −21.554506 vs −21.55447(13); B50 LbL = −0.122916230π.
- Prefactor of C50 in ΔE_1S/h with CODATA 2022: 31.99 Hz (H), 1.025 kHz (4He+).
- Shifts: ΔE_1S/h = −89.27 Hz (H), −2.860 kHz (4He+); LbL alone −58 Hz, −1.86 kHz; replacing CODATA 2022 estimate C50 = −3.3 ± 10.5 raises 1S by 16 Hz (H), 0.52 kHz (He+); removed uncertainties 0.34 kHz, 11 kHz; 1S-2S contribution +78 Hz (H, "seven to eight times the experimental uncertainty"), +2.5 kHz (He+); He+ 1S-2S uncertainty removed 9.4 kHz.
External (IMPORTED): CODATA 2022 (NIST allascii, fetched tonight): α = 7.2973525643e-3; m_e c^2 = 0.51099895069 MeV; h = 4.135667696e-15 eV/Hz; m_p/m_e = 1836.152673426; m_α/m_e = 7294.29954171; r_p = 0.84075(64) fm; r_α = 1.6785(21) fm; ƛ_C = 386.15926744 fm; R∞ c = 3.2898419602500(36)e15 Hz. H 1S-2S measured: 2466061413187035(10) Hz (Parthey 2011 PRL 107, 203001), 2466061413187018(11) Hz (Matveev 2013 PRL 110, 230801).

## Definitions (ASSUMED)
- Prefactor P(Z) = (α/π)^3 (Zα)^5 (m_r/m_e)^3 m_e c^2 / h, n = 1, nonrecoil, point nucleus; m_r/m_e = 1/(1 + m_e/M) with M the nuclear mass (proton or α particle; nuclear masses, not atomic).
- nS shift scales as 1/n^3, so 1S-2S frequency contribution = −ΔE_1S (1 − 1/8) ... i.e. ν(1S-2S) changes by (7/8)|ΔE_1S| when ΔE_1S < 0.
- Leading finite-size shift of nS (for P6, P8): E_FS = (2/3)(Zα)^4 (m_r/m_e)^3 m_e c^2 (r/ƛ_C)^2 / n^3. Higher-order finite-size terms ignored (ASSUMED, relative size ~Zα).
- "Inferred r_p shift" (P6) = Δν(1S-2S) / (∂ν_FS(1S-2S)/∂r) holding everything else fixed (single-transition sensitivity, ASSUMED simplification of the global adjustment).

## Predictions (falsifiable, numeric tolerance)
- P1 (bookkeeping): sum of the nine Table I entries equals C50 within 1e-12; VP and LbL subtotals reproduce within 1e-12; (a)+(c)…(i) = −11.1119849030930 within 1e-12; Table II sum reproduces 2.648875847767 within 1e-11 and ×π reproduces (b) within 1e-10.
- P2 (fractions): LbL/C50 = 65% ± 0.5 pp; B50 LbL / B50 = 2% ± 0.5 pp; SE share of A50 = 97% ± 0.5 pp; Π2(C)·π = 6.88 ± 0.01 and offsets 88% ± 1 pp of (a); (a)+(b) = 0.50 ± 0.01 and 6% ± 0.5 pp of (b); A50 formula = 9.62 ± 0.01; |B50(this) − B50(CODATA)| < 1σ (0.13e-3).
- P3 (prefactor, from CODATA 2022 only): P(1) = 31.99 ± 0.01 Hz; P(2) = 1.025 ± 0.001 kHz.
- P4 (shifts): −89.27 ± 0.02 Hz; −2.860 ± 0.002 kHz; LbL −58 ± 0.5 Hz and −1.86 ± 0.01 kHz; change vs CODATA estimate +16 ± 0.5 Hz and +0.52 ± 0.01 kHz; removed uncertainty 0.34 ± 0.005 kHz and 11 ± 0.5 kHz; He+ 1S-2S removed uncertainty 9.4 ± 0.05 kHz; 1S-2S contribution +78 ± 0.5 Hz (H), +2.5 ± 0.05 kHz (He+); ratio of +78 Hz to the 1S-2S experimental uncertainty lies in [7, 8] for both Parthey 2011 (10 Hz) and Matveev 2013 (11 Hz).
- P5 (gap-closing check, Table II): the only Table II entry that disagrees with the earlier value by more than 3 of its quoted σ is Π3(C) (paper: "0.3% below ... well outside its quoted uncertainty").
- P6 (DERIVED consequence, not in the paper): the C50 update (central −3.3 → −2.7903) moves the H 1S-2S theory by < 20 Hz, and the single-transition proton radius inferred from H 1S-2S moves by < 1e-4 fm, i.e. < 1/6 of CODATA's u(r_p) = 0.00064 fm. So this result cannot bear on the proton-radius puzzle. Also |Δν/ν(1S-2S)| < 1% of u_r(R∞) = 1.1e-12.
- P7 (DERIVED): the H 1S-2S contribution of the removed C50 uncertainty (10.5 × P(1) × 7/8) exceeds the 1S-2S experimental uncertainty (10 Hz) — i.e. before this paper, C50 alone was a theory error larger than the experiment's. Expect ≈ 294 Hz.
- P8 (DERIVED, He+): the 4He+ 1S-2S uncertainty from CODATA u(r_α) = 0.0021 fm (leading finite-size formula) exceeds 9.4 kHz (the uncertainty this paper removes) by a factor > 3, i.e. the paper's statement that the α radius now limits the prediction holds. Report also with muonic-He r_α = 1.67824(83) fm (Krauth 2021, IMPORTED from memory, not re-checked tonight).
- Not testable tonight (NOT-TESTABLE-YET): the C50 value itself (needs an independent three-loop computation); the 0.3% Π3 disagreement with Eides & Shelyuto (paper's own spectral-function check is quoted, not reproducible offline).
