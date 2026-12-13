# LOCK — Do pattern-growing systems have horizons and lanes? (claude-pattern-horizons-v1)

Locked 2026-12-11 ~22:40 CST before any fit. Follows claude-periodic-two-axes-v1 (the table bends and
has an end). Sajjad: "let's test that pattern-growing systems [have horizons]".

## Systems and data (IMPORTED)
S1 Discovery of the elements: discovery_year from the Python package mendeleev; elements with no year
   (known since antiquity) counted at 1650; cumulative count N(t), yearly, 1650-2016.
S2 Vocabulary growth (Heaps): distinct lower-case words N(t) after t word tokens of the docstrings of the
   local Python standard library (the corpus of claude-awareness-systems-v3), in reading order.
S3 World population: sum of regions in OWID "Global Population by Region with projections - HYDE (2016)
   & UN (2017)" (owid/owid-datasets @6155d4c, sha256 prefix 09f7708ec4ad5288), historical column only, 10000 BCE-2015.

## Tests
Horizon H: a growth law fitted on the EARLY part over-predicts the LATE part.
 S1: exponential fit to N(t) on 1650-1850; prediction for 2016; horizon if actual < 0.7 x predicted.
 S2: Heaps power law N = K t^b fitted on the first 10% of tokens; horizon if final actual < 0.9 x predicted.
 S3: exponential fit on 1800-1960; horizon if 2015 actual < 0.9 x predicted.
Lanes L: growth comes in waves (a new method or regime opens a lane that fills, then another opens).
 S1: N(t) fitted by sums of 1-4 logistic waves (least squares, multiple random starts); best by BIC;
     lanes if >= 3 waves are preferred.
 S3: log10 N(t) fitted the same way; lanes if >= 2 waves are preferred.
 S2: local Heaps exponent b(t) (fit over successive tenths of the text) declines across tenths:
     Spearman(b, tenth) < -0.5.
Predictions: H holds for all three systems; L holds for S1 and S3; S2 exponent declines.
Caveat: horizons are partly expected from finite resources (logistic limits); the informative part is
whether growth comes in lanes rather than one smooth curve. Label: CONJECTURE / descriptive.
