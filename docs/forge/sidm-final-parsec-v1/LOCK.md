# LOCK — sidm-final-parsec (2026-12-30, overnight scan)

Paper: Jeong, Kim, Gong, Kim, Hwang, Lee & Park (2026), "Can Self-Interacting Dark Matter Spikes Solve the Final Parsec Problem?", arXiv:2612.45733v1 [astro-ph.CO], 29 Dec 2026. Single unrefereed preprint. Target: Alonso-Alvarez, Cline & Dewar (ACD), PRL 133, 021401 (2024).

Honesty note: this LOCK is written AFTER reading the main text (numbers quoted below), BEFORE writing any code. The checks are therefore re-derivations of quoted numbers, not blind predictions, except P6 which needs an ASSUMED core density the paper's main text does not state.

## Locked definitions
- IMPORTED: G = 4.3009e-3 pc (km/s)^2 / Msun; c = 299792.458 km/s; 1 pc = 3.0857e13 km; 1 Gyr = 3.15576e16 s.
- IMPORTED (paper): benchmark M_B = 6e9 Msun, q = 1 (mu = M_B/4), v0 = 388 km/s, xi = 0.5, K = 3, a0 = 10 pc, t_age = 0.1 Gyr, M_sp = 3.6e6 Msun = 6e-4 M_B, r_sp/r_c = 0.012, t_r(r_sp) ~= 0.15 t_age.
- DERIVED formulas used (from paper text): a_h = G mu/(4 v0^2); r_sp = G M_B / v0^2; H = 4 pi sqrt(2/pi) xi K; Eq.(1) d ln(1/a)/dt = 2 xi Mdot/M_B; Eq.(2) t_h >= J (M_B/M_sp) t_r; Eq.(3) M_sp/M_B >= J ln F /(1+T/t_r); Eq.(4) Mdot_core = pi (Ka)^2 rho0 <v> + 2 pi G M_B K a rho0 <v^-1>.
- IMPORTED: Peters (1964) circular inspiral time t = (5/256) c^5 a^4 /(G^3 m1 m2 M).
- ASSUMED (for P6 only): core radius r_c = r_sp/0.012 and King-radius definition r_c^2 = 9 v0^2/(4 pi G rho0) to infer rho0.

## Locked predictions (tolerances fixed now)
P1 a_h for benchmark = 11 pc (paper "~=11") within 10%.
P2 r_sp = 172 pc within 3%.
P3 H = 15 (paper) within 3%.
P4 Peters GW-only threshold separation (merge within 13.8 Gyr, circular, q=1): 0.05 pc at 1e8 Msun and 1 pc at 6e9 Msun, each within a factor 1.5.
P5 Eq.(2) benchmark, J=1: t_h >= 2.5e4 Myr within 15%; replenishments per e-fold J/(M_sp/M_B) in [5e2, 2e3] for J in [0.5,1] (paper "about 10^3"); Eq.(3) F=10, T=t_age: required M_sp/M_B in [0.15,0.30] for J in [0.5,1] within 10% at each end; r_sp/r_c needed = 0.012*sqrt(req/6e-4) vs paper 0.14-0.27 within 15% (requires C fixed by benchmark).
P6 (non-trivial) Integrating Eq.(1) with only Eq.(4) core supply plus Peters GW shrinkage from a0=10 pc, e=0, using ASSUMED rho0: a(3 Gyr) = 5.91 pc and a(14 Gyr) = 2.44 pc each within 25% (paper says its own core-only integration matches Table 1 within 4%). KILL condition for my reconstruction (not for the paper): either outside 25%.
P7 Headline: with these numbers the circular benchmark does NOT reach 1 pc in 14 Gyr (a14 > 1 pc).

Verdict scale: SURVIVED / KILLED / REDUCES-TO-KNOWN / NOT-TESTABLE-YET / UNSCORED.
Scope: Monte Carlo spike dynamics, shell-sum factors 17-56, eccentric mergers NOT re-derived.
