# LOCK — Gaia DR4 dormant black holes in binaries (arXiv:2612.04279)

Locked 2026-12-03 ~01:40 CST, BEFORE any code. Paper: Gaia Collaboration, T. Mazeh, P. Panuzzo, B. Holl, K. El-Badry et al.,
"Gaia Data Release 4: Dormant black holes discovered in binaries", arXiv:2612.04279v1 (A&A accepted 14 Nov 2026).
https://arxiv.org/abs/2612.04279 — text in papers/p4279.txt, Table 1 transcribed from papers/table1_raw.txt.

## Paper's numbers being tested (IMPORTED, quoted)
- Table 1: 26 'solid' candidates, columns ϖcorr (mas), P (d), a0 (mas, photocentre semi-major axis), e, M1, M2 (M⊙),
  solution type O (Orbital), A (AstroSpectroSB1), S (SB1). E.g. BH3: ϖ 1.715, P 4399.63 d, a0 28.15 mas, M1 0.81, M2 31.11;
  BH15: ϖ 0.369, P 2620.7 d, a0 4.60, M1 0.80, M2 37.4; BH21 (WD): ϖ 5.019, P 172.78, a0 6.461, M1 0.37, M2 10.24.
- Eq. 1: astrometric mass function f_M,a = (a0/ϖcorr)^3 P^-2 (P in yr), and for a dark companion it equals M2^3/(M1+M2)^2.
- Abstract: 26 systems (23 new); 20 with P ~600–3000 d; 6 with P < ~200 d incl. 1.88 d; most M2 < 20 except ~31 (BH3) and
  ~37 M⊙; most at 1–2 kpc, five closer than 0.6 kpc, one at only 200 pc; "Milky Way might host 10^5 or more dormant BH binaries".
- Selection: M2,min > 5 M⊙, M2,min − 3σ > M1 + 3σ, M2,min > 2 M1.
- Sect. 5 rate chain: 13 binaries of P ~2000 d within 2.5 kpc → ~2 within 1 kpc (thin disc, N ∝ d^2); ~4e5 stars within
  0.1 kpc → ~1e7–1e8 within 1 kpc → ~1e-7 per star → ×1e11 stars → ~1e4 long-period; "a few times 1e4 at least" with short P.

## Locked definitions
- D1 (DERIVED, Kepler + barycentre): dark companion, photocentre = luminous-star orbit (ASSUMED flux ratio 0, as the paper).
  a1[AU] = a0/ϖ; f = a1^3/P_yr^2 [M⊙] = M2^3/(M1+M2)^2. Solve for M2 given the table's median M1 (point estimate, no MC).
- D2: distance d = 1000/ϖcorr pc (ASSUMED simple inversion; all ϖ/σ > 9 so bias small).
- D3: "long" = P > 500 d, "short" = P < 250 d.
- Systems with type 'S' only (BH4) are excluded from P1 (a0 not from a direct astrometric orbit). 'O,S' (BH2) included.

## Predictions (falsifiable, numeric)
P1 (DERIVED). For each of the 25 non-S systems, my point M2 from D1 agrees with the table's M2 median within
   max(5%, 1.0 × quoted σ on the relevant side). PASS if ≥ 23/25 satisfy it AND all systems with σϖ/ϖ < 3% and σa0/a0 < 3%
   are within 5%. Outliers listed; KILLED if fewer than 23/25.
P2 (DERIVED). Distances: exactly 5 systems have d < 600 pc, nearest = BH21 at 200 ± 5 pc (≈ 650 ± 20 light-years, the
   press figure); median distance of the 26 lies in 1.0–2.0 kpc.
P3 (DERIVED, counts). Exactly 6 have P < 250 d (shortest 1.878 d) and 20 have P > 500 d. Literal-range check: I predict the
   "~600–3000 d" range is loose — at least one long system (BH3, 4400 d) lies outside [540, 3300] d (10% slack); scored
   "range as written KILLED" if any lies outside, which I expect (bookkeeping, not physics).
P4 (DERIVED, selection consistency). All 26 table rows satisfy M2 > 5 M⊙ and M2 > 2 M1 (medians). Exactly two have M2 > 20
   (BH3 31.11, BH15 37.4); all others < 20.
P5 (DERIVED, arithmetic of Sect. 5). (a) 13 × (1/2.5)^2 = 2.1 ± 0.1. (b) 2/(1e7..1e8) × 1e11 gives 2e3–2e4 long-period
   systems, so "~1e4" is within that band. (c) I predict the body's own chain cannot reach the abstract's "10^5 or more":
   doubling for short periods gives ≤ 4e4 < 1e5. Scored "abstract-vs-body inconsistency CONFIRMED" if max chain ≤ 5e4.
   (d) Sphere check: 4e5 × (1/0.1)^3 = 4e8 stars within 1 kpc for uniform density, so the paper's 1e7–1e8 implicitly assumes
   disc flattening; predict the uniform-sphere version gives a rate ≥ 4× lower (5e-9) and N_long ≈ 500.
P6 (IMPORTED physics context). Every M2 lower bound (median − σ) exceeds 3 M⊙, above any proposed maximum neutron-star
   mass (~2.2–2.5 M⊙), so none of the 26 is a heavy neutron star within 1σ if the dark-companion assumption holds.

## Verdict rule
- SURVIVED / REDUCES-TO-KNOWN if P1, P2, P4, P6 pass (Kepler + parallax reproduce the catalogue; the physics is standard
  binary dynamics: REDUCES-TO-KNOWN is expected). P3/P5 bookkeeping outcomes are reported separately and do not kill the
  paper's physics. KILLED if P1 fails (catalogue masses not reproducible from its own orbits).
- Not testable tonight: whether the companions are truly dark (needs SEDs/epoch data), triple-system contamination, and
  the 10^5 population scaling (needs a selection-function model).
