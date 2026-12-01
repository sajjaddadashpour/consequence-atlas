#!/usr/bin/env python3
"""Kinouchi-Copelli Weber-fraction vs criticality. Locked in LOCK.md; do not retune."""

from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
MASTER_SEED = 20261201
N = 2000
K = 10.0
N_STATES_REFRACTORY_END = 4  # states 2-4 refractory; 5 wraps to 0
N_BURN = 500
N_MEAS = 2000
N_TRIALS = 8
SIGMAS = np.array([0.8, 0.9, 0.95, 1.0, 1.05, 1.1], dtype=float)
R_VALUES = np.logspace(-4, -1, 12)  # 10**(-4 + 3k/11), k=0..11
INIT_EXCITED_FRAC = 0.05

# ---------------------------------------------------------------------------
# Dynamics
# ---------------------------------------------------------------------------

def build_graph(n: int, k: float, rng: np.random.Generator):
    """Directed ER, mean out-degree k, no self-loops. p_edge = k/(n-1)."""
    p_edge = k / (n - 1)
    mask = rng.random((n, n)) < p_edge
    np.fill_diagonal(mask, False)
    degrees = mask.sum(axis=1).astype(np.int32)
    dmax = int(degrees.max()) if n else 0
    dmax = max(dmax, 1)
    neighbors = np.full((n, dmax), -1, dtype=np.int32)
    cols = np.arange(n, dtype=np.int32)
    for i in range(n):
        nb = cols[mask[i]]
        neighbors[i, : nb.size] = nb
    return neighbors, degrees


def run_trial(n: int, k: float, sigma: float, r: float, rng: np.random.Generator) -> float:
    p = sigma / k
    p_ext = 1.0 - np.exp(-r)
    neighbors, _degrees = build_graph(n, k, rng)

    states = np.zeros(n, dtype=np.int8)
    states[rng.random(n) < INIT_EXCITED_FRAC] = 1

    acc = 0
    total_steps = N_BURN + N_MEAS
    for t in range(total_steps):
        excited_idx = np.flatnonzero(states == 1)
        received = np.zeros(n, dtype=np.bool_)
        if excited_idx.size:
            tgt = neighbors[excited_idx]
            trans = (tgt >= 0) & (rng.random(tgt.shape) < p)
            if trans.any():
                received[tgt[trans]] = True

        resting = states == 0
        fire = resting & (received | (rng.random(n) < p_ext))

        states = np.where(states == 0, 0, states + 1)
        states[states == N_STATES_REFRACTORY_END + 1] = 0
        states[fire] = 1

        if t >= N_BURN:
            acc += int(np.count_nonzero(states == 1))

    return acc / (N_MEAS * n)


def trial_job(payload):
    sigma, r, trial, child_ss = payload
    rng = np.random.default_rng(child_ss)
    F = run_trial(N, K, float(sigma), float(r), rng)
    return float(sigma), float(r), int(trial), float(F)


# ---------------------------------------------------------------------------
# Analysis (exactly as locked)
# ---------------------------------------------------------------------------

def ols_slope(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.size < 2:
        return None
    xbar = x.mean()
    ybar = y.mean()
    varx = np.sum((x - xbar) ** 2)
    if varx == 0:
        return None
    return float(np.sum((x - xbar) * (y - ybar)) / varx)


def analyze(F_trials: np.ndarray):
    """F_trials shape (n_sigma, n_r, n_trials)."""
    n_sigma, n_r, n_trials = F_trials.shape
    F_mean = F_trials.mean(axis=2)
    F_sd = F_trials.std(axis=2, ddof=1)

    dF_dI = np.full((n_sigma, n_r), np.nan)
    for k in range(1, n_r - 1):
        dF_dI[:, k] = (F_mean[:, k + 1] - F_mean[:, k - 1]) / (R_VALUES[k + 1] - R_VALUES[k - 1])

    interior = list(range(1, n_r - 1))
    w = np.full((n_sigma, n_r), np.nan)
    undefined = np.zeros(n_sigma, dtype=int)
    for s in range(n_sigma):
        for k in interior:
            deriv = dF_dI[s, k]
            if not np.isfinite(deriv) or deriv <= 0:
                undefined[s] += 1
                continue
            delta_I = F_sd[s, k] / deriv
            w[s, k] = delta_I / R_VALUES[k]

    slopes = []
    n_defined = []
    for s in range(n_sigma):
        xs = []
        ys = []
        for k in interior:
            if np.isfinite(w[s, k]):
                xs.append(np.log10(R_VALUES[k]))
                ys.append(w[s, k])
        n_defined.append(len(xs))
        slopes.append(ols_slope(xs, ys))

    return {
        "F_mean": F_mean,
        "F_sd": F_sd,
        "dF_dI": dF_dI,
        "w": w,
        "undefined": undefined,
        "n_defined": n_defined,
        "slopes": slopes,
        "interior": interior,
    }


def verdict(slopes):
    """Biologist's kill line, as locked."""
    reasons = []
    if any(s is None for s in slopes):
        missing = [float(SIGMAS[i]) for i, s in enumerate(slopes) if s is None]
        return "KILLED", [f"undefined slope at sigma={missing}"]

    for i, sig in enumerate(SIGMAS):
        sl = slopes[i]
        if sig < 1.0 and not (sl < 0):
            reasons.append(f"sigma={sig} < 1 but slope={sl} is not < 0")
        if sig > 1.0 and not (sl > 0):
            reasons.append(f"sigma={sig} > 1 but slope={sl} is not > 0")

    abs_slopes = [abs(s) for s in slopes]
    crit_idx = int(np.where(np.isclose(SIGMAS, 1.0))[0][0])
    # "one of the two smallest |slope|"; ties for second count as included
    order = sorted(range(len(abs_slopes)), key=lambda i: abs_slopes[i])
    # Include anyone whose |slope| is <= the second-smallest value
    second_smallest = abs_slopes[order[1]] if len(order) >= 2 else abs_slopes[order[0]]
    if abs_slopes[crit_idx] > second_smallest:
        reasons.append(
            f"sigma=1.0 |slope|={abs_slopes[crit_idx]} is not among the two smallest "
            f"(second-smallest |slope|={second_smallest})"
        )

    if reasons:
        return "KILLED", reasons
    return "SURVIVED", ["all sign conditions and |slope| rank at sigma=1.0 held"]


# ---------------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------------

def write_outputs(F_trials, analysis, verdict_str, reasons, elapsed_s, n_workers, lock_commit, timed):
    n_sigma, n_r, n_trials = F_trials.shape

    # results.csv: one row per (sigma, r, trial)
    csv_path = ROOT / "results.csv"
    with csv_path.open("w") as f:
        f.write("sigma,r,trial,F\n")
        for s in range(n_sigma):
            for k in range(n_r):
                for t in range(n_trials):
                    f.write(f"{SIGMAS[s]:.16g},{R_VALUES[k]:.16g},{t},{F_trials[s, k, t]:.16g}\n")

    # derived table also saved for inspection (not raw, but useful)
    deriv_path = ROOT / "derived.csv"
    with deriv_path.open("w") as f:
        f.write("sigma,r,I,interior,F_mean,F_sd,dF_dI,w,w_defined\n")
        interior_set = set(analysis["interior"])
        for s in range(n_sigma):
            for k in range(n_r):
                is_int = k in interior_set
                dfdI = analysis["dF_dI"][s, k]
                wv = analysis["w"][s, k]
                w_def = is_int and np.isfinite(wv)
                f.write(
                    f"{SIGMAS[s]:.16g},{R_VALUES[k]:.16g},{R_VALUES[k]:.16g},"
                    f"{int(is_int)},{analysis['F_mean'][s, k]:.16g},"
                    f"{analysis['F_sd'][s, k]:.16g},"
                    f"{dfdI:.16g},{wv:.16g},{int(w_def)}\n"
                )

    slope_map = {}
    abs_map = {}
    for i, sig in enumerate(SIGMAS):
        key = f"{sig:g}"
        sl = analysis["slopes"][i]
        slope_map[key] = sl
        abs_map[key] = None if sl is None else abs(sl)

    payload = {
        "lock_commit": lock_commit,
        "master_seed": MASTER_SEED,
        "N": N,
        "K": K,
        "n_burn": N_BURN,
        "n_meas": N_MEAS,
        "n_trials": N_TRIALS,
        "sigmas": [float(s) for s in SIGMAS],
        "r_values": [float(r) for r in R_VALUES],
        "slopes": slope_map,
        "abs_slopes": abs_map,
        "n_undefined_w": {f"{SIGMAS[i]:g}": int(analysis["undefined"][i]) for i in range(n_sigma)},
        "n_defined_points": {f"{SIGMAS[i]:g}": int(analysis["n_defined"][i]) for i in range(n_sigma)},
        "verdict": verdict_str,
        "verdict_reasons": reasons,
        "label_if_survived": "REDUCES-TO-KNOWN",
        "brain_result": "CONJECTURE",
        "in_model": "DERIVED (numerical)",
        "elapsed_s": elapsed_s,
        "n_workers": n_workers,
        "timing_probe_s": timed,
        "F_mean": {f"{SIGMAS[s]:g}": [float(analysis["F_mean"][s, k]) for k in range(n_r)] for s in range(n_sigma)},
        "F_sd": {f"{SIGMAS[s]:g}": [float(analysis["F_sd"][s, k]) for k in range(n_r)] for s in range(n_sigma)},
        "w": {
            f"{SIGMAS[s]:g}": [None if not np.isfinite(analysis["w"][s, k]) else float(analysis["w"][s, k]) for k in range(n_r)]
            for s in range(n_sigma)
        },
        "dF_dI": {
            f"{SIGMAS[s]:g}": [None if not np.isfinite(analysis["dF_dI"][s, k]) else float(analysis["dF_dI"][s, k]) for k in range(n_r)]
            for s in range(n_sigma)
        },
    }
    json_path = ROOT / "slopes.json"
    json_path.write_text(json.dumps(payload, indent=2) + "\n")

    write_results_md(analysis, verdict_str, reasons, elapsed_s, n_workers, lock_commit, timed)
    return csv_path, json_path


def fmt_slope(sl):
    if sl is None:
        return "undefined"
    return f"{sl:.6g}"


def write_results_md(analysis, verdict_str, reasons, elapsed_s, n_workers, lock_commit, timed):
    lines = []
    lines.append("# RESULTS — weber-criticality-v1")
    lines.append("")
    lines.append(f"Lock commit: `{lock_commit}`")
    lines.append("Master seed: 20261201")
    lines.append(f"Runtime: {elapsed_s:.1f} s on {n_workers} workers (timing probe {timed['worst_s']:.2f} s for one trial at σ=1.1, r=0.1; estimate was {timed['estimate_s']:.0f} s).")
    lines.append("No amendments. No retune after seeing results.")
    lines.append("")
    lines.append("Claim tested: in a Kinouchi–Copelli excitable network, the OLS slope of the Weber fraction w=ΔI/I vs log10(I) is negative for every subcritical σ, positive for every supercritical σ, and |slope| at σ=1.0 is one of the two smallest.")
    lines.append("Source: Meisel, bioRxiv doi 10.64898/2026.11.30.770305, as locked from Biologist.")
    lines.append("")
    lines.append("## Slopes")
    lines.append("")
    lines.append("| σ | slope of w vs log10(I) | |slope| | defined interior points (of 10) | undefined w (dF/dI ≤ 0) |")
    lines.append("|---|---:|---:|---:|---:|")
    abs_vals = []
    for i, sig in enumerate(SIGMAS):
        sl = analysis["slopes"][i]
        ab = "" if sl is None else f"{abs(sl):.6g}"
        if sl is not None:
            abs_vals.append((float(sig), abs(sl)))
        lines.append(
            f"| {sig:g} | {fmt_slope(sl)} | {ab} | {analysis['n_defined'][i]} | {int(analysis['undefined'][i])} |"
        )
    lines.append("")
    lines.append(f"**Verdict: {verdict_str}**")
    if verdict_str == "SURVIVED":
        lines.append("Label: REDUCES-TO-KNOWN (reproduction inside the model).")
    lines.append("Result about the real brain: CONJECTURE.")
    lines.append("Inside the model: DERIVED (numerical).")
    lines.append("")
    lines.append("Reasons:")
    for r in reasons:
        lines.append(f"- {r}")
    lines.append("")

    # F table
    lines.append("## Trial-mean F (fraction excited)")
    lines.append("")
    header = "| σ \\ r |" + "".join(f" {r:.3e} |" for r in R_VALUES)
    sep = "|---|" + "---:|" * len(R_VALUES)
    lines.append(header)
    lines.append(sep)
    for i, sig in enumerate(SIGMAS):
        row = f"| {sig:g} |"
        for k in range(len(R_VALUES)):
            row += f" {analysis['F_mean'][i, k]:.5g} |"
        lines.append(row)
    lines.append("")

    lines.append("## Weber fraction w at interior points")
    lines.append("")
    interior = analysis["interior"]
    header = "| σ \\ r |" + "".join(f" {R_VALUES[k]:.3e} |" for k in interior)
    sep = "|---|" + "---:|" * len(interior)
    lines.append(header)
    lines.append(sep)
    for i, sig in enumerate(SIGMAS):
        row = f"| {sig:g} |"
        for k in interior:
            wv = analysis["w"][i, k]
            if np.isfinite(wv):
                row += f" {wv:.5g} |"
            else:
                row += " undefined |"
        lines.append(row)
    lines.append("")

    # Anomalies / deviations
    lines.append("## Anomalies and deviations")
    lines.append("")
    # Floor effect: compare F at lowest r
    F0 = analysis["F_mean"][:, 0]
    lines.append("F at the lowest stimulus (r = 1e−4), a check for a self-sustained activity floor:")
    for i, sig in enumerate(SIGMAS):
        lines.append(f"- σ={sig:g}: F̄={F0[i]:.6g}, F̄/r={F0[i]/R_VALUES[0]:.6g}")
    sub_max = float(np.max(F0[SIGMAS < 1.0]))
    for i, sig in enumerate(SIGMAS):
        if sig > 1.0 and F0[i] > 10 * max(sub_max, 1e-12):
            lines.append(
                f"- Floor effect: at σ={sig:g}, F̄(r=1e−4)={F0[i]:.6g} is more than 10× the largest subcritical F at the same r ({sub_max:.6g}). Consistent with a self-sustained active state."
            )
    # non-monotonic / negative derivatives
    total_undef = int(analysis["undefined"].sum())
    lines.append(f"- Interior points with dF/dI ≤ 0 (w undefined): {total_undef} of {len(SIGMAS)*10}.")
    # dF/dI very small
    for i, sig in enumerate(SIGMAS):
        derivs = analysis["dF_dI"][i, interior]
        finite = derivs[np.isfinite(derivs)]
        if finite.size:
            lines.append(
                f"- σ={sig:g}: min dF/dI (interior, finite)={float(np.min(finite)):.6g}, max={float(np.max(finite)):.6g}."
            )
    # mean degree check is not stored; skip
    lines.append("- No lock deviations. Graphs were independent per (σ, r, trial). Sample sd used ddof=1. OLS used the locked formula.")
    lines.append("")
    lines.append("Raw trial-level F is in `results.csv`. Derived slopes and tables are in `slopes.json` and `derived.csv`.")
    lines.append("")
    (ROOT / "RESULTS.md").write_text("\n".join(lines) + "\n")


def lock_commit():
    import subprocess

    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        return "UNKNOWN"


# ---------------------------------------------------------------------------
# Timing + main
# ---------------------------------------------------------------------------

def time_one_trial(sigma, r, seed_ss, label):
    t0 = time.perf_counter()
    rng = np.random.default_rng(seed_ss)
    F = run_trial(N, K, sigma, r, rng)
    dt = time.perf_counter() - t0
    print(f"timing probe ({label}): {dt:.3f} s, F={F:.6g}", flush=True)
    return dt, F


def main():
    estimate_only = "--estimate-only" in sys.argv
    lock_hash = lock_commit()
    print(f"lock commit: {lock_hash}", flush=True)

    master = np.random.SeedSequence(MASTER_SEED)
    n_jobs = len(SIGMAS) * len(R_VALUES) * N_TRIALS
    children = master.spawn(n_jobs + 2)  # +2 reserved for timing probes only
    # Timing probes use the reserved children, NEVER the sweep children.
    probe_ss_worst = children[-1]
    probe_ss_mid = children[-2]
    sweep_children = children[:n_jobs]

    print("Running timing probes (not part of the recorded sweep)...", flush=True)
    dt_worst, F_worst = time_one_trial(1.1, 0.1, probe_ss_worst, "σ=1.1 r=0.1")
    dt_mid, F_mid = time_one_trial(1.0, float(R_VALUES[5]), probe_ss_mid, "σ=1.0 mid-r")

    n_workers = min(7, os.cpu_count() or 1)
    # Conservative estimate: use the slower of the two probes.
    dt_ref = max(dt_worst, dt_mid)
    estimate_s = dt_ref * n_jobs / n_workers * 1.15
    timed = {
        "worst_s": dt_worst,
        "mid_s": dt_mid,
        "F_worst_probe": F_worst,
        "F_mid_probe": F_mid,
        "estimate_s": estimate_s,
        "n_workers": n_workers,
    }
    print(
        f"estimate: {estimate_s:.0f} s ({estimate_s/60:.1f} min) for {n_jobs} trials on {n_workers} workers",
        flush=True,
    )
    if estimate_s > 20 * 60:
        print(
            f"STOP: estimated runtime {estimate_s/60:.1f} min exceeds the 20 min cap. "
            "Lock is unchanged; full sweep not run.",
            flush=True,
        )
        (ROOT / "TIMING_STOP.json").write_text(json.dumps(timed, indent=2) + "\n")
        return 2
    if estimate_only:
        print("estimate-only: stopping before the sweep.", flush=True)
        return 0

    jobs = []
    idx = 0
    for s, sigma in enumerate(SIGMAS):
        for k, r in enumerate(R_VALUES):
            for t in range(N_TRIALS):
                jobs.append((float(sigma), float(r), t, sweep_children[idx]))
                idx += 1
    assert idx == n_jobs

    F_trials = np.full((len(SIGMAS), len(R_VALUES), N_TRIALS), np.nan)
    sigma_index = {float(s): i for i, s in enumerate(SIGMAS)}
    # float keys can be fussy; match by rounding
    def sig_idx(sigma):
        return int(np.argmin(np.abs(SIGMAS - sigma)))

    def r_idx(r):
        return int(np.argmin(np.abs(R_VALUES - r)))

    t0 = time.perf_counter()
    done = 0
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(trial_job, job) for job in jobs]
        for fut in as_completed(futs):
            sigma, r, trial, F = fut.result()
            F_trials[sig_idx(sigma), r_idx(r), trial] = F
            done += 1
            if done % 48 == 0 or done == n_jobs:
                elapsed = time.perf_counter() - t0
                print(f"progress {done}/{n_jobs}  elapsed {elapsed:.1f}s  last F={F:.6g} (σ={sigma}, r={r:.3e}, trial={trial})", flush=True)

    elapsed_s = time.perf_counter() - t0
    if np.isnan(F_trials).any():
        raise RuntimeError(f"missing trials: {np.isnan(F_trials).sum()}")

    analysis = analyze(F_trials)
    vstr, reasons = verdict(analysis["slopes"])
    write_outputs(F_trials, analysis, vstr, reasons, elapsed_s, n_workers, lock_hash, timed)

    print("slopes:", {f"{SIGMAS[i]:g}": analysis["slopes"][i] for i in range(len(SIGMAS))}, flush=True)
    print("verdict:", vstr, reasons, flush=True)
    print(f"wrote results.csv, derived.csv, slopes.json, RESULTS.md in {elapsed_s:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
