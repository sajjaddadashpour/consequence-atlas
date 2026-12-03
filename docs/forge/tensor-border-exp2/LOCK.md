# exp2 LOCK — does any state family price shared information by mean width (V1) instead of area?
Locked 2026-12-02 (America/Regina) BEFORE any run. No retuning after results. Any later change goes in a dated ADDENDUM, never edits here.

## Context (IMPORTED)
- OpenAI preprint "Euclidean geometry in the asymptotic spectrum of tensors" (24 Nov 2026): price of one label shared over sites = first intrinsic volume V1 of their convex hull (interior free).
- Area law for entanglement (Eisert–Cramer–Plenio, Rev. Mod. Phys. 82, 277 (2010)); free-fermion log violation (Wolf PRL 96, 010404 (2006); Gioev–Klich PRL 96, 100503 (2006)); Peschel correlation-matrix method (J. Phys. A 36, L205 (2003)); Page (PRL 71, 1291 (1993)).
- In 2D, perimeter = pi * mean width for convex sets (Cauchy), so only d=3 discriminates.

## Normalization (ASSUMED/DERIVED)
- Region = cuboid of a x b x c lattice sites, 1<=a<=b<=c<=12, corner at origin. N_regions = 364 (all such triples).
- Area A = number of nearest-neighbour bonds cut = 2(ab+bc+ca) (DERIVED, equals continuum surface area of the a x b x c box).
- V1 = a+b+c (intrinsic volume V1 of a box; unit segment has V1=1). Mean width = V1/2 in this normalization (DERIVED: w = 2 V1 / (pi... ) not used; we only use V1).
- Entropy in BITS (log2) everywhere.
- Note (DERIVED, locked in advance): total edge length of a cuboid = 4*V1, so an ordinary area law WITH an edge correction already contains a V1 term. A nonzero V1 coefficient in an area+V1 fit is therefore NOT evidence for the conjecture; the conjecture requires V1 to be the LEADING scaling (V1-only beats area-only).

## Systems (T5a)
- 3D cubic lattice, L=32 (32768 sites), hopping t=1, spinless fermions, half filling, ANTIPERIODIC boundary conditions in all 3 directions (k = (2n+1)pi/L) to reduce Fermi-surface degeneracy. Regions (max side 12) never wrap; complement thickness >= 20.
- (i) GAPPED, primary: staggered mass m=1.0, H = -t sum_<ij> c_i^dag c_j + m sum_i (-1)^{x+y+z} n_i. Ground state = filled lower band. Correlation matrix from P = (1 - H f)/2, f = (T^2+m^2)^{-1/2} (DERIVED: T anticommutes with staggered sign on bipartite lattice, so H^2 = T^2 + m^2), f computed by FFT.
- (i') GAPPED, secondary robustness: m=0.3 (longer correlation length).
- (ii) GAPLESS: m=0, n(k)=1 if eps(k)<0, 0 if eps>0; exactly degenerate modes |eps|<1e-12 get n=1/2 (T->0 grand-canonical limit). Their count is reported. If count>0 this adds a small mixed-state contribution, reported as a limit.
- Validation before production (pass/fail reported): on L=8 compare correlation matrix to brute-force diagonalization of the full Hamiltonian, max abs diff < 1e-10; and trace(C)/N = 0.5 within 1e-10 (gapped and gapless).
- S = -sum [nu log2 nu + (1-nu) log2(1-nu)] over eigenvalues nu of C_A (eigenvalues clipped to [1e-15, 1-1e-15]).

## Fit procedure (locked)
OLS with intercept, unweighted, on all 364 regions. Models:
- M_A:  S = alpha + beta A
- M_V:  S = alpha + gamma V1
- M_AV: S = alpha + beta A + gamma V1
- gapless only also: M_AlogL: S = alpha + beta A ln(1+V1/3);  M_VlogL: S = alpha + gamma V1 ln(1+V1/3);  M_A+AlogL: S = alpha + beta A + beta' A ln(1+V1/3)
- k = number of fitted coefficients + 1 (noise variance). AIC = n ln(RSS/n) + 2k; BIC = n ln(RSS/n) + k ln n.
- Held-out: 10-fold CV, numpy default_rng(12345) permutation, report CV RMSE (bits).
- Report Pearson corr(A, V1) over the set.
- Secondary subset: regions with a>=2 (exclude 1-site-thick slabs), same fits.
- Fixed-V1 test: group regions by exact V1, keep groups with >=3 members and >=2 distinct A. Demean S and A within groups, pooled slope of S on A and within-group R^2. Area law predicts within-R^2 high; width-leading predicts within-R^2 near 0.

## Predictions (Physicist's locked expectation: the width CONJECTURE FAILS for ordinary states)
- P5a-1 (gapped m=1): BIC(M_V) - BIC(M_A) > 10 (area beats width).
- P5a-2 (gapless): BIC(M_V) - BIC(M_A) > 10, and BIC(M_VlogL) - BIC(M_AlogL) > 10.
- P5a-3: M_AV beats M_A by DeltaBIC > 10 in the gapped case (ordinary edge correction; expected, not support). Sign of gamma not predicted.
- P5a-4 (gapped m=1): fixed-V1 within-group R^2 >= 0.8 with positive slope.
- P5a-5 (gapless): M_AlogL or M_A+AlogL has lowest BIC among single-family models (log-enhanced area law). Weaker prediction; failure is reported, not fixed.
- KILL LINE for the width CONJECTURE (free fermions): if BIC(M_V)-BIC(M_A) > 10 in BOTH gapped(m=1) AND gapless, the conjecture is DEAD for free fermions. If BIC(M_A)-BIC(M_V) > 10 in either case, the conjecture SURVIVES for that case and is reported as such.

## T5b — GHZ (DERIVED expectation: S = 1 bit for every nonempty proper subset)
- |GHZ_N> = (|0..0>+|1..1>)/sqrt2, exact statevector, N = 2..12. All nonempty proper subsets for N<=10; 300 random subsets (rng 2026) for N=11,12. S via SVD of reshaped state, bits.
- PASS if max |S-1| < 1e-10 over all tested subsets. Also for N=12 on a 2x2x3 cluster, report A and V1 of each tested contiguous subcuboid next to S=1 (shows S is independent of both).

## T5c — Page random states (sanity, volume law)
- Haar-random 16-qubit state (complex Gaussian, normalized, rng 7) on a 2x2x4 cluster. Regions: all subcuboids and 200 random subsets (rng 8).
- Prediction: for |A|=k<=8, mean S within 0.05 bits of Page value S_Page(2^k, 2^(16-k)) = [sum_{j=n+1}^{mn} 1/j - (m-1)/(2n)]/ln2, m=2^k<=n.
- Prediction: at fixed |A|, std of S across different shapes < 0.05 bits (depends on size, not on area or width).

## Outputs
results.json, RESULTS.md, plots (S vs A, S vs V1, residuals), run.log. Nothing posted anywhere.
