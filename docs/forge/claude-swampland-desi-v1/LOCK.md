# LOCK — String theory meets DESI: can a swampland-style rolling field match the evolving dark energy?
# (claude-swampland-desi-v1)

Locked 2026-12-12 ~00:40 CST before any code. First data bridge for the string theory section (card
x.string.swampland-ds-vs-desi). Sajjad: "did we run anything against string theory and try to bridge?"

## Inputs (IMPORTED)
DESI DR2 Results II, arXiv:2503.14738, Table V, w0waCDM (as transcribed in claude-hubble-gap-de-v1):
 DESI+CMB+Pantheon+: w0 -0.838 +- 0.055, wa -0.62 (+0.22/-0.19), Omega_m 0.3114
 DESI+CMB+Union3:    w0 -0.667 +- 0.088, wa -1.09 (+0.31/-0.27), Omega_m 0.3275
 DESI+CMB+DESY5:     w0 -0.752 +- 0.057, wa -0.86 (+0.23/-0.20), Omega_m 0.3191
Swampland de Sitter conjecture (arXiv:1806.08362): |grad V| >= c V, c a positive constant (the abstract gives no
value; "order one" is the commonly discussed size, so the reference value c = 1 used below is MY choice).

## Model (DERIVED-UNDER-ASSUMPTION)
Flat universe, matter + exponential quintessence V = V0 exp(-lambda phi / M_Pl) (radiation neglected). Standard
autonomous equations in N = ln a: x' = -3x + sqrt(3/2) lambda y^2 + (3/2) x (1 + x^2 - y^2),
y' = -sqrt(3/2) lambda x y + (3/2) y (1 + x^2 - y^2); Omega_phi = x^2 + y^2, w = (x^2 - y^2)/(x^2 + y^2).
Start frozen (x = 0) at a = 1e-3; tune y so Omega_phi(a = 1) = 1 - Omega_m of the row. CPL fit: least squares of
w(a) = w0 + wa (1 - a) over a in [0.5, 1] (z < 1), 51 points. For each row, solve for the lambda whose fitted w0
equals the DESI w0.

## Predictions
S1 For all three rows the implied lambda lies in [0.5, 2] (an order-one slope).
S2 For all three rows, the quintessence wa at that lambda is above (less negative than) the DESI wa by more than
   the DESI lower error bar (a rolling field cannot follow DESI's phantom crossing: w0 + wa < -1 in every row).
S3 (KNOWN-ANSWER check of the code) For lambda in {0.5, 1, 2}, w(a) >= -1 everywhere (thawing quintessence never
   crosses into phantom).
Report: whether each implied lambda is >= 1 (my reference c).
Label: CONJECTURE; simplest potential only; no likelihood fit (matching central w0 only).
