# RESULTS — two axes of the periodic table (v1)

Lock 6457768. Cell recorded in Claude Science. 3 of 4 KILLED.

| Prediction | Verdict | Numbers |
|---|---|---|
| K1 period-6 main group within 15% | KILLED | mean error 18.3% |
| K2 Au and Hg the largest misses | KILLED | largest: Tl +24.1%, Pb +23.6%, Rn +22.3%, Ba +21.5%, then Au +19.5% |
| K3 misses grow with Z (rho > 0.5) | SURVIVED | rho 0.60 |
| K4 E119: naive undershoots > 20%, (Z alpha)^2 correction within 10% | KILLED | naive 2.76 eV (-42%); corrected 6.13 eV (+28%); reference 4.7839 eV |

What failed, and what it teaches:
1. Every period-6 element holds its outer electron MORE tightly than "growth down the column"
   predicts (all errors positive). Going down a column, the energy cost does not keep falling: it
   flattens and then turns back up (Fr 4.07 eV > Cs 3.89 eV; Ra 5.28 eV ~ Ba 5.21 eV; E119 predicted
   4.78 eV > Fr). The linear growth model was wrong in shape, not just in detail.
2. The largest misses are just after the lanthanides (Tl, Pb, Bi, Po, At, Rn): the 14 added 4f electrons
   shield badly (lanthanide contraction), and relativity contracts the 6s shell (inert pair).
   Two hidden "inner lanes" (filling the 4f row, then relativity) bend the column's pattern.
3. A single (Z alpha)^2 correction overshoots E119 (6.13 vs 4.78 eV): reality sits between pure growth
   and the crude correction; a proper model needs the shell-filling and relativistic terms separately.
Where it must go (IMPORTED physics, no verdict): for a point nucleus the Dirac 1s level fails at Z = 137;
with a finite nucleus the 1s level dives into the negative-energy continuum near Z ~ 170-173, so the
table has an end, and on the way the column patterns bend ever more as relativity grows like (Z alpha)^2.
