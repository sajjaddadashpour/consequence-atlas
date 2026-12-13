# RESULTS — patternogenesis in the periodic table (v1)

Lock aa4d91c (+ part 2, 4320baa). Cell recorded in Claude Science. 5740 IMA minerals, none dropped.

| Prediction | Verdict | Numbers |
|---|---|---|
| P1 combinatorial growth (log-log slope > 1.5) | SURVIVED | slope 1.87 |
| P2 cosmic order opens possibilities early (> 95% of random) | SURVIVED | AUC 0.539 vs random mean 0.194; above all 20000 |
| P3 atomic-number order the same | SURVIVED | AUC 0.539 |
| P4 largest unlock at an E1 element, Z 11-26 | SURVIVED | Fe unlocks 605 minerals; then Ca 487, Pb 447, As 381, U 302 |
| P5 (report) minerals needing a Z >= 31 element | — | 53.2% |
| J1 productivity tracks crustal abundance (rho > 0.5) | SURVIVED | rho 0.63 (72 elements) |
| J2 beyond abundance, chemical versatility matters (rho > 0.3) | SURVIVED | rho 0.36 |
| J3 magnetism (unpaired electrons) does not (|rho| < 0.2) | SURVIVED | rho -0.09 |
| J4 nuclear structure (stable isotopes) does not | SURVIVED | rho -0.13 |
| J5 Oddo-Harkins pairing survives into crustal abundance (>= 70%) | KILLED | 22/37 = 59% |
| J6 (report) residual: group 1 vs group 17 | — | -0.11 vs -0.03 |

Mineral possibilities: 0 after the Big Bang elements, 2686 by Zn (end of E1), 5740 with the heavy elements.

IMPORTANT caveat found after running: my coarse epochs are contiguous ranges of Z with Z order
inside each, so the "cosmic" order IS the atomic-number order (identical AUC). P2 and P3 are one test,
not two, and it says only that lighter elements are the enabling ones. A real chronology needs
per-element timing (r- vs s-process, Type Ia iron delay, spallation): v2.

What the journey shows:
- Over-productive for their rarity: Te, Bi, As, Sb, Ag, and H (water and hydroxyl). Rare, chemically
  versatile elements (several oxidation states) create many patterns per atom.
- Least productive: the rare earths (Gd, Dy, Er, Sm one or two minerals each) and Hf, Rb. They are so
  alike that they substitute into each other's minerals instead of making new ones (hence names like
  "-(Ce)"): sameness collapses patterns, distinctiveness creates them.
- Magnetism and nuclear isotope count leave no trace in mineral diversity; the nuclear pairing pattern
  is visible in cosmic abundances but is largely washed out by Earth's chemical sorting (J5 killed).
Label: CONJECTURE / descriptive; one mineral list (2021); crustal abundance from mendeleev.
