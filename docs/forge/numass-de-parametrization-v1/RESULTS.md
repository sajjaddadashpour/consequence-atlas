# RESULTS — numass vs DE parametrization (arXiv:2612.16569), 2026-12-12

LOCK commit 4b9aa1b (01:15:02 CST; the "~01:25" in LOCK.md text was an estimate, the commit time is authoritative). test.py run once after the lock; output.txt is the verbatim output.

## Real outputs
- P1 KILLED (bookkeeping, tiny): 8/9 Delta chi2 cells match to 0.000; Pantheon+ MPL: 12384.375 - 12390.909 = -6.534, Table prints -6.54 (residual 0.006 > 0.002 tolerance). Rounding/transcription slip, no physics consequence.
- P2 SURVIVED: all 9 Delta ln Z match lnZ differences to 0.000.
- P3 SURVIVED (not blind): wa = alpha*w0 (PL) and alpha*w0/2 (MPL) from table centres; largest residual 0.0104 (Union3 MPL: -0.9204 vs -0.91).
- P4 SURVIVED: Eqs. 6 and 7 equal direct integration to < 1e-15 relative at z = 0.5, 2, 30; MPL slope at z = 1e4 = -2.099919 vs 3+6w0 = -2.1. (DERIVED: the paper's density formulas are correct.)
- P5 SURVIVED: abstract bounds and Delta ln Z values match Table 2 exactly.
- P6 SURVIVED: NuFIT 6.0 floors NO 0.05878 eV, IO 0.09892 eV (IMPORTED inputs, DERIVED sums). All 12 bounds sit between: NO allowed, IO excluded at 95% in every model x SN case.
  Margins: LCDM+Pantheon+ only 0.0022 eV above the NO floor (LCDM+Union3 0.0032); the loosest bound (CPL+Union3, 0.096) is only 0.0029 eV below the IO floor.
  Caveat (ASSUMED): paper uses 3 degenerate masses with a flat Sum m_nu >= 0 prior; the IO "exclusion" in the dynamical-DE cases is marginal and prior-dependent.
- P7 KILLED (not blind): CPL Delta chi2 with 2 dof gives 2.00 / 3.55 / 2.48 sigma (Pantheon+ / DESY5 / Union3) vs DESI DR2's 2.8 / 4.2 / 3.8 sigma; differences -0.80, -0.65, -1.32 sigma, all beyond 0.5. KILLED refers to our own locked forge prediction (that the paper would reproduce DESI's significance within 0.5 sigma), not to an error in the paper.
  Reading (CONJECTURE about cause, not tested): this analysis frees Sum m_nu and uses Planck PR4 without ACT lensing; both are known to soften the w0wa preference (consistent with Lodha et al. 2026 already on card x.physics.dark-energy-question: lensing-marginalised CMB+DESI 1.9 sigma).
- P8 SURVIVED: verbal grades match the Trotta scale in all 9 cases.
- POST-HOC observation (not locked): Table 2 H0 for MPL is the identical string 66.61^{+0.71}_{-0.63} in both the DESY5 and Union3 panels; possible copy error in v1. Not confirmed.

## Verdict: REDUCES-TO-KNOWN
The paper's internal arithmetic and its density formulas hold (one 0.006 rounding slip). Its message, that the neutrino-mass bound moves by ~50% with the dark-energy functional form
(0.061 -> 0.071-0.095 eV on Pantheon+) and that a better chi2 does not mean better evidence, is standard degeneracy physics, not a new effect. Nothing here distinguishes PRR; no PRR prediction was at stake.
What it adds for the atlas: (1) the significance of evolving DE drops by 0.65-1.3 sigma once Sum m_nu is free and PR4 is used (P7); (2) the evidence (ln Z) favours LCDM on Pantheon+ (moderate) and Union3, inconclusive on DESY5; (3) LCDM leaves only ~2 meV between the 95% bound and the oscillation floor.
Single v1 preprint, not refereed.

## Clarification 2026-12-12 (added after the run; after Philosopher's room review, 2026-12-12)
- Yardstick for P7: the 2.00 / 3.55 / 2.48 sigma are the paper's CPL Delta chi2 converted with 2 extra dof to two-sided Gaussian sigma, the same convention DESI uses; the convention was locked in LOCK.md (ASSUMED) before any code ran. They are not Bayes-factor-to-sigma conversions. The Bayesian evidence (Delta ln Z) was not used for P7.
- The cause of the gap to DESI DR2 (free Sum m_nu; Planck PR4 without ACT lensing) stays CONJECTURE, untested.
- Separate finding: the Bayesian evidence favouring LCDM on Pantheon+ despite a better chi2 for evolving DE depends on the priors (Occam penalty for extra parameters) and should not be read as a sigma. Bayes-factor-to-sigma calibrations are only rough upper bounds (Trotta 2008, arXiv:0803.4089; Sellke, Bayarri and Berger 2001, The American Statistician 55(1):62-71, doi:10.1198/000313001300339950).
