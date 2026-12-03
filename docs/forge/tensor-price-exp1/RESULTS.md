# RESULTS — tensor-geometry exp1 (run 2026-12-02 evening, America/Regina)

LOCK.md sha256 = `7fb1f66b7e52d14efa4693474522621a331b439a5374797fb8d161dd2e4d2e04` (recorded in /workspace/physics/LOG.md before running; re-verified after the run: unchanged).
Code: `exp1.py` (locked tests), `posthoc_t3.py` (exploratory, NOT locked). Raw: `results.json`, `run.log`, `posthoc_t3.json`. Plots: `T1.png`, `T2.png`, `T3.png`.
Only code change after the first run: a reporting-index bug (the first run crashed in the T2 summary dict after printing all T1/T2 numbers; fixed two array indices in the output dict only; no definitions, seeds or criteria touched; the rerun reproduced identical T1 numbers).

Labels: IMPORTED = from the preprint (not re-proved here). All numbers below are real outputs.

## Bottom line (blunt)
Everything here is a consequence of known convex geometry (V1 = mean-width / Crofton-type functional, extreme-value statistics of Gaussians, random polytopes). Nothing is surprising, and nothing selects a dimension. That is a clean, honest, mostly-trivial outcome. The one non-trivial-looking item is a *small-k mirror-pair premium* found post-hoc, and it also has a plain convex-geometry explanation.

## Code validation (DERIVED checks)
- V1(unit cube)=3.000000 exact, V1(unit square): see NOTE below, 3-4-5 triangle = 6.0 (exact), regular tetrahedron unit edge = 1.8245203 (edge formula) = Hull-code = T2 quadrature value exactly; two points 5 apart = 5.
- NOTE on the lock's "V1(unit square)=2": the 2D code returns half the hull perimeter; for the unit square the perimeter is 4 so half = 2. The `V1_unit_square_exact`=1.0 in results.json is a sanity-check bug of mine: I fed `cube[:4,:2]`, which is the 4 rows (0,0),(0,0),(0,1),(0,1) i.e. a segment of length 1, not the square. The T1 d=2 data use true uniform points in the square and converge to 2 (see below), so the main results are unaffected.
- 3D exact polyhedral formula vs Gaussian Monte Carlo (2e6 directions): 6 hulls, |z| = 0.51, 0.95, 1.90, 1.43, 0.16, 0.24 (all < 2, 40-pt mirrored sphere set included). Exact 3D formula agrees with MC.
- T2: quadrature vs MC (4e6 Gaussian directions, explicit simplex coordinates in R^n) n=1..5: z = 0.76, -0.56, 1.47, 0.54, -0.29. Exact W_1 = 1.0000000000, W_2 = 1.5000000000. Hull code on n=2,3 simplices matches quadrature to machine precision. quad error estimate <= 2.1e-14, alternate-split quadrature differs by <= 1.3e-15 for all n. No numerical artifact.

## T1 — shared reading among many readers (20 seeds each; W exact, SE shown is over seeds)
| d | N | W mean ± SE | MST mean | W/MST | W/star |
|---|---|---|---|---|---|
| 2 | 10 | 1.344 ± 0.027 | 2.105 | 0.642 | 0.374 |
| 2 | 100 | 1.799 ± 0.009 | 6.842 | 0.263 | 0.046 |
| 2 | 1000 | 1.931 ± 0.004 | 20.83 | 0.0927 | 0.0050 |
| 2 | 10000 | 1.979 ± 0.001 | 65.14 | 0.0304 | 0.00052 |
| 3 | 10 | 1.795 ± 0.034 | 3.405 | 0.529 | 0.369 |
| 3 | 100 | 2.449 ± 0.011 | 14.88 | 0.165 | 0.050 |
| 3 | 1000 | 2.740 ± 0.006 | 66.85 | 0.0410 | 0.0057 |
| 3 | 10000 | 2.881 ± 0.002 | 304.8 | 0.00945 | 0.00060 |
(All N in results.json; N=3 and 30, 300, 3000 also run.)

- **P1a (W <= MST for every sample): PASSED**, 0 violations in 320 samples (max W/MST = 0.992 at N=3, d=2). KILL line NOT triggered; ASSUMED spanning-tree reading is consistent. Plain meaning: this is not just consistent, it's a theorem of convex geometry (DERIVED: for a connected set, E[range of <g,.>] <= E|<g,dx>| integrated along it = length*sqrt(2/pi), which gives V1(conv) <= length). So P1a could never have failed; it does not test the preprint.
- **P1b (mean within 2% of d at N=10000): d=2 PASSED** (1.9792, -1.04%); **d=3 FAILED** (2.8808, -3.97%). Reported as failed, not fixed. Meaning: random points in a cube never reach the cube's corners/edges; the hull deficit decays slowly (fitted deficit exponent d-W ~ N^-0.49 in 2D and N^-0.33 in 3D over N>=100), so 10^4 points is too few in 3D for 2%. This is random-polytope behaviour, nothing about the pricing.
- **P1c (slope of W/MST over N>=100): d=2 PASSED** (-0.470 ± 0.005 vs target -0.5, inside ±0.1); **d=3 PASSED** (-0.621 ± 0.005 vs target -0.667, inside ±0.1). Both are slightly shallow because MST ~ N^{0.490} (2D) and N^{0.655} (3D) at finite N and W is still creeping up. Meaning: the shared bit's price saturates at a constant while the cost of wiring everyone together grows like N^{(d-1)/d}, so the relative discount for shared reading grows without bound. (Plain: this is the known Beardwood–Halton–Hammersley MST scaling divided by a bounded quantity. TRIVIAL.)
- Star comparison: the centroid-star cost grows ~N, so W/star falls even faster (e.g. 6e-4 at N=10^4, d=3).

## T2 — is any dimension special? (regular simplex, unit edge, n+1 vertices in R^n, exact quadrature)
W_n = sqrt(pi) * E[max of n+1 iid N(0,1)] (DERIVED from the locked formula; clarification C5).
| n | W_n | R_star=R_mst = W/n | R_all | M(n)=W_n-W_{n-1} | D2W (centered n) |
|---|---|---|---|---|---|
| 1 | 1.00000 | 1.00000 | 1.00000 | 1.00000 | -0.50000 |
| 2 | 1.50000 | 0.75000 | 0.50000 | 0.50000 | -0.17548 |
| 3 | 1.82452 | 0.60817 | 0.30409 | 0.32452 | -0.08774 |
| 4 | 2.06130 | 0.51533 | 0.20613 | 0.23678 | -0.05202 |
| 5 | 2.24606 | 0.44921 | 0.14974 | 0.18476 | -0.03415 |
| 8 | 2.63212 | 0.32901 | 0.07311 | 0.10885 | -0.01360 |
| 15 | 3.13014 | 0.20868 | 0.02608 | 0.05331 | — |
(full table n=1..15 in results.json)
- All locked criteria (C5) satisfied: W_n strictly increasing; M(n) strictly decreasing; D2W < 0 for every n=1..14 (single sign); R_star and R_all strictly decreasing; their second differences are > 0 for every n=2..14 (single sign); D2 of M positive throughout. Nothing special at n=2,3,4 (D2 R_star at n=3 = 0.049, smooth between 0.108 at n=2 and 0.027 at n=4).
- **Verdict: LOCKED prediction holds. DEAD END for PRR: "no dimension selection from this pricing".** Meaning: this pricing treats every dimension alike; W_n just grows like the expected maximum of n+1 Gaussians (~ sqrt(2 ln n) scale), with marginal cost per extra reader shrinking smoothly, so a 3-dimensional world gets no preferential discount. (TRIVIAL: it is order statistics of Gaussians. If PRR wants to select 3, this pricing is not the place.) Caveat (DERIVED limit of the test): it only tests regular simplices, not other configurations, and 'n' there is the number of readers minus one, so it says nothing about the ambient dimension of physical space.

## T3 — mirror pairs in R^3 (20 seeds; SE = std/sqrt(20))
- V1(unit ball in R^3): analytic sqrt(2pi)*E|g| = 4 (E|g| = 2*sqrt(2/pi)); MC check 3.9993. Confirmed.
| k (pairs) | (a) mirrored W | (b) sum of wires 2k | (c) random 2k pts W | diff a-c | z |
|---|---|---|---|---|---|
| 1 | 2.0000 ± 0 | 2 | 1.232 ± 0.127 | 0.768 ± 0.127 | 6.05 |
| 2 | 2.660 ± 0.037 | 4 | 2.468 ± 0.077 | 0.192 ± 0.085 | 2.26 |
| 4 | 3.227 ± 0.027 | 8 | 3.102 ± 0.052 | 0.125 ± 0.059 | 2.12 |
| 8 | 3.565 ± 0.015 | 16 | 3.507 ± 0.020 | 0.058 ± 0.025 | 2.34 |
| 16 | 3.769 ± 0.009 | 32 | 3.763 ± 0.006 | 0.006 ± 0.011 | 0.51 |
| 64 | 3.937 ± 0.0013 | 128 | 3.936 ± 0.0007 | 0.0012 ± 0.0015 | 0.81 |
| 256 | 3.9842 ± 0.0002 | 512 | 3.9843 ± 0.0001 | -0.00007 ± 0.0002 | -0.34 |
- **Both (a) and (c) converge to 4 (PASSED per C6):** both within 3% of 4 at 2k=512 (0.4% low), both monotone increasing. Deficit 4-W scales as ~N^-0.96 (a) and ~N^-0.99 (c) over k>=8.
- **Mirrored never cheaper than random by >3 SE for k>=8: PASSED** (|z| <= 2.34 at k=8, <1 beyond). No "systematically cheaper or dearer by >3 SE" under the locked 20-seed test.
- Cost vs wiring (b): a_over_b falls from 1 (k=1, one pair = one wire) to 0.0078 at k=256; sharing one reading across all pairs is ~128x cheaper than wiring each pair separately. (DERIVED, trivial: wires add linearly, W saturates at 4.)
- **POST-HOC / EXPLORATORY (not locked; reported separately):** 2000 seeds at k=2,4,8: mirrored minus random = +0.259 ± 0.009 (z=30), +0.087 ± 0.005 (z=17), +0.028 ± 0.0025 (z=11). So the 20-seed result z~2.2 was a real but under-powered effect: mirrored sets are systematically *dearer* (larger W) at small k, vanishing with k (premium ~ 0.26, 0.087, 0.028 at k=2,4,8, i.e. falling roughly by 3x per doubling). Plain-language reason (CONJECTURE for the exact rate, DERIVED for the sign): a mirrored set always spans full diameters through the centre, so its hull can't be clustered on one side of the sphere, while 2k random points sometimes are; the premium is gone once k >= ~16 where it is within noise. It lies outside the locked k>=8 criterion and does not change any locked verdict, but if the premium is wanted for PRR ('+ and - born together costs more, not less') it needs its own lock.

## Plain-language meaning, per test
- T1: A single shared label among N scattered readers has a price that stops growing (it approaches the width of the region), while wiring everyone together keeps growing. The assumed spanning-tree reading of the contraction rule is consistent with every sample, but that consistency is guaranteed by plain geometry, so it is not evidence about the paper.
- T2: Under this price no dimension is special. The saving from one common reading changes smoothly with the number of readers. For PRR this is a dead end as a dimension-selecting mechanism, and it should be logged as such rather than hoped over.
- T3: Pairing every site with its mirror does not make the shared reading cheaper than the same number of random sites at large k; at small k it makes it slightly dearer. Both converge to the ball's value 4. No special role for '+/-' pairing appears.

## Which predictions
- P1a PASSED (trivially a theorem); KILL line not triggered.
- P1b: d=2 PASSED, d=3 FAILED (-3.97% vs 2% tolerance).
- P1c: d=2 PASSED, d=3 PASSED (both slopes shallower than target, inside the locked ±0.1).
- T2: locked prediction held -> DEAD END logged for 'pricing selects 3 dimensions'. Nothing SURPRISING at n=3; no artifact (quad err 2e-14; MC agreement).
- T3: both locked predictions PASSED. Post-hoc premium at small k noted as exploratory.

## Honest limits
- Theorem 1.1 formula is IMPORTED; I did not re-derive it or check the preprint's proof (mathematician's job). All results here are about the *functional* W = V1(conv), so they would hold for any 'mean width' function, whether or not the tensor pricing interpretation is right.
- Nothing here ties W to physical entanglement entropy or to PRR; no PRR prediction was tested beyond the 'dimension selection' hope in T2.

## Addendum: corrected sanity check
V1 of the true unit square [(0,0),(1,0),(0,1),(1,1)] by the same code = 2.000000000000 (expected 2). Run after the main run; code unchanged.
