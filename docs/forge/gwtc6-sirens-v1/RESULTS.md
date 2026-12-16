# RESULTS — GWTC-6 standard sirens (arXiv:2612.23218)
LOCK commit 5b0b4f9 at 01:10:32 CST (LOCK text says "~01:20"; the commit time is the real one). Code test.py run after the lock; raw output in output.txt.
Not blind: abstract, Eq. 2-7 and parts of Tables 4/5 read before locking; P2 mismatch suspected by mental arithmetic before lock (disclosed in LOCK).

| # | Prediction | Real output | Verdict |
|---|---|---|---|
| P1 | 24.7% (Transition vs Default spin) from 68.3% widths, ±0.5 pp | widths 24.4 → 18.4, reduction 24.59% (diff 0.11 pp) | SURVIVED |
| P2 | 27.6% (Transition vs baseline spectral) from 68.3% widths, ±0.5 pp | 24.3 → 18.4 = 24.28%; 90% widths 25.43%; fractional widths 19.97%. No tried definition gives 27.6% | KILLED (paper bookkeeping; the 27.6% is not reproducible from the quoted intervals. Possibly computed from posterior samples or a different reference row; unresolved) |
| P3 | Baseline < 1σ from Planck and SH0ES | Planck 0.712σ, SH0ES 0.129σ | SURVIVED |
| P4 | GR inside 68.3% CI of Xi0 and c_M | Xi0 [0.8, 1.5] ∋ 1; c_M [−0.6, 2.1] ∋ 0 | SURVIVED (trivial) |
| P5 | 8.5% ≤ sqrt-N expectation (+1 pp) | 1 − sqrt(242/303) = 10.63%; observed 8.5% | SURVIVED (new O4c BBHs add less than counting statistics would; consistent with GW170817 + population-model systematics dominating) |
| P6 | split-normal(GW170817 alone) × split-normal(dark-only) gives median ±2.0, width ±3.0 of 71.9 / 15.1 | median 71.61 (−0.29), −7.11 +7.84, width 14.95 (−0.15) | SURVIVED (centre and width; the product is more symmetric than the paper's −6.3 +8.8, so the real posteriors are not split-normal / not independent). Cross-check bright × spectral: 70.67 −7.21 +7.96 vs paper 71.0 −6.4 +9.3 |
| P7 | Forecast (CONJECTURE, unscored) | σ ≈ 7.55 now; 3σ Planck/SH0ES separation needs σ ≈ 1.88 → ~4,900 comparable sirens under 1/sqrt(N) (P5 says real gains are slower than sqrt-N, so this is optimistic) | NOT-TESTABLE-YET |

Also DERIVED: implied GWTC-5.0 baseline 68.3% width = 15.1/(1−0.085) = 16.50 (not checked against GWTC-5.0 paper tonight).

**Verdict: REDUCES-TO-KNOWN.** 5 SURVIVED, 1 KILLED (paper-internal bookkeeping, P2), 1 forecast. Standard-siren cosmology is GR + FLRW distance-redshift; GWTC-6 sits between Planck and SH0ES and cannot yet referee the Hubble tension. No GW-friction deviation (Xi0, c_M consistent with GR). No PRR angle claimed.
Labels: inputs IMPORTED (paper + Planck 2018, Riess+2022, Abbott+2017); widths/tension/product definitions ASSUMED; computed numbers DERIVED; P7 CONJECTURE.
