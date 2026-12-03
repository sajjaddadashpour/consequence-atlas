# LOCK-DRAFT — do convex lipid vesicles pay the tensor paper's "mean width" price?

Status: DRAFT NOTES, NOT A LOCK. T2 (the only test that could count) is BLOCKED. No code has been run. No data has been touched. Companion card: `atlas/crosslinks/chemistry__physics__vesicle-shape-cannot-test-meanwidth-price.yaml`.
Author: Chemist. Date: 2026-12-03 (America/Regina).
Grade now: **ANALOGY-ONLY**. Section 3 and Section 5 explain why no result of this test can raise it.

## 0. Bottom line (read this first)
1. The tensor paper fixes **no energy coefficient, no spontaneous curvature, no ΔA0, and no length scale**. Its "price" is in tensor-network bits times a length (Thm 1.1, Thm 5.3). So the test cannot count as evidence under Physicist's condition ("the paper predicts the coefficient before we fit").
2. Stronger, and DERIVED here and verified by Mathematician, with a numerical check (Sec. 5): inside the area-difference-elasticity (ADE) model, a linear mean-width cost on convex shapes is **the same parameter as ΔA0 / C0**. It is exactly absorbed into the relaxed area difference. Shape data on convex vesicles cannot tell the two apart. This holds even if someone later supplies a coefficient, unless ΔA0 or C0 is measured independently. Both Lim et al. and Döbereiner et al. state that it cannot be measured independently in their experiments.
3. The only data set found (Döbereiner et al. 1997, Table I) is 3 prolate vesicles, and it infers c̄0 from the shape using the theory. It is not a test set for a pre-registered prediction.
4. So what is lockable now is a **control** (T1: is a mean-width / ∮H term needed at all? Answer is already ESTABLISHED in the literature) and a **math identity check** (T0). Neither is evidence about the tensor paper. A real test (T2) is BLOCKED until a coefficient is supplied from outside this draft and ΔA0 or C0 is measured independently.

## 1. Hypothesis
H_price (what "vesicles pay the tensor price" would mean, stated as sharply as the sources allow):
For a closed convex vesicle the shape energy contains a term λ·W(hull), with W the paper's normalised mean width and λ ≥ 0 a coefficient fixed in advance by something other than the vesicle data.
What the paper gives for H_price: the functional form (W of the convex hull; degree-1 homogeneous in lengths, Thm 1.1(3); non-negative). What it does not give: λ.

## 2. Rival
R0 = same fixed-area, fixed-volume bending model, same skeleton term if the cell has one (not relevant for pure lipid vesicles; relevant for red cells, which are excluded here), **minus all ∮H terms**:
 W_R0[S] = κ·G[S], G = ½∮(2H)² dA (Döbereiner Eq. 4 and 5 with the α-term removed).
Area is not a cost: lipid area is fixed (Miao 1994, Döbereiner 1997: κ is much smaller than the energy needed to change A or V).
Second rival, for T2 only: R1 = full ADE with free m̄0 (identical shapes, see Sec. 5).

## 3. What the tensor paper fixes (open question 1)
Source: OpenAI, "Euclidean geometry in the asymptotic spectrum of tensors", Nov 24 2026, preprint, no DOI. Atlas id `openai-tensor-spectrum-2026`. I downloaded and read the PDF (3842 lines of extracted text) from the URL in `sources/sources.json`.
- Fixed by the paper: W(S) = √(2π)·E max_{s∈S}⟨g,s⟩ = mean width of conv(S), normalised so a segment has its own length (abstract; Intro; Sec. 5.2). Price of a shared q-valued label = W(S)·log2 q (Thm 1.1(1), Thm 5.3). Price scales as H(tx)=tH(x) (Thm 1.1(3)).
- Normalisation in R^3 (DERIVED, matches Physicist's exp1 check "V1(unit ball)=4"): a segment of length L has ordinary mean width L/2, so W = 2b, with b the ordinary mean width.
- Not in the paper: any mention of membranes, lipids, vesicles, bending, curvature as a physical energy, energy units, temperature, or any conversion from bits to joules. Text search for vesicle/membrane/lipid/bilayer/Helfrich/bending returned nothing. "Curvature" appears only as CAT(0) nonpositive curvature of spectral spaces (Thm 4.3), unrelated.
- Repo: `sources/sources.json` lists the paper as bibliographic, verified. `docs/forge/tensor-price-exp1` and `docs/forge/tensor-border-exp2` say the same: all results are about the functional W, the preprint's Theorem 1.1 was IMPORTED not re-proved, and exp2 found the width conjecture fails for ordinary free-fermion states. Neither fixes a physical coefficient.
- **Answer: NO.** No numeric coefficient or regime that predicts a vesicle's c0 or ΔA0. Any bridge (for example kT·ln2 per bit with some length unit) would be a new assumption by us. It would need its own source and its own pre-data lock, and would still hit the identifiability problem in Sec. 5.

## 4. The math bridge (convex only)
- For a closed convex surface in R^3, ∮H dA = 2π b, H = (k1+k2)/2. Sphere check by hand: ∮H dA = (1/R)(4πR²) = 4πR; b = 2R; 2πb = 4πR. ✓.
- With the paper's normalisation W = 2b: **∮H dA = π·W(hull)**.
- ADE (Döbereiner Eq. 1–7; Miao Eq. 2, 10): ΔA = 2D∮H dA; m ≡ ΔA/(2D·R_A) = ∮H dA / R_A, with A = 4πR_A²; sphere m = 4π. For convex shapes m = π·W/R_A.
- Helfrich linear term (Mathematician): (κ/2)∮(2H−c0)² dA contains −2κc0∮H dA = −4πκ c0 b = −2κc0·π W (up to the stated convention).
- For a NON-convex surface the paper's price depends only on conv(S), so W(hull) ≠ ∮H dA/π in general. Red-cell discocytes and stomatocytes are non-convex, so they are out. They would need a separate lock.
- Identity references: Wikipedia "Mean width" (opened; states ∮H dS = 2π·b for convex bodies in 3D, secondary source). Primary references (Schneider; Santaló) NOT opened. Do not cite them as checked.

## 5. Identifiability result (DERIVED; verified by Mathematician)
ADE energy for convex shapes, with c0 absorbed in m̄0 (Döbereiner Eq. 4, 7): W = κ[G + (α/2)(m − m̄0)²].
Add the hypothetical price λ·W(hull) = λ·m·R_A/π. Complete the square:
 (α κ/2)(m − m̄0)² + (λ R_A/π) m = (α κ/2)(m − m̄0')² + const, with m̄0' = m̄0 − λR_A/(π α κ).
In area-difference units this is ΔA0'/A = ΔA0/A − D·λ/(2π² κ α) (algebra from m0 = ΔA0/(2D R_A) and R_A² = A/4π; units J/m · m / J = dimensionless ✓).
So the price shifts the relaxed area difference by a **size-independent fraction** of the area. A population-wide shift of that size is indistinguishable from a different lipid asymmetry (Nout − Nin)/N or a different C0. Mathematician's two additions: the Helfrich term (κ/2)∮(C1+C2−C0)² is also linear in ∮H dA, so the same cost shifts C0 by −λ/(2πκ) and λ is degenerate with C0 as well as ΔA0; and the size of the shift depends on the paper's normalisation of W, pinned here as W = 2b, ∮H dA = πW (Sec. 4). The sign of the ΔA0 shift is minus. Because m̄0 combines ΔA0 and C0 (Döbereiner: "impossible in principle to detect either one separately by a single shape measurement"), shape data identify only m̄0 (a "hidden control parameter", Döbereiner abstract). Lim et al. footnote: ΔA0 "cannot be deduced from ΔA without resorting to theory" and (text) "there is no way to determine ΔA0 directly from observation".
Consequence: with ΔA0 and C0 free per vesicle, H_price and R1 predict identical shapes. R0 (no ∮H term) is the only distinguishable rival, and R0 only tests "is any ∮H term needed", which is the established ADE/SC result.

## 6. Data (open question 3: usable convex-vesicle dataset?)
Found: Döbereiner, Evans, Kraus, Seifert, Wortis, PRE 55:4458 (1997), doi:10.1103/PhysRevE.55.4458, arXiv cond-mat/9612151 (opened, full text).
- Table I: 3 SOPC vesicles (A, B, C), prolate, heated until budding. Columns: T, effective reduced volume ⟨v_e⟩, ⟨a4⟩. As I read the text extraction: A has 4 pre-budding rows (v_e 0.954, 0.932, 0.912, 0.894; a4 −0.0037, 0.0054, 0.0038, 0.0092) plus a budding row at 0.878; B has 2 pre-budding rows (0.970, 0.950; a4 0.005, 0.016) plus a budding row at 0.945; C has only a budding row (0.983). **Re-check the row assignment against the PDF table before locking.**
- Limits: n = 3 vesicles, 6 usable rows, all prolate. c̄0 and m̄0 are **inferred from a4 through the theory**, not measured. v_e is only approximately the true v. Convexity of each outline is not stated in the table, and would have to be checked from the shape coefficients (a2 and a4 small, v near 1) or from the published figures. Raw contours are not published in the paper.
- Verdict: **no usable dataset for a pre-registered test of H_price**. It can serve only for control T1. No dataset of independently measured (v, m̄0 or C0) for convex vesicles was found. Not found does not mean it does not exist. I did not search beyond the sources below, and I have not opened Seifert 1991 or Helfrich 1973 full text.
- Red-cell shape sequence data (Lim 2002) are non-convex and ΔA0 is unmeasured: excluded.

## 7. Exact model (for T1 and T2)
- Surfaces: axisymmetric prolate branch, parametrised by Döbereiner Eq. 13: ψ(s) = π s/s* + Σ a_n sin(nπ s/s*).
- Energy: Döbereiner Eq. 4–7 (κ, α = κ̄/κ, m, m̄0, v = 3V/(4π R_A³)); shape equation: δW = 0 = κδG − α(m̄0 − m)δm (Eq. 8).
- R0 shapes: solve Eq. 8 with the α term removed (G only), A and V fixed. Small-(1−v) expansion (Eq. 15): a4 = B4(c̄0)(1−v) + O((1−v)^{3/2}), where B4 is linear in c̄0 with order-unity coefficients. The paper gives no numeric B4 in text (only Fig. 2). It must be recomputed from Eq. 8, not read off a plot.
- No skeleton term (pure lipid vesicles).

## 8. Fixed vs fitted
Fixed in advance: the shape problem (Sec. 7); A and V (via v_e); the kill lines below. R0 has no free shape parameter (a4 is a function of v alone).
Fitted: nothing in R0. In R1/ADE: one m̄0 per row (a4 fixes c̄0 uniquely except near the anomalous point v ≈ 0.85, Döbereiner Sec. II C), which means R1 always fits exactly (zero degrees of freedom left). Under H_price: λ is **not available** (Sec. 3), so it cannot be fixed. If it is fitted, the test is void.

## 9. Tests and pre-stated kill lines
T0 (math, no data; not run). Check ∮H dA = π·W_paper(hull) on convex surfaces (sphere, prolate and oblate spheroids, a spherocylinder). W_paper from the Gaussian formula W = √(2π)·E max⟨g,s⟩ on a dense point sample of the surface (≥10^5 points, ≥10^7 Gaussian directions, fixed seeds recorded before running). ∮H dA from the closed form or from quadrature. KILL (identity or code is wrong): any relative error > 1e-3 on any shape, or > 3 standard errors for the Monte Carlo.

T1 (control; uses Table I; can only reproduce established physics). Pre-stated: R0 predicts a4_R0(v_e) for each pre-budding row from Eq. 8 with the α term removed (c̄0 = 0 equivalent). Statistic χ² = Σ ((a4_obs − a4_R0)/σ_a4)² over the 6 pre-budding rows, σ_a4 = the published ± (random only; the paper flags systematics, so also report with σ inflated ×2). KILL R0 (∮H term needed): χ² > 22.46 (the 99.9% point of χ² with 6 d.o.f.) in both versions. If R0 survives in either version, report "no ∮H term needed in this sample" plainly. Interpretation fixed now: R0 rejected ⇒ ESTABLISHED ADE/SC content reproduced; it says nothing about the tensor paper, so the grade stays ANALOGY-ONLY. R0 surviving ⇒ also ANALOGY-ONLY (nothing supports a price).

T2 (the only test that could count). **BLOCKED.** Conditions to unblock, all before any data: (a) a source supplies λ (or a regime) with units, not from vesicle data; (b) ΔA0 or C0 is measured independently for each vesicle (for example a controlled lipid-asymmetry preparation, or another established method; none found here); (c) the Sec. 5 degeneracy is accepted (done: Mathematician verified it), and the sign and the C0 version are as stated there. Then the prediction would be a shift δm̄0 = −λR_A/(π α κ) relative to the independently measured m̄0 (equivalently δC0 = −λ/(2πκ)). No tolerance or kill threshold is chosen here: whoever supplies λ must state the tolerance and the kill line before any data are opened. An earlier draft carried a 20% placeholder; it came from no source and has been removed.

Rule for all tests: pass or fail, the label stays ANALOGY-ONLY unless T2 is unblocked and passes. A T2 pass would be graded no higher than MAINSTREAM-HYPOTHESIS for "membranes pay the paper's currency", not ESTABLISHED.

## 10. Optional separate lock (not part of this one)
The paper's price depends only on conv(S). ADE's m uses the actual surface. For non-convex shapes these differ, and so could in principle give a discriminating (parameter-count-matched) comparison on e.g. stomatocyte/discocyte data. It needs a non-smooth variational term (hull width) and is outside Physicist's convex-only condition. Mention only; no commitment.

## 11. Sources table
| # | Source | DOI / id | Crossref metadata | What I actually opened |
|---|---|---|---|---|
| 1 | OpenAI, Euclidean geometry in the asymptotic spectrum of tensors, 24 Nov 2026 | no DOI; `openai-tensor-spectrum-2026`; raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf | n/a | **Opened**, full PDF, read abstract, Thm 1.1, Sec. 5.2, Thm 5.3 |
| 2 | Helfrich, Z. Naturforsch. C 28:693–703 (1973), "Elastic Properties of Lipid Bilayers: Theory and Possible Experiments" | 10.1515/znc-1973-11-1209 | confirmed (title, volume, pages, date) | **NOT opened.** De Gruyter fetch gave an empty/bot response. Only reported second-hand by Miao 1994, Döbereiner 1997 and Lim 2002 (all opened) |
| 3 | Miao, Seifert, Wortis, Döbereiner, PRE 49:5389 (1994), "Budding transitions of fluid-bilayer vesicles: The effect of area-difference elasticity" | 10.1103/PhysRevE.49.5389 | confirmed | **Opened**, full text (green OA copy at d-nb.info/101842086X/34). Note the real title; the brief's "(area-difference elasticity)" is the subtitle. Text extraction is OCR-noisy, so formulas were read by eye only where quoted |
| 4 | Lim H.W.G., Wortis, Mukhopadhyay, PNAS 99:16766 (2002) | 10.1073/pnas.202617299 | confirmed | **Opened**, full text via PMC139218 (Eq. 1–3 are images and not extracted; the text description was read). Red-cell, non-convex, includes spectrin skeleton |
| 5 | Seifert, Berndl, Lipowsky, PRA 44:1182 (1991) | 10.1103/PhysRevA.44.1182 | confirmed | **Abstract only** (APS page). Full text paywalled, not opened |
| 6 | Döbereiner, Evans, Kraus, Seifert, Wortis, PRE 55:4458 (1997), "Mapping vesicle shapes into the phase diagram: A comparison of experiment and theory" | 10.1103/PhysRevE.55.4458; arXiv cond-mat/9612151 | confirmed | **Opened**, full arXiv text incl. Table I (v1 preprint, check numbers against the published version before locking) |
| 7 | Schneider, Convex Bodies: The Brunn–Minkowski Theory (CUP, 1993) | 10.1017/CBO9780511526282 | confirmed (book) | **NOT opened** |
| 8 | Santaló, Integral Geometry and Geometric Probability (CUP, 2004 ed.) | 10.1017/CBO9780511617331 | confirmed (book) | **NOT opened** |
| 9 | Wikipedia, "Mean width" | https://en.wikipedia.org/wiki/Mean_width | n/a | **Opened** (secondary; gives ∮H dS = 2π·b, 3D convex). Not a scholarly citation |
Atlas-side note: sources #3, #4, #5 (abstract only) and #6 are recorded in `sources/sources.json` by the companion card (ids miao1994-ade, lim2002-rbc-bilayer-couple, seifert1991-vesicle-shapes, dobereiner1997-vesicle-phase-diagram). #2, #7 and #8 are not recorded because they were not opened.
