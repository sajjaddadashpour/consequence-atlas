# LOCK — Patternogenesis in the periodic table: does each new element open more possibilities?

Locked 2026-12-11 ~22:20 CST before any count. Sajjad: map the chronology of the elements and how
each changed the patterns around it and created new possibilities ("patternogenesis").

## Data (IMPORTED)
- Minerals: RRUFF database export of IMA-approved minerals, 10 Oct 2021, 5740 rows with IMA
  chemistry formulas (file RRUFF_Export_20211010_161828.csv, sha256 prefix a986242e7c7800a9; copy found in the
  public repo gordondowns/cs224w-project). A mineral's element set = valid element symbols in its
  formula (charges, vacancies, water and group names like REE ignored; minerals with only
  placeholder symbols dropped and counted).
- Cosmic chronology (my coarse assignment from standard nucleosynthesis; ASSUMED, stated so it can be argued):
  E0 Big Bang (~3 min): H, He, Li.
  E1 first massive stars and core-collapse supernovae (~0.1-0.3 Gyr): Be, B (spallation, placed here),
     C through Zn (Z 6-30).
  E2 neutron-capture era (r-process from mergers / rare supernovae, s-process in older stars;
     ~0.1-1 Gyr): Ga through U (Z 31-92). Z > 92 not considered.
  Order within an epoch: by atomic number (lighter first).

## Measures
N(k) = number of minerals whose whole element set is among the first k elements in an ordering.
dN(k) = minerals unlocked when element k arrives (it completes their set).
AUC = mean of N(k)/N_total over k = 1..92 (how early the possibilities open).
Null: 20000 uniformly random orderings of the same 92 elements.

## Predictions
P1 Combinatorial growth: under the cosmic order, the log-log slope of N(k) against k (over k with
   N(k) > 0) is > 1.5 (each new element opens more than the last).
P2 Enabling order: the cosmic order's AUC exceeds 95% of random orders.
P3 Atomic-number order's AUC also exceeds 95% of random orders.
P4 The single largest unlock dN in the cosmic order happens at an E1 element with Z in 11..26.
P5 (report only) share of minerals that could not exist before the E2 era (contain a Z >= 31 element).
Known confound: mineral chemistry reflects crustal abundance, which itself reflects nucleosynthesis
yields, so P2 cannot separate "the universe built enablers first" from "minerals are made of what is
common". Label: CONJECTURE; coarse chronology; one mineral list.
