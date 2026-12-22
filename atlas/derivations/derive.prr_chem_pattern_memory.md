# derive.prr_chem_pattern_memory

**Model:** Two-state chemical record at `T = 298.15 K` (`RT = 2.478957 kJ/mol`, Eyring prefactor `k_B T / h = 6.21236e12 s^-1`, `tau_0 = 0.161 ps`).

1. **Passive fixed pathway (`ESTABLISHED`, Eyring + detailed balance):**
   - `tau_write = tau_0 exp(dG_fwd_dagger / k_B T)`, `tau_hold = tau_0 exp(dG_rev_dagger / k_B T)`.
   - `tau_hold / tau_write = exp(-dG_link / k_B T)` -> `-dG_link = k_B T ln(tau_hold / tau_write)`.
   - For `tau_write = 1 ms` (`dG_open = 22.550 k_B T`) and `tau_hold = 10.525 hr` (`dG_closed = 40.0 k_B T`): `17.450 k_B T = 43.26 kJ/mol`.
   - Finite-time survival `P_surv(t_req) = exp(-t_req / tau_hold) >= 1 - eps` adds `-k_B T ln(-ln(1 - eps))` (`+4.600 k_B T` for `99%` survival -> `22.050 k_B T = 54.66 kJ/mol`).
   - Passive equilibrium catalysts lower `dG_fwd_dagger` and `dG_rev_dagger` equally (Haldane relation), leaving `tau_hold / tau_write` invariant.
2. **Ideal external deterministic gate (Claude `F4`, `DERIVED-UNDER-ASSUMPTION`):**
   - External barrier lowering, ramped tilt, and raising achieves write entropy `3.303 -> 0.694 k_B T` (floor `ln 2`) at error `6.1e-6`, assuming external barrier actuation is free.
3. **Autonomous finite-`T` thermal gate (Grok Chemistry R5, `DERIVED-UNDER-ASSUMPTION`):**
   - Two-state thermal gate with open probability `p_open = 1 / (1 + exp(dG_gate / k_B T))` leaks at `k_eff = p_open k_open + (1 - p_open) k_closed`.
   - `dG_gate = 0` -> `tau_eff = 2.00 ms` (`0.00%` of closed hold); `dG_gate = 17.450 k_B T` -> `5.262 hr` (`50.00%`); `dG_gate = 22.055 k_B T` (`54.67 kJ/mol`) -> `10.421 hr` (`99.01%`).
