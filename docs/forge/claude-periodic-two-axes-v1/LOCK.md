# LOCK — The two axes of the periodic table: what each direction spends and gains, and where it must go

Locked 2026-12-11 ~22:35 CST before any computation. Sajjad: "two directions: left to right, energy
spent through a cycle of electric/magnetic character; top to bottom, sheer growth keeping the
underlying pattern. What changes, what is gained, and can we predict where it can or must go?"

Property: first ionization energy IE1 (eV), from the Python package mendeleev (IMPORTED): the energy
the atom spends holding its outermost electron.
Columns used: groups 1, 2, 11, 12, 13-18. Row = period.
Top-to-bottom model (growth keeping the pattern): for each group, fit IE1 = a_g + c_g * period on the
TRAINING rows only (periods 2-5; groups 11/12: periods 4-5), then predict periods 6 and 7 (and 8 for
group 1). Left-to-right is carried by the a_g, c_g of each column.
Error = (actual - predicted) / actual.

K1 Period-6 main-group elements (groups 1, 2, 13-18) are predicted within mean |error| < 15%.
K2 The two largest positive errors (actual above predicted) among period-6 elements are Au and Hg
   (relativistic contraction of the 6s shell: the pattern breaks where electrons approach light speed).
K3 Across all predicted period-6 and period-7 elements of groups 1, 2, 11, 12, the signed error rises
   with Z: Spearman(error, Z) > 0.5.
K4 Where it must go: a growth-only prediction of element 119 (group 1, period 8) undershoots the
   relativistic coupled-cluster value IP = 4.7839 eV (Saetgaraev et al. 2025, arXiv:2509.05509) by
   more than 20%; a correction proportional to (Z alpha)^2, fitted ONLY on the period-6/7 residuals of
   groups 1, 2, 11, 12, brings the prediction within 10% of 4.7839 eV.
Report (no verdict): the hard limit of the table: 1s binding for a point nucleus fails at Z = 137
(Z alpha = 1); for a finite nucleus the 1s level dives into the negative-energy continuum near Z ~ 170-173.
Label: CONJECTURE / pedagogical; one property; simple linear column model.
