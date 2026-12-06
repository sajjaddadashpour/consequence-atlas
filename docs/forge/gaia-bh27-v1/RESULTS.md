# RESULTS — Gaia BH27 (arXiv:2612.05617), forge 2026-12-06-0100-gaia-bh27

LOCK: 0ddd500 (committed before reading the paper body and before code). Test: test.py → output.txt (real run, python3).
Paper: Kareem El-Badry et al., "A magnetic white dwarf merger product orbiting the nearest known black hole", arXiv:2612.05617v1 (astro-ph.SR, 3 Dec 2026). (The LOCK's "El-Badry et al.?" guess is confirmed as first author from the HTML; co-authors not transcribed.)

## Paper numbers used (IMPORTED, quoted from Sect. 3 / Table 2)
P_orb = 5945 ± 28 d (16.3 yr); e = 0.130 ± 0.005; i = 52.6 ± 0.3°; photocentre a0 = 95.1 ± 0.6 mas; a1 = 12.30 ± 0.14 au; f_m = 7.03 ± 0.24 Msun;
M2 = 8.88 ± 0.26 Msun (M1 = 1.10 ± 0.05 Msun prior); parallax 7.73 ± 0.07 mas (joint, incl. +0.053 mas ZP); astrometric a1 sin i / c = 81.3 ± 1.0 min;
rotation timing a1 sin i / c = 76.5 ± 2.5 min (scale factor f = 0.94 ± 0.03; with a spin-period derivative f = 0.98 ± 0.02, but that Ṗ implies a 0.75 Myr age the authors doubt);
ground-based + timing parallax 7.91 ± 0.51 mas; spin P = 21.6929 min; next-nearest BH = Gaia BH21 (He-core WD, 0.35 ± 0.02 Msun).

## Scored predictions (outputs from output.txt)
- P1 (a_tot within 3%): **UNSCORED as written** — the paper does not report a total semi-major axis. Our Kepler value a_tot = 13.837 au (P = 5945 d, M = 10.0). Its WD share is scored in P2.
- P2 (a_WD within 3%; α within 5%): **SURVIVED.** Kepler a_WD = 12.315 au vs 12.30 ± 0.14 (+0.12%); α = a_WD/d = 95.46 mas vs 95.1 (+0.38%); with the paper parallax 95.19 mas (+0.10%).
  Caveat (DERIVED): M2 and M1 come from the same fit, so this is an internal-consistency check of the published elements, not an independent mass measurement.
- P3 (a_WD sin i / c within 5% of paper): **SURVIVED.** 81.265 min (paper a1) / 81.364 min (Kepler a1) vs 81.3 ± 1.0 (−0.04% / +0.08%).
  Post-hoc note: the INDEPENDENT timing value 76.5 ± 2.5 min is 6.2% below the astrometric one (1.78σ combined). The abstract's "agrees within a few percent" is 6 ± 3% (2% if Ṗ is fitted). Fair, but "few" here means ~6%.
- P4 (nearest known BH): **SURVIVED.** 129 pc (1000/7.73 = 129.4 pc) < BH21 199.2 ± 4.5 pc (our 2026-12-03 forge) < BH26 295 < Gaia BH1 473 pc.
- P5 (Gaia DR4 covers < 0.5 orbit): **SURVIVED.** 5.5 yr / 16.28 yr = 0.338.
- P6 (mass function → 8.9 ± 0.3): **SURVIVED.** f_m = a1³/P² = 7.024 Msun (paper 7.03); M2 = 8.874 Msun at M1 = 1.10 (8.800 / 8.946 at M1 = 1.05 / 1.15; a1 ±1σ gives 8.63–9.12).

## Post-hoc (not locked)
- Timing-only parallax a0 / (timing a1) = 8.21 mas vs paper's ground+timing 7.91 ± 0.51 and Gaia 7.73 ± 0.07 (0.9σ from Gaia using the paper's 0.51 error). Consistent.
- WD spin 21.69 min vs Kepler breakup ~5.3 s (Nauenberg radius 0.0067 Rsun, IMPORTED approx): spin is ~250× slower than breakup — "rapid" for a WD, physically unremarkable.
- "Two nearest BHs both have WD companions": BH27 (1.1 Msun C/O, merger product) and BH21 (0.35 Msun He-core, stripped). Two objects is not a population statistic; the paper's "WDs are most common luminous companions" is a CONJECTURE-level inference.

## Verdict
**REDUCES-TO-KNOWN.** 5/5 scorable locked predictions SURVIVED (P1 UNSCORED). The physics is Newtonian binary dynamics plus the Rømer delay; nothing PRR-specific is tested.
What is genuinely new and worth an atlas line: a 9 Msun dormant BH at 129 pc (~420 light-years) whose orbit size is measured TWICE by independent methods
(angles from astrometry; light-seconds from a spinning-WD clock), giving a distance independent of Gaia. That is a cleaner "dark companion" proof than astrometry alone.
Single preprint, not yet refereed: treat as strong candidate.
