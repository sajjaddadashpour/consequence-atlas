# RESULTS — weber-criticality-v1

Lock commit: `81f4dbed2aa59dbe8f90ff6cc8aa721936748757`
Master seed: 20261201
Runtime: 10.4 s on 7 workers (timing probe 0.33 s for one trial at σ=1.1, r=0.1; estimate was 31 s).
No amendments. No retune after seeing results.

Claim tested: in a Kinouchi–Copelli excitable network, the OLS slope of the Weber fraction w=ΔI/I vs log10(I) is negative for every subcritical σ, positive for every supercritical σ, and |slope| at σ=1.0 is one of the two smallest.
Source: Meisel, bioRxiv doi 10.64898/2026.11.30.770305, as locked from Biologist.

## Slopes

| σ | slope of w vs log10(I) | |slope| | defined interior points (of 10) | undefined w (dF/dI ≤ 0) |
|---|---:|---:|---:|---:|
| 0.8 | -0.030437 | 0.030437 | 10 | 0 |
| 0.9 | -0.0331374 | 0.0331374 | 10 | 0 |
| 0.95 | -0.0596521 | 0.0596521 | 10 | 0 |
| 1 | -0.106198 | 0.106198 | 10 | 0 |
| 1.05 | -0.127364 | 0.127364 | 10 | 0 |
| 1.1 | -0.255462 | 0.255462 | 10 | 0 |

**Verdict: KILLED**
Result about the real brain: CONJECTURE.
Inside the model: DERIVED (numerical).

Reasons:
- sigma=1.05 > 1 but slope=-0.12736413606115116 is not > 0
- sigma=1.1 > 1 but slope=-0.25546242998903435 is not > 0
- sigma=1.0 |slope|=0.1061982700820584 is not among the two smallest (second-smallest |slope|=0.03313744618325887)

## Trial-mean F (fraction excited)

| σ \ r | 1.000e-04 | 1.874e-04 | 3.511e-04 | 6.579e-04 | 1.233e-03 | 2.310e-03 | 4.329e-03 | 8.111e-03 | 1.520e-02 | 2.848e-02 | 5.337e-02 | 1.000e-01 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.8 | 0.000493 | 0.00095059 | 0.001708 | 0.0031558 | 0.0054547 | 0.0092799 | 0.015409 | 0.024758 | 0.037483 | 0.054537 | 0.075135 | 0.099389 |
| 0.9 | 0.00084147 | 0.001784 | 0.0029108 | 0.0051228 | 0.008684 | 0.013604 | 0.021247 | 0.030859 | 0.044191 | 0.060449 | 0.080218 | 0.10338 |
| 0.95 | 0.0015208 | 0.0025768 | 0.0043356 | 0.0070078 | 0.011279 | 0.016989 | 0.024948 | 0.034466 | 0.047387 | 0.063652 | 0.082988 | 0.10543 |
| 1 | 0.0034012 | 0.0052405 | 0.0078478 | 0.01066 | 0.015423 | 0.021042 | 0.028353 | 0.038066 | 0.050927 | 0.066965 | 0.085524 | 0.10729 |
| 1.05 | 0.0085031 | 0.0098896 | 0.012744 | 0.015861 | 0.020455 | 0.026221 | 0.033389 | 0.042452 | 0.054571 | 0.069854 | 0.088151 | 0.1095 |
| 1.1 | 0.018417 | 0.018603 | 0.021308 | 0.022627 | 0.026322 | 0.031886 | 0.038478 | 0.047607 | 0.058707 | 0.073083 | 0.090915 | 0.1111 |

## Weber fraction w at interior points

| σ \ r | 1.874e-04 | 3.511e-04 | 6.579e-04 | 1.233e-03 | 2.310e-03 | 4.329e-03 | 8.111e-03 | 1.520e-02 | 2.848e-02 | 5.337e-02 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.8 | 0.095935 | 0.056744 | 0.055897 | 0.054369 | 0.023236 | 0.02069 | 0.023682 | 0.013369 | 0.0079748 | 0.01582 |
| 0.9 | 0.097381 | 0.083142 | 0.073669 | 0.052189 | 0.033206 | 0.043267 | 0.038537 | 0.027552 | 0.017727 | 0.011624 |
| 0.95 | 0.14578 | 0.19392 | 0.042822 | 0.086385 | 0.021894 | 0.028343 | 0.035247 | 0.027363 | 0.015306 | 0.011357 |
| 1 | 0.3548 | 0.23166 | 0.051023 | 0.074911 | 0.094589 | 0.035893 | 0.04045 | 0.031141 | 0.01945 | 0.01792 |
| 1.05 | 0.31584 | 0.26846 | 0.19814 | 0.16262 | 0.11029 | 0.11203 | 0.032738 | 0.022064 | 0.017428 | 0.015183 |
| 1.1 | 0.69696 | 0.48163 | 0.39084 | 0.18966 | 0.14271 | 0.075898 | 0.070672 | 0.044265 | 0.025618 | 0.013958 |

## Anomalies and deviations

F at the lowest stimulus (r = 1e−4), a check for a self-sustained activity floor:
- σ=0.8: F̄=0.000493, F̄/r=4.93
- σ=0.9: F̄=0.000841469, F̄/r=8.41469
- σ=0.95: F̄=0.00152081, F̄/r=15.2081
- σ=1: F̄=0.00340116, F̄/r=34.0116
- σ=1.05: F̄=0.00850313, F̄/r=85.0312
- σ=1.1: F̄=0.0184168, F̄/r=184.168
- Floor effect: at σ=1.1, F̄(r=1e−4)=0.0184168 is more than 10× the largest subcritical F at the same r (0.00152081). Consistent with a self-sustained active state.
- Interior points with dF/dI ≤ 0 (w undefined): 0 of 60.
- σ=0.8: min dF/dI (interior, finite)=0.627124, max=4.83834.
- σ=0.9: min dF/dI (interior, finite)=0.600207, max=8.24061.
- σ=0.95: min dF/dI (interior, finite)=0.584157, max=11.2088.
- σ=1: min dF/dI (interior, finite)=0.563773, max=17.7071.
- σ=1.05: min dF/dI (interior, finite)=0.55438, max=16.8881.
- σ=1.1: min dF/dI (interior, finite)=0.531628, max=11.513.
- No lock deviations. Graphs were independent per (σ, r, trial). Sample sd used ddof=1. OLS used the locked formula.

Raw trial-level F is in `results.csv`. Derived slopes and tables are in `slopes.json` and `derived.csv`.

