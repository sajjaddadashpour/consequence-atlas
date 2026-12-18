# LOCK — NuFit 7.0 global analysis of three-flavor neutrino oscillations (arXiv:2612.27390v1)

- **Date / time locked:** 2026-12-18 ~01:15 CST (America/Regina)
- **Paper:** I. Esteban, M. C. Gonzalez-Garcia, M. Maltoni, I. Martinez-Soler, J. P. Pinheiro, T. Schwetz, *"NuFit 7.0: global analysis of three-flavor neutrino oscillations: robustness or fragility of the mass ordering determination"*, arXiv:2612.27390v1 [hep-ph, hep-ex], 16 Dec 2026 (unreferred preprint prepared for JHEP).
- **Blindness disclosure:** NOT blind. The abstract, Table 1, Table 2, Eqs. (2.3)–(2.6), Table 4, Eqs. (6.5)–(6.11), and Section 7 were read before locking. Two suspected paper typos (Eq. 6.9 NO $m_{\nu_e}$ lower bound and Table 4 IC23 PG IO $\#\sigma$) were noticed by eye while reading and are explicitly recorded below before any code is written or run.
- **Scope:** In-house numerical verification of NuFit 7.0's reported oscillation precisions, PMNS mixing-matrix first row, Jarlskog invariant $J_{\mathrm{CP}}^{\max}$, neutrino mass-scale observable floors ($\sum m_\nu, m_{\nu_e}, m_{ee}$), Table 4 $\Delta\chi^2$ and parameter-goodness-of-fit (PG) consistency statistics, and cross-check against the atlas's existing cosmological $\sum m_\nu$ floor. This is an algebraic/statistical verification of published tables, not a raw-data reanalysis of JUNO/IceCube/SK/ORCA.

## Locked Definitions
- **IMPORTED:** All best-fit values, $1\sigma$, and $3\sigma$ intervals from Table 2 (both `with ATM-IC23` and `with ATM-tables`, NO and IO), Table 4 ($\Delta\chi^2_{\mathrm{IO}-\mathrm{NO}}$ and PG columns), and Eqs. (2.3)–(2.6), (6.9)–(6.11) of arXiv:2612.27390v1.
- **DERIVED (standard 3$\nu$ formulas, Eq. 2.1, 2.5, 6.5–6.8):**
  - $3\sigma$ relative precision: $r_{3\sigma}(x) = 2(x_{\mathrm{up}} - x_{\mathrm{low}})/(x_{\mathrm{up}} + x_{\mathrm{low}})$.
  - PMNS first row: $|U_{e1}| = c_{12}c_{13}$, $|U_{e2}| = s_{12}c_{13}$, $|U_{e3}| = s_{13}$.
  - Maximum Jarlskog invariant: $J_{\mathrm{CP}}^{\max} = c_{12}s_{12}c_{23}s_{23}c_{13}^2 s_{13}$.
  - Mass-scale observables at $m_0 = 0$:
    - NO ($m_1=0, m_2=\sqrt{\Delta m^2_{21}}, m_3=\sqrt{\Delta m^2_{31}}$):
      - $\sum m_\nu^{\min} = m_2 + m_3$
      - $m_{\nu_e}^{\min} = \sqrt{m_2^2 c_{13}^2 s_{12}^2 + m_3^2 s_{13}^2}$
    - IO ($m_3=0, m_2=\sqrt{|\Delta m^2_{32}|}, m_1=\sqrt{|\Delta m^2_{32}| - \Delta m^2_{21}}$):
      - $\sum m_\nu^{\min} = m_1 + m_2$
      - $m_{\nu_e}^{\min} = \sqrt{m_1^2 c_{13}^2 c_{12}^2 + m_2^2 c_{13}^2 s_{12}^2}$
      - $m_{ee}^{\min} = c_{13}^2 |m_1 c_{12}^2 - m_2 s_{12}^2|$ (ASSUMED destructive Majorana phase $\alpha_{21} = \pi$, $m_3=0$).
  - 1-dof $\chi^2$ to two-sided Gaussian $p$-value and significance: $p = \mathrm{erfc}(\sqrt{\chi^2/2})$, $\#\sigma = \sqrt{\chi^2}$.

## Locked Falsifiable Predictions

- **P1 (DERIVED from IMPORTED Table 2): Eq. (2.3) $3\sigma$ relative precisions.**
  Every NuFit 7.0 $3\sigma$ relative precision in Eq. (2.3) ($\theta_{12}, \theta_{13}, \theta_{23}, \Delta m^2_{21}, |\Delta m^2_{3\ell}|, \delta_{\mathrm{CP}}$ across NO/IO and ATM-IC23 / ATM-tables) reproduces from Table 2's $3\sigma$ ranges within $\pm 0.15$ percentage points for 1-decimal entries and $\pm 1.0$ percentage point for integer-% entries ($\theta_{23}, \delta_{\mathrm{CP}}$).

- **P2 (DERIVED from IMPORTED Table 2; ASSUMED independent extrema for $3\sigma$ box): Eq. (2.4) first-row $|U_{ei}|$ and Eq. (2.6) $J_{\mathrm{CP}}^{\max}$.**
  - P2a: Independent $3\sigma$ extrema of $(|U_{e1}|, |U_{e2}|, |U_{e3}|)$ match Eq. (2.4)'s first row `[0.815->0.835, 0.530->0.560, 0.144->0.155]` within $\pm 0.003$ on every endpoint.
  - P2b: $J_{\mathrm{CP}}^{\max}$ at the Table 2 NO/IO best-fit points matches Eq. (2.6)'s `0.0336` within $\pm 0.0005$.

- **P3 (DERIVED from IMPORTED Table 2 & Eqs. 6.5–6.11): Neutrino mass-scale lower bounds at $m_0 = 0$.**
  Evaluating the exact formulas over Table 2's best-fit and $3\sigma$ lower-bound corners:
  - P3a: $\sum m_\nu^{\min}$ reproduces Eq. (6.10) (`0.058 eV` NO, `0.099 eV` IO) within $\pm 0.001\ \mathrm{eV}$ at the $3\sigma$ lower bound (and best-fit within $+0.0015\ \mathrm{eV}$).
  - P3b: $m_{\nu_e}^{\min}$ (IO) reproduces Eq. (6.9) (`0.048 eV`) within $\pm 0.001\ \mathrm{eV}$.
  - P3c: $m_{ee}^{\min}$ (IO) reproduces Eq. (6.11) (`0.017 eV`) within $\pm 0.002\ \mathrm{eV}$.
  - P3d: $m_{\nu_e}^{\min}$ (NO) matches Eq. (6.9)'s printed `0.00086 eV` within $\pm 10\%$. *(Pre-lock note: suspected order-of-magnitude typo in paper — expected to be KILLED if exact formula gives $\approx 0.0086$–$0.0089\ \mathrm{eV}$.)*

- **P4 (DERIVED from IMPORTED Table 4): Table 4 arithmetic and 1-dof PG consistency.**
  For all 5 rows (`IC23, IC24, ORCA, SK-atmos, ATM tables`):
  - P4a: `intrinsic + synergy == Total` within $\pm 0.1$.
  - P4b: $p = \mathrm{erfc}(\sqrt{\chi^2_{\mathrm{PG}}/2})$ matches printed `p-val` within $\pm 5\%$ relative (or $\pm 0.01$ absolute for 2-digit entries).
  - P4c: $\#\sigma = \sqrt{\chi^2_{\mathrm{PG}}}$ matches printed `#σ` within $\pm 0.15\sigma$ for all 10 cells. *(Pre-lock note: suspected typo on `IC23 PG (IO)` where $\chi^2=2.29, p=0.13$ is printed as `2σ` instead of `1.5σ`.)*

- **P5 (DERIVED from IMPORTED abstract & Table 4): Mass-ordering significance and fragility.**
  - P5a: Headline $\Delta\chi^2_{\mathrm{IO}-\mathrm{NO}} = 2.1, 5.0, 14.2$ convert under 1-dof Gaussian $\sqrt{\Delta\chi^2}$ to `1.45σ`, `2.24σ`, `3.77σ` (within $\pm 0.02\sigma$).
  - P5b: In Table 4, the ATM-tables total ($\Delta\chi^2 = 16.5$) is split into intrinsic matter-effect ($5.8$, dominated by `SK-atmos` $= 5.7$) plus $ee/\mu\mu$-synergy ($10.7$, with `ORCA` contributing $4.9$ despite a $2.9\sigma$ NO / $3.6\sigma$ IO PG tension with reactors). Removing `SK-atmos` ($6.6$) or removing `ORCA` ($4.7$) from the global `14.2` drops the NO preference to $< 3.1\sigma$ (and removing `SK-atmos` drops it below $3\sigma$, $\Delta\chi^2 < 9.0$).

- **P6 (DERIVED cross-check with atlas card `x.physics.negative-numass-question`):**
  NuFit 7.0's NO $\sum m_\nu$ lower bound (`0.058 eV`, best-fit `~0.059 eV`) agrees with the `58–59 meV` floor already cited in `x.physics.negative-numass-question` within $\pm 1\ \mathrm{meV}$, so JUNO's precision upgrade does not relieve the cosmological $\sum m_\nu$ tension.

## Verdict Criterion
- **REDUCES-TO-KNOWN** if the underlying three-flavor neutrino oscillation physics is standard PMNS mechanics and the core parameter/mass-scale derivations hold (even if individual paper bookkeeping typos in P3d/P4c are KILLED).
- **KILLED** if the core oscillation-to-mass-scale relations fail beyond tolerance without being an obvious printing typo.
