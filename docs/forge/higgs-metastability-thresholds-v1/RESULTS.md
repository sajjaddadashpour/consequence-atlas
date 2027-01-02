# RESULTS — higgs-metastability-thresholds (2027-01-02)
LOCK committed first: 16932f3. Code: test.py (numpy 2.5.5, scipy 1.18.1). Raw output: outputs.txt. Not blind (Sec 2–4.1 read before locking).

## Outputs (real, copied from outputs.txt)
P1 [DERIVED check] Eq.(35)+(37) vs direct numerics (argmax of V'/h on a 40001-point log grid + scalar refine), 6 random spectra (3 with a massive BSM Dirac fermion, 3 adding a massive BSM scalar):
  worst relative difference in m_crit^2 = 6.2e-16; h_max agrees to <=4.4e-9. PASS.
P2 [DERIVED] conventional limit (all M=0): h_max/h_I = 0.47236655 vs e^-3/4 = 0.47236655 (3.4e-10); m_crit^2 = e^-3/2 (2/(4pi)^2)|Sum n gamma^2| h_I^2 to 4.2e-16. PASS.
P3 [DERIVED] C = 0.9868, M*^2 = 0.3 e^-3/2 gamma* h_I^2: Eq.(46) h_max^2 0.156191 vs exact 0.157235 (0.7%, tol 5%); Eq.(47) F_max 0.034469 vs exact 0.035758 (3.6%, tol 10%). PASS. (Info: Eq.(44) fixed point matches exact to 8.7e-9.)
P4 [DERIVED] fermion mass 0 -> 0.99 of saturation, 25 points: m_crit^2 falls monotonically 0.10309 -> 0.00025006 (m_crit ratio 0.049, i.e. ~20x lower); 0 increases. PASS.
P5 [IMPORTED benchmark, ASSUMED frozen couplings y_t=0.80, g2=0.62, g1=0.36 at mu_I; no RG running]:
  mu_I fixed by conventional 5 TeV -> mu_I = 11.10 TeV for y=2.9; M_Psi^2/(e^-3/2 gamma mu_I^2) = 0.733 (below saturation).
  Refined m_crit = 1.103 TeV (paper: ~1 TeV). Sensitivity: y=2.8 -> 1.298 TeV; y=3.0 -> 0.908 TeV. Inside [0.5, 2.0] TeV. PASS.
P6 not scored (ANALOGY-ONLY).

## Verdict: REDUCES-TO-KNOWN (algebra correct), benchmark SURVIVED
- The paper's master formulas (35)+(37) are exact consequences of the one-loop Coleman–Weinberg potential with m^2 = M^2 + gamma h^2; my direct numerics reproduce them to machine precision. This is known physics (CW 1973 + the conventional metastability bound), carefully extended; it is not new physics and not a prediction about nature by itself.
- The headline effect is real at one loop: a field-independent fermion mass near the instability field can cut the critical Higgs mass by more than an order of magnitude (P4: 20x near saturation). The same sensitivity near saturation is why the paper itself says the strongest reductions are sensitive to higher orders — I did not test two-loop effects.
- The 9.2 TeV / y=2.9 benchmark (5 TeV -> 1 TeV) is reproduced to ~10% with frozen couplings; the bound (1.1 TeV) sits below the fermion mass (9.2 TeV), which matches the paper's "bound below the mass of the fermion responsible" claim.
- What this does NOT show: that the metastability-bound explanation of the hierarchy problem (Khoury & Steingasser 2022) is right. That remains CONJECTURE. The physical Higgs (125 GeV) still needs the instability scale pulled down from the SM value by new heavy fermions, which must also keep the vacuum lifetime long — that tension is the falsifiable part (collider searches for vector-like leptons with large Yukawas), not tested here.
- PRR: no PRR-specific prediction. "Minimum and maximum merging" as a mirror picture is ANALOGY-ONLY.

## Review addendum (2027-01-02, after Mathematician review; locked test unchanged)
- Equation numbers above follow the arXiv HTML version. HTML Eqs. (35) and (37) are Eqs. (3.9) and (3.11) in the PDF.
- The ~20x reduction in P4 depends on the chosen scan endpoint (0.99 of saturation) and is not a general result. The paper's claim is "more than an order of magnitude" at one loop.
