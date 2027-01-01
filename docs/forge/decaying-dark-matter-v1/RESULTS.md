# RESULTS — decaying-dark-matter (arXiv:2612.47635)

LOCK committed first (forge repo commit 2d4cef4), before any code. Code: check.py. Real output: output.txt. Post-lock diagnostic: diagnostic.py, diagnostic_output.txt.

Verdict: REDUCES-TO-KNOWN for the core degeneracy. 3 of 7 locked predictions passed in full (P1, P2, P5); P3, P4, P6 and P7 failed. Counting the three P6 sub-checks separately, 5 of 9 checks passed. The paper's headline bound is not refuted.

- P1 PASS (DERIVED from IMPORTED): 1 km/s/Mpc = 1.022712e-3 Gyr^-1. 3.05 km/s/Mpc gives 320.59 Gyr vs the paper's 321; all other locked conversions agree within 1.68%.
- P2 PASS (DERIVED): the effective-lifetime lower bound rises by 19.34% over Nygaard et al. (3.72e-3 Gyr^-1, verified in Nygaard et al. arXiv:2011.01632), matching "19%". The decay-rate upper bound itself falls by 16.21%. The two data comparisons use different data sets; attributing the whole gain to DESI DR2, as the paper does, was not tested.
- P3 FAIL, one sub-check (DERIVED): Table 5 gives sigma(Gamma_eff) = 4.25 at f = 0.25 and prints sigma(Gamma_dcdm) = 16.7; 4.25/0.25 = 17.00 (1.80% apart, tolerance 1%). The other two entries pass (8.46 vs 8.5; 4.24 vs 4.24). This is a minor table discrepancy. The three sigma(Gamma_eff) values span 0.47% (limit 0.5%). Half-normal 95% limits give 139.9, 140.5 and 140.2 Gyr vs 140, 141 and 140.
- P4 FAIL (IMPORTED comparison): Sec. III.1 says "the decay rate is sampled in Γ_dcdm ∈ [0, 30] km s⁻¹ Mpc⁻¹", but Table 3 reports Γ_dcdm < 90.4 for DESI DR2 + Pantheon+ (no CMB). The same values appear in the PDF and HTML. Either that run used a different prior or the table has an error. Baseline 24.9 is within the prior.
- P5 PASS (ASSUMED toy cosmology): present (baryons + remaining CDM) gives Omega_m = 0.3001 (no decay), 0.2895 (f = 1) and 0.2901 (f = 0.25), vs the tabulated posterior mean 0.2977; all within 3%. Neutrinos are neglected and posterior means need not combine exactly.
- P6 FAIL overall (ASSUMED toy cosmology, DERIVED integration):
  - P6a FAIL: at Gamma_eff = 3.05, the fraction of CDM lost by today ranges from 0.03497 (f = 0.1) to 0.04211 (f = 1), against the linear value 0.04303; f = 0.1 differs by 18.7% (tolerance 3%). Present dark radiation differs by 21.38% between f = 0.1 and f = 1 (tolerance 5%). In absolute terms that dark-radiation difference is small: 0.01817 vs 0.02312 of the initial CDM.
  - P6b PASS: at Gamma_eff = 20 the same separation is 74.07%, a factor 3.46 larger (threshold 3).
  - P6c formal PASS, not informative: the locked energy-balance tolerance was normalized to the huge initial density at a = exp(-10), so cancellation made it meaningless (absolute errors 1 to 10). The post-lock diagnostic starting at a = exp(-3) closes the balance to about 4e-9 of the final density. The unstable density itself matched the analytic solution to 4e-12.
  - My tolerance in P6a was stricter than needed for the paper's actual claim, which concerns the response of observed f sigma_8. Still, the degeneracy is only linear-order and weakens for small f.
- P7 FAIL (ASSUMED toy prior): uniform f in [0,1], uniform Gamma in [0,30] and a hard cut on f*Gamma give baseline f < 0.848 vs 0.82 (within 0.05) and Gamma < 25.44 vs 24.9 (within 10%), but no-CMB f < 0.945 vs 0.86 (outside 0.05). This rejects only my crude toy. It does show that marginal limits on f and Gamma can appear when the likelihood constrains only their product, which reconciles the abstract's wording with the marginal limits in Table 3.

What this means (plain): the paper reports no detection of dark-matter decay. Its main structural point, that for long lifetimes cosmological data constrain f*Gamma, was already stated by Poulin, Serpico & Lesgourgues (2016) and Nygaard et al. (2021). The numerical limit is a modest update from one unrefereed preprint. The forecast RSD-only sensitivity is, by the authors' own statement, weaker than current data: the forecast 95% limit is 6.97 km/s/Mpc, 2.29 times the present 3.05.

Scope: no CLASS or MCMC rerun; the paper does not publish the derivatives needed to rebuild the Fisher forecast. Not blind (LOCK written after reading the numbers).

PRR relevance (CONJECTURE): if the atlas tracks a sustaining chain, this constrains how slowly the cold-dark-matter reservoir can leak into radiation without changing its other roles. It also shows two different hidden parameters producing nearly the same observed record. No PRR-specific prediction was tested.
