# RESULTS — NuFit 7.0 global analysis of three-flavor neutrino oscillations (arXiv:2612.27390v1)

- **Forge folder:** `/workspace/physics/forge/2026-12-18-0100-nufit-7-0/`
- **LOCK commit:** `b19085c` (2026-12-18 01:12:43 CST, before any verification code ran)
- **Verification script:** `verify.py` (run via `python3 verify.py`, zero external dependencies)
- **Blindness:** NOT blind (abstract, Tables 1–2, Table 4, Eqs. 2.3–2.6, 6.5–6.11, Section 7 read prior to lock; disclosed in LOCK.md).
- **Overall verdict:** **REDUCES-TO-KNOWN** (standard three-flavor PMNS oscillation physics and standard mass-scale projections; three isolated paper-bookkeeping discrepancies caught and documented).

## Prediction-by-Prediction Scorecard

| ID | Label | Prediction | Measured Output | Paper Value | Verdict |
|---|---|---|---|---|---|
| **P1** | DERIVED from IMPORTED Table 2 | Eq. (2.3) $3\sigma$ relative precisions $2(x_{\rm up}-x_{\rm low})/(x_{\rm up}+x_{\rm low})$ across 20 entries | 19/20 within $\pm 0.05$–$0.37\%$; **exception:** $\delta_{\rm CP}$ (NO, ATM-IC23, $117^\circ\to 406^\circ$) gives **110.52%** | 100% (NO, ATM-IC23); all other 19 match | **PARTIAL / 19 of 20 SURVIVED, 1 KILLED** (likely capped at 100% by convention for $\delta_{\rm CP}$ in NO ATM-IC23; ATM-tables $128^\circ\to 366^\circ$ gives 96.36% vs 96%) |
| **P2a** | DERIVED from IMPORTED Table 2 (ASSUMED independent $3\sigma$ box) | First row of PMNS matrix Eq. (2.4) | IC23 NO: $|U_{e1}|\in[0.8139,0.8353]$, $|U_{e2}|\in[0.5297,0.5609]$, $|U_{e3}|\in[0.1438,0.1549]$ (ATM-tables within 0.0002) | `0.815->0.835`, `0.530->0.560`, `0.144->0.155` | **SURVIVED** (all 6 endpoints within $\le 0.0011$, well inside $\pm 0.003$) |
| **P2b** | DERIVED from IMPORTED Table 2 | Jarlskog $J_{\rm CP}^{\max}$ Eq. (2.6) | IC23 NO: `0.03362`, tbl NO: `0.03360`, IC23 IO: `0.03348`, tbl IO: `0.03351` | `0.0336 +0.0004 -0.0005` | **SURVIVED** (all within $\pm 0.00012$) |
| **P3a** | DERIVED from IMPORTED Table 2 | $\sum m_\nu^{\min}$ ($m_0=0$) vs Eq. (6.10) | NO: `0.05877 eV` (bf), `0.05820 eV` ($3\sigma$ lo, IC23); `0.05869 / 0.05813 eV` (tbl). IO: `0.09977 / 0.09846 eV` (IC23); `0.09935 / 0.09791 eV` (tbl) | `0.058 eV` (NO), `0.099 eV` (IO) | **SURVIVED** |
| **P3b** | DERIVED from IMPORTED Table 2 | $m_{\nu_e}^{\min}$ (IO, $m_0=0$) vs Eq. (6.9) | `0.04918 eV` (bf), `0.04850 eV` ($3\sigma$ lo, IC23); `0.04897 / 0.04823 eV` (tbl) | `0.048 eV` | **SURVIVED** |
| **P3c** | DERIVED from IMPORTED Table 2 (ASSUMED $\alpha_{21}=\pi$) | $m_{ee}^{\min}$ (IO, $m_0=0$) vs Eq. (6.11) | `0.01881 eV` (bf), `0.01684 eV` ($3\sigma$ lo, IC23); `0.01873 / 0.01674 eV` (tbl) | `0.017 eV` | **SURVIVED** |
| **P3d** | DERIVED from IMPORTED Table 2 | $m_{\nu_e}^{\min}$ (NO, $m_0=0$) vs Eq. (6.9) | **`0.00886 eV` (bf), `0.00845 eV` ($3\sigma$ lo, IC23)**; `0.00884 / 0.00844 eV` (tbl) | `0.00086 eV` | **KILLED (paper typo: 10× off — extra leading zero; `0.00086 eV` should be `0.0086 eV`)** |
| **P4a** | DERIVED from IMPORTED Table 4 | `intrinsic + synergy == Total` for all 5 rows | Residual `0.0` on all 5 rows | Exact | **SURVIVED** |
| **P4b** | DERIVED from IMPORTED Table 4 | 1-dof $p = \mathrm{erfc}(\sqrt{\chi^2_{\rm PG}/2})$ for all 10 cells | All 10 match within $\le 0.014$ (rounding of printed $\chi^2_{\rm PG}$) | Table 4 `p-val` | **SURVIVED** |
| **P4c** | DERIVED from IMPORTED Table 4 | $\#\sigma = \sqrt{\chi^2_{\rm PG}}$ for all 10 cells | 9/10 match within $\pm 0.06\sigma$; **exception:** `IC23 PG (IO)` ($\chi^2=2.29, p=0.1302$) gives **`1.51σ`** | `2σ` | **KILLED (paper typo in Table 4: `2σ` should be `1.5σ`)** |
| **P5** | DERIVED from IMPORTED abstract & Table 4 | Headline $\Delta\chi^2_{\rm IO-NO}=2.1, 5.0, 14.2$ and leave-one-out fragility | `1.45σ`, `2.24σ`, `3.77σ`. Removing `SK-atmos` (6.6) $\to \Delta\chi^2=7.6$ (`2.76σ`, $<3\sigma$); removing `ORCA` (4.7, which has $2.9\sigma$ NO / $3.6\sigma$ IO PG tension with reactors) $\to \Delta\chi^2=9.5$ (`3.08σ`). | Fragile preference driven by SK-atmos + reactor/ATM $|\Delta m^2_{3\ell}|$ synergy | **SURVIVED** |
| **P6** | DERIVED cross-check with `x.physics.negative-numass-question` | Oscillation $\sum m_\nu$ floor vs existing atlas card | NO floor `58.2 meV` ($3\sigma$) / `58.8 meV` (bf) vs card's `58–59 meV` | Matches within `0.8 meV` | **SURVIVED** (JUNO's precision upgrade does not relieve cosmological $\sum m_\nu$ tension) |

## Physical Takeaway
- **ESTABLISHED:** Three-flavor PMNS neutrino oscillation parameters are now measured to percent-level precision on $\theta_{12}$ (6.2% at $3\sigma$), $\theta_{13}$ (~7.5%), $\Delta m^2_{21}$ (5.7% — nearly $3\times$ tighter than NuFit 6.0 thanks to JUNO), and $|\Delta m^2_{3\ell}|$ (3.6%–4.8%). This locks the minimum neutrino mass sum at $\sum m_\nu \ge 0.058\ \mathrm{eV}$ (NO) or $\ge 0.099\ \mathrm{eV}$ (IO).
- **MAINSTREAM-HYPOTHESIS (fragile, preprint):** Normal Ordering is currently favored over Inverted Ordering by $\Delta\chi^2 = 2.1$ (no ATM), $5.0$ (with ATM-IC23), and $14.2$ (with ATM-tables: IC24 + SK-atmos + ORCA). However, the global $3.77\sigma$ preference relies on combining SK-atmos matter effects ($\Delta\chi^2 = 5.7$ intrinsic, with preliminary SK I–VI reportedly reducing this by $\sim 2$ units) with reactor/atmospheric $ee/\mu\mu$ synergy ($10.7$), where ORCA is itself in $>3\sigma$ PG tension with reactors ($2.9\sigma$ NO, $3.6\sigma$ IO) and a 1%–3% systematic shift in $|\Delta m^2_{3\ell}|$ can flip the ordering preference.
- **PRR relevance:** None directly; this is standard Standard-Model + massive-neutrino phenomenology.
