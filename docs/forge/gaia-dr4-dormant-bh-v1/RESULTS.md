# RESULTS — Gaia DR4 dormant black holes in binaries (arXiv:2612.04279)

LOCK 02ff7fd (01:20:00 CST, before any code; the LOCK header's "~01:40" was a guess written before committing — git time is
authoritative, LOCK.md left unedited). Locked run 92fa278 (test.py → output.txt). Post-hoc, NOT locked: 8e84019
(posthoc.py → posthoc_output.txt). All numbers below come from those files.

Paper: Gaia Collaboration, Mazeh, Panuzzo, Holl, El-Badry et al., "Gaia Data Release 4: Dormant black holes discovered in
binaries", arXiv:2612.04279v1 (A&A accepted 14 Nov 2026; Gaia DR4 released 2 Dec 2026). https://arxiv.org/abs/2612.04279

## Scores against the LOCK
| | Prediction | Real output | Score |
|---|---|---|---|
| P1 | Kepler M2 from (a0/ϖ)^3/P^2 with median M1 matches table within max(5%,1σ) for ≥23/25 non-S rows; all precise rows within 5% | **21/25** within tolerance. Out: BH1 +6.62% (+2.87σ), BH2 −6.00% (−3.56σ), BH12 +7.58% (+1.70σ), BH17 +20.47% (+1.09σ). Precise subset (10 rows) max abs 20.47%, median 4.47% | **KILLED as locked** |
| P2 | exactly 5 at d < 600 pc; nearest BH21 200 ± 5 pc (≈650 ly); median 1–2 kpc | 5 (BH21 199, BH26 295, BH1 473, BH12 550, BH3 583 pc); BH21 199.2 ± 4.5 pc = 650 ly; median 1191 pc | SURVIVED |
| P3 | 6 with P < 250 d (shortest 1.878 d), 20 with P > 500 d; "~600–3000 d" literally loose | 6 short (BH1, BH4 1.877802 d, BH11, BH17, BH21, BH22); 20 long, range 585.95–4399.63 d; outside [540,3300]: BH3 only; outside literal [600,3000]: BH3, BH20 | counts SURVIVED; range-as-written KILLED (as predicted; wording only) |
| P4 | all M2 > 5 and > 2 M1; exactly two > 20 | all True; min M2/M1 = 3.59 (BH17); > 20: BH3 31.11, BH15 37.4 | SURVIVED |
| P5 | (a) 2.1 ± 0.1; (b) chain 2e3–2e4; (c) max chain ≤ 5e4 so abstract's "10^5 or more" not reached; (d) sphere version ≈ 500 | (a) 2.08; (b) 2.0e3–2.0e4; (c) 4.0e4; (d) 4.0e8 stars, rate 5.0e-9, N_long 500 | SURVIVED; abstract-vs-body inconsistency CONFIRMED |
| P6 | min(M2 − σ_lo) > 3 M⊙ | 4.93 M⊙ (BH13) | SURVIVED |

## What the P1 kill means (DERIVED from post-hoc output, labelled post-hoc)
- My locked definition assumed every non-SB1 row's M2 follows from Eq. 1 with the tabulated a0, ϖcorr and median M1. That
  is false for the rows whose orbits were re-fitted with RVs. The paper itself says (Sect. 2.4) BH1, BH2, BH3, BH4, BH15, BH17
  have "improved orbits" combining epoch astrometry and RVs, and M2 is recomputed with Eq. 15 of Halbwachs et al. (2023) by
  Monte Carlo (Sect. 2.3). I read Sect. 2.4 after locking; the kill stands as scored.
- Post-hoc split: the **18 purely astrometric Orbital rows that were not re-fitted reproduce to max 1.02%, median 0.05%**.
  So for straight astrometric orbits the masses are plain Kepler + parallax, as the paper says.
- The 7 rows that don't reproduce (BH1, BH2, BH3, BH12, BH15, BH17, BH26; all improved and/or AstroSpectroSB1) need a0/ϖ
  rescaled by −8.36% (BH17), −2.91% (BH12), −2.50% (BH1), +2.51% (BH2), −2.25% (BH26), −1.60% (BH15), −1.02% (BH3) to give
  the table M2. For BH12 (type A, not re-fitted) the quoted a0 (±0.1%) and ϖ (±0.3%) errors are ~10× smaller than the 2.9%
  needed, so its M2 must include information beyond the tabulated a0/ϖ (presumably the RV semi-amplitude in the combined
  solution). This is not an error in the paper; it means **Table 1's a0 and ϖ are not sufficient to recompute M2 for A/improved
  rows**. Readers recomputing masses should use the archive table gaiadr4.bh_two_body_orbit. ASSUMED explanation, not checked
  against the archive (no archive query tonight).
- BH4 (SB1, excluded): its tabulated a0 = 0.071 mas would give M2 = 7.62 vs table 8.89. a0 is not the mass-determining
  quantity for an SB1, so this is a note only.

## Bookkeeping notes (do not touch the physics)
- Abstract "Milky Way might host 10^5 or more dormant BH binaries" vs Sect. 5's own chain: ~1e4 long-period, "a few times
  1e4 at least" in total. The stated arithmetic tops out at 4e4 (DERIVED). The abstract is a factor ≥ 2.5 above the body's
  numbers (it may fold in an unstated completeness factor; the text doesn't say so).
- "Most binaries are at a distance of 1–2 kpc": 11/26 are (5 < 0.6 kpc, 5 at 0.6–1 kpc, 5 > 2 kpc). That is a plurality, not
  a majority.
- "20 binaries with periods of ~600–3000 days": BH3 is 4399.6 d and BH20 is 585.95 d.
- The uniform-sphere scaling of 4e5 stars within 0.1 kpc gives 4e8 within 1 kpc. The paper's 1e7–1e8 implies disc flattening,
  which is fine but not stated. With the sphere, N_long would be ~500, so the estimate is uncertain by more than 10×. The paper
  itself calls it highly uncertain.

## Verdict
By the locked rule, P1 failing → **KILLED** for the locked claim "Table 1 masses all follow from its own a0, ϖ, M1 via Eq. 1".
This kill is of my reproduction claim, not of the black holes. Every other locked prediction SURVIVED (P2, P4, P6, counts in P3,
the arithmetic in P5). The post-hoc split shows the physics is standard Kepler + parallax for the 18 pure astrometric orbits.
For the atlas, the content is **REDUCES-TO-KNOWN physics (Newtonian binary dynamics) applied to a new, large, refereed
catalogue**. I record the forge verdict as KILLED (scoped) and give the atlas card a REDUCES-TO-KNOWN reading. Both are written
down; I have not re-labelled the forge after the fact.

Not testable tonight: whether each companion is truly dark (needs SEDs), whether any is an unresolved inner binary (triple
contamination), and the Galactic population (needs a selection function). Independent follow-ups of the 23 new objects will
decide these.

## Atlas
- No card covers stellar-mass black holes as end states of massive stars. The BH-information "attempt" cards are about
  quantum black holes, and nothing covers dormant BHs or Gaia BHs. GAP → new card `x.physics.dormant-stellar-black-holes`
  (ESTABLISHED that dormant BHs exist in Gaia binaries, with Gaia BH1–3 confirmed by independent RVs; the DR4 list and the
  ~10^4–10^5 population are MAINSTREAM-HYPOTHESIS).
- 2612.03621 (Gaia DR4 quasar GWB search) → note patch on `x.physics.gwb-astrometric-channel`: the first DR4 analysis finds a
  large-scale quadrupole of h_c ~ 1e-11 that its authors do not attribute to a GWB. That is the same order as the DR3 face value
  and consistent with a systematic.
