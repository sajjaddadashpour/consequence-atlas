# exp2 RESULTS — area vs mean width (V1) for shared-information cost
Run 2026-12-02 ~22:22 CST (America/Regina). LOCK.md sha256 c1acf850…3616 verified unchanged after run (`sha256sum -c lock.sha256` OK). No retuning. Nothing posted.

## Plain-language summary
For ordinary quantum matter (free fermions on a 3D lattice, both insulating and metallic), entanglement of a box-shaped region follows its surface AREA, not its mean width. The width-only model is worse by ~800–1200 BIC units in every case and its held-out error is 3–5x larger. At fixed V1, entropy still tracks area (within-group R² 0.87–0.92). The locked kill line fired: **the width CONJECTURE is DEAD for free fermions.** When a V1 term is added to the area term, its coefficient comes out NEGATIVE: that is the ordinary edge correction (cuboid edge length = 4·V1), not a width price. GHZ gives exactly 1 bit for every subset (constant: neither area nor width). Random states give the Page volume law. So none of the three standard families price by mean width.

## Setup
L=32 cubic lattice (32768 sites), antiperiodic BCs, t=1, half filling; 0 exact zero modes in the gapless case. 364 cuboids 1≤a≤b≤c≤12 at the origin (no wrapping, complement ≥20 thick). A = 2(ab+bc+ca) cut bonds; V1 = a+b+c. S from Peschel correlation matrix, in bits. Validation vs brute-force diagonalisation (L=8): max |ΔC| ≤ 1.1e-15, filling 0.5 exactly, all PASS.
corr(A, V1) over the set = 0.965 (high, which is unavoidable for cuboids), so the fixed-V1 test is the cleaner discriminator.

## Fit tables (all 364 regions; OLS with intercept; CV = 10-fold held-out RMSE, bits)
| case | model | coefs (α, β_A, γ_V1…) | RMSE | CV RMSE | AIC | BIC |
|---|---|---|---|---|---|---|
| gapped m=1 | M_A | −5.574, 0.2488 | 2.50 | 2.51 | 672.9 | 684.5 |
| | M_V | −65.97, 6.402 | 13.03 | 13.13 | 1875.0 | 1886.7 |
| | M_AV | 4.338, 0.2835, −0.969 | 1.89 | 1.91 | 471.3 | 486.9 |
| gapped m=0.3 | M_A | −13.07, 0.3784 | 5.85 | 5.89 | 1292.3 | 1304.0 |
| | M_V | −103.4, 9.658 | 21.79 | 21.95 | 2249.2 | 2260.9 |
| | M_AV | 13.53, 0.4715, −2.601 | 3.87 | 3.91 | 993.5 | 1009.1 |
| gapless | M_A | −21.40, 0.4676 | 9.67 | 9.74 | 1657.6 | 1669.3 |
| | M_V | −131.1, 11.83 | 29.40 | 29.63 | 2467.4 | 2479.1 |
| | M_AV | 26.34, 0.6347, −4.668 | 5.60 | 5.67 | 1262.4 | 1278.0 |
| | M_AlogL | −4.602, 0.1866 | 7.93 | 7.96 | 1513.4 | 1525.1 |
| | M_VlogL | −72.48, 4.264 | 24.36 | 24.56 | 2330.5 | 2342.2 |
| | M_A+AlogL | −3.698, −0.0245, 0.1963 | 7.93 | 7.96 | 1515.0 | 1530.6 |

Subset a≥2 (286 regions), same ranking everywhere: ΔBIC(M_V−M_A) = 1390.8 (m=1), 958.4 (m=0.3), 730.6 (gapless); M_AV best again with negative V1 coefficient.

Fixed-V1 test (28 groups, 356 regions): within-group slope of S on A / within R² = 0.327 / 0.916 (m=1), 0.559 / 0.887 (m=0.3), 0.733 / 0.870 (gapless).

## Predictions
| id | prediction | result | verdict |
|---|---|---|---|
| P5a-1 | gapped m=1: BIC(M_V)−BIC(M_A) > 10 | +1202.2 | PASSED |
| P5a-2 | gapless: same, and logL versions | +809.8; +817.1 | PASSED |
| P5a-3 | M_AV beats M_A by >10 (gapped, edge term) | ΔBIC 197.6, γ = −0.97 | PASSED |
| P5a-4 | m=1 fixed-V1 within R² ≥ 0.8, slope > 0 | 0.916, +0.327 | PASSED |
| P5a-5 | gapless: log-area model best single family | M_AlogL BIC 1525.1 < M_A 1669.3 | PASSED (with caveat below) |
| KILL | M_V loses by >10 in both gapped & gapless | yes, both | **KILL FIRED: width conjecture DEAD for free fermions** |
| T5b | GHZ S = 1 bit, max dev < 1e-10 | max dev 0.0 over 2,626 subsets (N=2..12) | PASSED |
| T5c-1 | Haar mean S within 0.05 bits of Page for k≤8 | max dev ≈ 4.7e-4 bits (k=8: 7.2791 vs 7.2787) | PASSED |
| T5c-2 | shape-independent at fixed size (std<0.05) | max std 0.0043 bits | PASSED |

## Labels
- DERIVED: A = cut bonds = surface area; cuboid edge length = 4·V1; GHZ S = 1 bit for any nonempty proper subset (Schmidt rank 2); H² = T²+m² for staggered mass.
- IMPORTED: area law / Widom log law for free fermions; Page formula; tensor paper's V1 pricing.
- ASSUMED: cuboid regions and OLS/BIC as the discriminator; L=32 is large enough for sides ≤12.
- CONJECTURE (now killed for free fermions): some state family prices shared information by V1. Untested: interacting, topological or long-range systems.

## Limits and caveats
- Only cuboids. Other shapes could separate area from V1 more strongly (corr 0.965 here). The fixed-V1 test partly covers this.
- Gapless: M_AV (area + linear V1, an edge correction) beats the A·log L model by BIC 247. So at sizes ≤12 the log enhancement is not cleanly separated from finite-size edge and corner terms. That does not affect the kill line, but P5a-5 passed only among single-family models.
- BIC on deterministic numerics measures relative misfit, not statistical noise. The gaps are so large (hundreds of units, 3–5x CV error) that this does not matter for the verdict.
- One free-fermion family, one lattice. Interacting/topological states not tested. GHZ is the canonical "shared label" state, and it is size-independent rather than width-priced. The tensor paper's V1 is a property of its algebraic cost, not of entanglement entropy. No result here bears on the paper's mathematics.

## Files
LOCK.md, lock.sha256, exp2.py, plots.py, results.json (all per-region S, fits, GHZ/Page tables), run.log, stdout.txt, T5a_scatter.png, T5a_residuals.png, T5bc.png.
