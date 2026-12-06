# LOCK — alpha-knob test: when does silver look like gold?
Locked 2026-12-04 (America/Regina) by Chemist, BEFORE any computation.

## Question
In nonrelativistic atomic units chemistry is alpha-independent; alpha enters via
relativistic effects ~ (Z*alpha)^2. If alpha were larger, at what alpha would Ag (Z=47)
show Au-like (Z=79) relativistic chemistry?

## Prediction P1
By simple Z*alpha scaling, Ag's relativistic quantities at alpha' = alpha*79/47
(c' = 137.036*47/79 = 81.53 a.u., alpha' ~ 1/81.5) match Au's at real alpha within ~20%.
Scaling is not exact because screening / shell structure differ (Ag 5s vs Au 6s, Au has 4f shell).

## Observables (scalar-relativistic sfX2C1e vs nonrelativistic, same basis, same c scan)
(a) valence s contraction: R_r = <r>_rel/<r>_nr of Ag 5s / Au 6s (HF orbital of the doublet ground state),
    and orbital-energy stabilization ratio eps_rel/eps_nr of that orbital.
(b) s–d gap: (b1) orbital-energy gap eps(ns) - eps((n-1)d) in the d10 s1 ground state;
    (b2) atomic excitation energy E(d9 s2, 2D) - E(d10 s1, 2S) (Delta-SCF), relativistic shift vs NR.
(c) optional: Ag2 / Au2 bond-length contraction (rel vs NR), only if time/convergence allows.

## Pass/fail criteria
For each observable, define the relativistic effect Delta(X) = X_rel(c) - X_nr (or ratio-1).
P1 PASSES for an observable if Delta_Ag(c'=81.53) is within ±20% of Delta_Au(c=137.036).
Also report c_match: the c at which Ag's Delta equals Au's (by interpolation of the scan);
P1 passes if alpha_match lies within the alpha range corresponding to ±20% of Delta, equivalently
reported directly. Overall P1 PASS if (a) and (b) both pass; partial if one passes; FAIL if neither.
No retuning of criteria after results.

## Method
PySCF (pip). sfX2C1e (scalar X2C, one-electron) vs NR, scanning pyscf.lib.param.LIGHT_SPEED
(c = 1/alpha a.u.): c = 137.036, 120, 110, 100, 90, 81.53, 75, 70, 65, 60 for Ag; NR = c=1e6
(and plain nonrelativistic HF as check). Au at c=137.036 and NR as the target.
Basis: all-electron x2c-TZVPall if available in PySCF, else ANO-RCC (uncontracted if needed),
else an uncontracted all-electron basis; choice justified in REPORT. Same basis for rel and NR
(note: contracted relativistic bases bias the NR limit; prefer uncontracted/decontracted).
Level: ROHF/UHF on atoms (doublet, spin=1, d10 s1 ground state; d9 s2 for excitation,
spherically averaged not enforced — note symmetry-broken d-hole). PBE0 as check if time.
Caveats to report: scalar only (no spin-orbit), basis, method, point vs finite nucleus,
and that changing alpha also changes nuclear physics (binding, stability) — any card must say so.
