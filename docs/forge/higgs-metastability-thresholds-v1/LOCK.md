# LOCK — Higgs metastability bound near mass thresholds
Date: 2027-01-02 ~01:40 America/Regina. Written and committed BEFORE any code.

## Source (IMPORTED)
Fitzpatrick & Steingasser, "The Higgs mass on the edge: the metastability bound near mass thresholds",
arXiv:2612.51115v1 [hep-ph], 31 Dec 2026 (single unrefereed preprint). Read from arxiv.org/html/2612.51115v1.
Saturday: arXiv RSS for 2 Jan 2027 is empty (no weekend announcement), so the pick comes from the Fri 1 Jan list items not forged last night.

Quoted claims:
- Eq.(27) one-loop potential with m_k^2 = M_k^2 + gamma_k h^2 (MSbar, d=3/2 scalars/fermions, 5/6 gauge; n_k<0 for fermions).
- Eq.(35): m_h^2 < F_max = -(2 h_max^2/(4pi)^2) Sum_k n_k gamma_k^2 + (2/(4pi)^2) Sum_a n_a M_a^2 gamma_a ln(1+gamma_a h_max^2/M_a^2).
- Eq.(37): 0 = (4pi)^2 lambda + Sum_k n_k gamma_k^2 [ln((M_k^2+gamma_k h_max^2)/mu^2) - d_k + 3/2].
- Eq.(22),(26) conventional limit: h_max = e^{-3/4} mu_I, m_h^2 < e^{-3/2} |beta| mu_I^2.
- Eq.(44) h_max^2 = e^{-3/2} h_I^2 (1+M*^2/(gamma* h_max^2))^{-C};  Eq.(46) C~1: h_max^2 ~ e^{-3/2} h_I^2 - M*^2/gamma*;  Eq.(47) F_max approx.
- Sec 3.3: a field-independent FERMION mass lowers the bound (for fixed h_I, gamma*).
- Sec 4.1 benchmark: M_Psi ~ 9.2 TeV, y_Psi(M_Psi) ~ 2.9: critical Higgs mass 5 TeV (conventional) -> 1 TeV (refined). n_Psi=-4, gamma_Psi=y^2/2.

## Definitions (locked)
- "Exact" critical mass: for the potential Eq.(27) at fixed mu, lambda, spectrum, m_crit^2 = sup of the tree parameter m^2
  (converted to m_h^2 via Eq.(28)) for which V_eff(h) has a local minimum at h>0, found by DIRECT numerics
  (root-finding on V'(h) and V''(h) = 0 simultaneously), NOT by the paper's master formulas. mu fixed, couplings frozen.
- Toy spectra: top-like SM fermion (n=-12, M=0), gauge-like boson (n=+6, d=5/6, M=0), BSM Dirac fermion (n=-4, d=3/2, M>0),
  optional BSM scalar (n=+1, d=3/2, M>0). Units arbitrary (mu=1) except P5 (TeV).

## Predictions (locked, with tolerances)
P1 [DERIVED check of paper algebra] For >=4 random spectra incl. M_a>0 fermions and a scalar, F_max from Eqs.(35)+(37)
   equals the direct-numerics m_crit^2 to relative 1e-5. FAIL if any spectrum differs by more.
P2 [DERIVED] M_a->0: direct numerics gives h_max/mu_I = e^{-3/4} and m_crit^2 = e^{-3/2} (2/(4pi)^2)|Sum n gamma^2| mu_I^2, rel 1e-5.
P3 [DERIVED] Fermion-dominated single species (SM share C>=0.98), M*^2 = 0.3 e^{-3/2} gamma* h_I^2: Eq.(46) h_max^2 within 5% of exact,
   Eq.(47) F_max within 10% of exact.
P4 [DERIVED] Sign: at fixed h_I and gamma*, m_crit^2 decreases monotonically as M_Psi (fermion) goes from 0 to the saturation value
   (>=20 grid points). FAIL on any increase.
P5 [IMPORTED benchmark + ASSUMED reduction] Benchmark reproduction with frozen one-loop couplings at mu*=mu_I:
   ASSUMED y_Psi(mu_I)=2.9, y_t(mu_I)=0.80, g, g' contributions included via gauge bosons with g2=0.62, g1=0.36 (approx. TeV values),
   lambda-anomalous-dimension neglected (as paper, Eq.25). mu_I fixed by the paper's conventional 5 TeV via Eq.(26).
   Prediction: refined critical mass with M_Psi=9.2 TeV lies in [0.5, 2.0] TeV (paper: ~1 TeV). Factor-2 tolerance because
   I do not run the RG (paper does) and the point is near saturation. Also record sensitivity to y in [2.8, 3.0].
P6 [CONJECTURE / PRR] No PRR-specific prediction. Any reading of "the bound is a mirror condition where min and max merge"
   is ANALOGY-ONLY and will not be scored.

Verdict rules: P1-P4 all pass and P5 pass -> REDUCES-TO-KNOWN (the algebra is one-loop CW; correct) with benchmark SURVIVED.
P5 outside tolerance -> benchmark FAIL noted (could be my frozen-coupling assumption). Not blind: I read Sec 2-4.1 before locking.
