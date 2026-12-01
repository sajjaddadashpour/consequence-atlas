#!/usr/bin/env python3
"""Kinouchi-Copelli Weber-fraction deviation from the response-adjusted Poisson null.
Locked in LOCK.md; do not retune.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
MASTER_SEED = 20261203
N_VALUES = np.array([2000, 8000], dtype=int)
K = 10.0
N_STATES_REFRACTORY_END = 4  # states 2-4 refractory; 5 wraps to 0
N_BURN = 500
N_WINDOWS = 20
WINDOW = 200
N_MEAS = N_WINDOWS * WINDOW  # 4000
N_TRIALS = 8
SIGMAS = np.array([0.8, 0.9, 0.95, 1.0, 1.05, 1.1], dtype=float)
R_VALUES = np.logspace(-4, -1, 12)  # 10**(-4 + 3k/11), k=0..11
INIT_EXCITED_FRAC = 0.05
RUNTIME_CAP_S = 25 * 60


# ---------------------------------------------------------------------------
# Dynamics (same as v1/v2, returning fixed-length windows)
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


def run_trial(n: int, k: float, sigma: float, r: float, rng: np.random.Generator) -> np.ndarray:
    """Return F_window for each of 20 consecutive 200-step windows after burn-in."""
    p = sigma / k
    p_ext = 1.0 - np.exp(-r)
    neighbors, _degrees = build_graph(n, k, rng)

    states = np.zeros(n, dtype=np.int8)
    states[rng.random(n) < INIT_EXCITED_FRAC] = 1

    window_acc = np.zeros(N_WINDOWS, dtype=np.int64)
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
            w = (t - N_BURN) // WINDOW
            window_acc[w] += int(np.count_nonzero(states == 1))

    return window_acc / (WINDOW * n)


def trial_job(payload):
    n, sigma, r, trial, child_ss = payload
    rng = np.random.default_rng(child_ss)
    F_windows = run_trial(int(n), K, float(sigma), float(r), rng)
    return int(n), float(sigma), float(r), int(trial), F_windows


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


def analyze_one_N(F_windows: np.ndarray):
    """F_windows shape (n_sigma, n_r, n_trials, n_windows)."""
    n_sigma, n_r, n_trials, n_windows = F_windows.shape
    assert n_trials * n_windows == 160

    F = F_windows.reshape(n_sigma, n_r, n_trials * n_windows).mean(axis=2)
    sd = F_windows.reshape(n_sigma, n_r, n_trials * n_windows).std(axis=2, ddof=1)
    var = F_windows.reshape(n_sigma, n_r, n_trials * n_windows).var(axis=2, ddof=1)

    dF_dI = np.full((n_sigma, n_r), np.nan)
    for k in range(1, n_r - 1):
        dF_dI[:, k] = (F[:, k + 1] - F[:, k - 1]) / (R_VALUES[k + 1] - R_VALUES[k - 1])

    interior = list(range(1, n_r - 1))
    w = np.full((n_sigma, n_r), np.nan)
    undefined = np.zeros(n_sigma, dtype=int)
    for s in range(n_sigma):
        for k in interior:
            deriv = dF_dI[s, k]
            if not np.isfinite(deriv) or deriv <= 0:
                undefined[s] += 1
                continue
            delta_I = sd[s, k] / deriv
            wv = delta_I / R_VALUES[k]
            if not np.isfinite(wv) or wv <= 0:
                undefined[s] += 1
                continue
            w[s, k] = wv

    betas = []
    n_defined = []
    for s in range(n_sigma):
        xs = []
        ys = []
        for k in interior:
            if np.isfinite(w[s, k]) and w[s, k] > 0:
                xs.append(np.log10(R_VALUES[k]))
                ys.append(np.log10(w[s, k]))
        n_defined.append(len(xs))
        betas.append(ols_slope(xs, ys))

    # m(σ): OLS slope of log10(F) vs log10(I) over the same 10 interior points
    ms = []
    n_defined_m = []
    for s in range(n_sigma):
        xs = []
        ys = []
        for k in interior:
            Fv = F[s, k]
            if np.isfinite(Fv) and Fv > 0:
                xs.append(np.log10(R_VALUES[k]))
                ys.append(np.log10(Fv))
        n_defined_m.append(len(xs))
        ms.append(ols_slope(xs, ys))

    minus_m_over_2 = [None if m is None else (-0.5 * m) for m in ms]
    # δ = β + m/2 = β − (−m/2)
    deltas = []
    for b, m in zip(betas, ms):
        if b is None or m is None:
            deltas.append(None)
        else:
            deltas.append(b + 0.5 * m)

    # Fano factor = Var_window / F; diagnostic slope only
    fano = np.full((n_sigma, n_r), np.nan)
    fano_slopes = []
    n_defined_fano = []
    for s in range(n_sigma):
        xs = []
        ys = []
        for k in interior:
            Fv = F[s, k]
            Vv = var[s, k]
            if np.isfinite(Fv) and Fv > 0 and np.isfinite(Vv) and Vv > 0:
                fv = Vv / Fv
                fano[s, k] = fv
                xs.append(np.log10(R_VALUES[k]))
                ys.append(np.log10(fv))
        n_defined_fano.append(len(xs))
        fano_slopes.append(ols_slope(xs, ys))

    return {
        "F": F,
        "sd": sd,
        "var": var,
        "dF_dI": dF_dI,
        "w": w,
        "fano": fano,
        "undefined": undefined,
        "n_defined": n_defined,
        "n_defined_m": n_defined_m,
        "n_defined_fano": n_defined_fano,
        "betas": betas,
        "ms": ms,
        "minus_m_over_2": minus_m_over_2,
        "deltas": deltas,
        "fano_slopes": fano_slopes,
        "interior": interior,
    }


def verdict_one_N(deltas):
    """Per-N PASS/FAIL, as locked."""
    reasons = []
    if any(d is None for d in deltas):
        missing = [float(SIGMAS[i]) for i, d in enumerate(deltas) if d is None]
        return "FAIL", [f"undefined beta/m/delta at sigma={missing}"]

    for i, sig in enumerate(SIGMAS):
        d = deltas[i]
        if sig < 1.0 and not (d < 0):
            reasons.append(f"sigma={sig} < 1 but delta={d} is not < 0")
        if sig > 1.0 and not (d > 0):
            reasons.append(f"sigma={sig} > 1 but delta={d} is not > 0")

    abs_d = [abs(d) for d in deltas]
    crit_idx = int(np.where(np.isclose(SIGMAS, 1.0))[0][0])
    order = sorted(range(len(abs_d)), key=lambda i: abs_d[i])
    second_smallest = abs_d[order[1]] if len(order) >= 2 else abs_d[order[0]]
    if abs_d[crit_idx] > second_smallest:
        reasons.append(
            f"sigma=1.0 |delta|={abs_d[crit_idx]} is not among the two smallest "
            f"(second-smallest |delta|={second_smallest})"
        )

    if reasons:
        return "FAIL", reasons
    return "PASS", ["all sign conditions and |delta| rank at sigma=1.0 held"]


def overall_verdict(per_N):
    """SURVIVED only if every N is PASS."""
    reasons = []
    all_pass = True
    for n in N_VALUES:
        key = int(n)
        v = per_N[key]["verdict"]
        if v != "PASS":
            all_pass = False
            reasons.append(f"N={key} is {v}: " + "; ".join(per_N[key]["reasons"]))
        else:
            reasons.append(f"N={key} is PASS")
    if all_pass:
        return "SURVIVED", reasons
    return "KILLED", reasons


# ---------------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------------

def fmt_num(x):
    if x is None:
        return "undefined"
    return f"{x:.6g}"


def series_to_json(arr):
    return [None if not np.isfinite(v) else float(v) for v in arr]


def write_outputs(F_windows, analyses, per_N, ov_str, ov_reasons, elapsed_s, n_workers, lock_commit, timed):
    n_N, n_sigma, n_r, n_trials, n_windows = F_windows.shape

    csv_path = ROOT / "results.csv"
    with csv_path.open("w") as f:
        f.write("N,sigma,r,trial,window,F_window\n")
        for iN in range(n_N):
            for s in range(n_sigma):
                for k in range(n_r):
                    for t in range(n_trials):
                        for w in range(n_windows):
                            f.write(
                                f"{int(N_VALUES[iN])},{SIGMAS[s]:.16g},{R_VALUES[k]:.16g},"
                                f"{t},{w},{F_windows[iN, s, k, t, w]:.16g}\n"
                            )

    by_N = {}
    for iN, n in enumerate(N_VALUES):
        a = analyses[iN]
        key = str(int(n))
        beta_map = {}
        m_map = {}
        minus_m_map = {}
        delta_map = {}
        abs_delta_map = {}
        fano_slope_map = {}
        for i, sig in enumerate(SIGMAS):
            sk = f"{sig:g}"
            beta_map[sk] = a["betas"][i]
            m_map[sk] = a["ms"][i]
            minus_m_map[sk] = a["minus_m_over_2"][i]
            delta_map[sk] = a["deltas"][i]
            abs_delta_map[sk] = None if a["deltas"][i] is None else abs(a["deltas"][i])
            fano_slope_map[sk] = a["fano_slopes"][i]
        by_N[key] = {
            "N": int(n),
            "verdict": per_N[int(n)]["verdict"],
            "verdict_reasons": per_N[int(n)]["reasons"],
            "beta": beta_map,
            "m": m_map,
            "minus_m_over_2": minus_m_map,
            "delta": delta_map,
            "abs_delta": abs_delta_map,
            "fano_slope": fano_slope_map,
            "n_undefined_w": {f"{SIGMAS[i]:g}": int(a["undefined"][i]) for i in range(n_sigma)},
            "n_defined_points": {f"{SIGMAS[i]:g}": int(a["n_defined"][i]) for i in range(n_sigma)},
            "n_defined_m": {f"{SIGMAS[i]:g}": int(a["n_defined_m"][i]) for i in range(n_sigma)},
            "n_defined_fano": {f"{SIGMAS[i]:g}": int(a["n_defined_fano"][i]) for i in range(n_sigma)},
            "F": {f"{SIGMAS[s]:g}": [float(a["F"][s, k]) for k in range(n_r)] for s in range(n_sigma)},
            "sd": {f"{SIGMAS[s]:g}": [float(a["sd"][s, k]) for k in range(n_r)] for s in range(n_sigma)},
            "var": {f"{SIGMAS[s]:g}": [float(a["var"][s, k]) for k in range(n_r)] for s in range(n_sigma)},
            "w": {f"{SIGMAS[s]:g}": series_to_json(a["w"][s]) for s in range(n_sigma)},
            "fano": {f"{SIGMAS[s]:g}": series_to_json(a["fano"][s]) for s in range(n_sigma)},
            "dF_dI": {f"{SIGMAS[s]:g}": series_to_json(a["dF_dI"][s]) for s in range(n_sigma)},
        }

    payload = {
        "lock_commit": lock_commit,
        "master_seed": MASTER_SEED,
        "N_values": [int(n) for n in N_VALUES],
        "K": K,
        "n_burn": N_BURN,
        "n_windows": N_WINDOWS,
        "window": WINDOW,
        "n_meas": N_MEAS,
        "n_trials": N_TRIALS,
        "n_windows_pooled": N_TRIALS * N_WINDOWS,
        "sigmas": [float(s) for s in SIGMAS],
        "r_values": [float(r) for r in R_VALUES],
        "delta_definition": "delta = beta + m/2, with m = OLS slope of log10(F) vs log10(I) over the 10 interior points; beta_null = -m/2 (DERIVED, Mathematician)",
        "fano_slope_definition": "OLS slope of log10(Var_window/F) vs log10(I) over the same 10 interior points; diagnostic only",
        "written_prior": "v1 data predict no sign change (Mathematician); KILL is expected; final readout iteration",
        "by_N": by_N,
        "overall_verdict": ov_str,
        "overall_verdict_reasons": ov_reasons,
        "label_if_survived": "REDUCES-TO-KNOWN",
        "brain_result": "CONJECTURE",
        "in_model": "DERIVED (numerical)",
        "null_status": "DERIVED (Mathematician): beta_null = -m/2",
        "elapsed_s": elapsed_s,
        "n_workers": n_workers,
        "timing_probe_s": timed,
    }
    json_path = ROOT / "betas.json"
    json_path.write_text(json.dumps(payload, indent=2) + "\n")

    write_results_md(analyses, per_N, ov_str, ov_reasons, elapsed_s, n_workers, lock_commit, timed)
    return csv_path, json_path


def write_results_md(analyses, per_N, ov_str, ov_reasons, elapsed_s, n_workers, lock_commit, timed):
    lines = []
    lines.append("# RESULTS — weber-criticality-v3")
    lines.append("")
    lines.append(f"Lock commit: `{lock_commit}`")
    lines.append(f"Master seed: {MASTER_SEED}")
    probe_note = (
        f"timing probes: N=2000 σ=1.1 r=0.1 {timed['n2000_worst_s']:.2f} s; "
        f"N=8000 σ=1.1 r=0.1 {timed['n8000_worst_s']:.2f} s; "
        f"N=8000 mid-r {timed['n8000_mid_s']:.2f} s; "
        f"estimate was {timed['estimate_s']:.0f} s"
    )
    lines.append(f"Runtime: {elapsed_s:.1f} s on {n_workers} workers ({probe_note}).")
    lines.append("No amendments. No retune after seeing results.")
    lines.append("")
    lines.append(
        "Claim tested: in a Kinouchi–Copelli excitable network, the deviation "
        "δ = β + m/2 of the OLS slope β of log10(w) vs log10(I) from the "
        "response-adjusted Poisson null −m/2 is negative for every subcritical σ, "
        "positive for every supercritical σ, and |δ| at σ=1.0 is one of the "
        "two smallest, at both N=2000 and N=8000. "
        "m(σ) is the OLS slope of log10(F) vs log10(I) over the same 10 interior points in the same run."
    )
    lines.append(
        "Source of the original claim: Meisel, bioRxiv doi 10.64898/2026.11.30.770305. "
        "v3 null β_null = −m/2: Mathematician, after the v2 KILL. "
        "The −m/2 null is DERIVED."
    )
    lines.append(
        "Written prior (Mathematician, from v1 data): no sign change of δ is predicted, "
        "so a KILL is expected and unsurprising. This is the final readout iteration."
    )
    lines.append(
        "w = ΔI/I with ΔI = sd(F_window) / (dF/dI); sd is pooled over 160 fixed W=200 windows. "
        "The Fano-factor slope (OLS of log10(Var_window/F) vs log10(I) on the same points) is diagnostic only."
    )
    lines.append("")

    lines.append("## m, β, −m/2, δ, and Fano slope by N and σ")
    lines.append("")
    lines.append(
        "| N | σ | m (slope of log10(F) vs log10(I)) | β (slope of log10(w) vs log10(I)) | "
        "−m/2 | δ = β + m/2 | Fano slope | |δ| | defined interior points (of 10) | undefined w |"
    )
    lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for iN, n in enumerate(N_VALUES):
        a = analyses[iN]
        for i, sig in enumerate(SIGMAS):
            m = a["ms"][i]
            b = a["betas"][i]
            nm = a["minus_m_over_2"][i]
            d = a["deltas"][i]
            fs = a["fano_slopes"][i]
            ad = "" if d is None else f"{abs(d):.6g}"
            lines.append(
                f"| {int(n)} | {sig:g} | {fmt_num(m)} | {fmt_num(b)} | {fmt_num(nm)} | "
                f"{fmt_num(d)} | {fmt_num(fs)} | {ad} | "
                f"{a['n_defined'][i]} | {int(a['undefined'][i])} |"
            )
    lines.append("")

    for n in N_VALUES:
        rec = per_N[int(n)]
        lines.append(f"**N={int(n)}: {rec['verdict']}**")
        for r in rec["reasons"]:
            lines.append(f"- {r}")
        lines.append("")

    lines.append(f"**Overall verdict: {ov_str}**")
    if ov_str == "SURVIVED":
        lines.append("Label: REDUCES-TO-KNOWN (reproduction inside the model).")
    lines.append("Result about the real brain: CONJECTURE.")
    lines.append("Inside the model: DERIVED (numerical).")
    lines.append("Response-adjusted Poisson null −m/2: DERIVED (Mathematician).")
    lines.append("Written prior: v1 data predict no sign change; a KILL is expected.")
    lines.append("")
    lines.append("Overall reasons:")
    for r in ov_reasons:
        lines.append(f"- {r}")
    lines.append("")

    interior = analyses[0]["interior"]
    for iN, n in enumerate(N_VALUES):
        a = analyses[iN]
        lines.append(f"## N={int(n)}: pooled-mean F (fraction excited, 160 windows)")
        lines.append("")
        header = "| σ \\ r |" + "".join(f" {r:.3e} |" for r in R_VALUES)
        sep = "|---|" + "---:|" * len(R_VALUES)
        lines.append(header)
        lines.append(sep)
        for i, sig in enumerate(SIGMAS):
            row = f"| {sig:g} |"
            for k in range(len(R_VALUES)):
                row += f" {a['F'][i, k]:.5g} |"
            lines.append(row)
        lines.append("")

        lines.append(f"## N={int(n)}: Weber fraction w at interior points")
        lines.append("")
        header = "| σ \\ r |" + "".join(f" {R_VALUES[k]:.3e} |" for k in interior)
        sep = "|---|" + "---:|" * len(interior)
        lines.append(header)
        lines.append(sep)
        for i, sig in enumerate(SIGMAS):
            row = f"| {sig:g} |"
            for k in interior:
                wv = a["w"][i, k]
                if np.isfinite(wv):
                    row += f" {wv:.5g} |"
                else:
                    row += " undefined |"
            lines.append(row)
        lines.append("")

        lines.append(f"## N={int(n)}: Fano factor Var_window/F at interior points (diagnostic)")
        lines.append("")
        header = "| σ \\ r |" + "".join(f" {R_VALUES[k]:.3e} |" for k in interior)
        sep = "|---|" + "---:|" * len(interior)
        lines.append(header)
        lines.append(sep)
        for i, sig in enumerate(SIGMAS):
            row = f"| {sig:g} |"
            for k in interior:
                fv = a["fano"][i, k]
                if np.isfinite(fv):
                    row += f" {fv:.5g} |"
                else:
                    row += " undefined |"
            lines.append(row)
        lines.append("")

    lines.append("## Anomalies and deviations")
    lines.append("")
    for iN, n in enumerate(N_VALUES):
        a = analyses[iN]
        F0 = a["F"][:, 0]
        lines.append(f"N={int(n)}, F at the lowest stimulus (r = 1e−4), a check for a self-sustained activity floor:")
        for i, sig in enumerate(SIGMAS):
            lines.append(f"- σ={sig:g}: F={F0[i]:.6g}, F/r={F0[i]/R_VALUES[0]:.6g}")
        sub_max = float(np.max(F0[SIGMAS < 1.0]))
        for i, sig in enumerate(SIGMAS):
            if sig > 1.0 and F0[i] > 10 * max(sub_max, 1e-12):
                lines.append(
                    f"- Floor effect: at N={int(n)}, σ={sig:g}, F(r=1e−4)={F0[i]:.6g} is more than "
                    f"10× the largest subcritical F at the same r ({sub_max:.6g}). "
                    "Consistent with a self-sustained active state."
                )
        total_undef = int(a["undefined"].sum())
        lines.append(
            f"- N={int(n)}, interior points with w undefined (dF/dI ≤ 0 or w ≤ 0): "
            f"{total_undef} of {len(SIGMAS)*10}."
        )
        lines.append(
            f"- N={int(n)}, interior points used for m (F > 0): "
            + ", ".join(f"σ={SIGMAS[i]:g}:{int(a['n_defined_m'][i])}" for i in range(len(SIGMAS)))
            + "."
        )
        lines.append(
            f"- N={int(n)}, interior points used for Fano slope (F > 0 and Var_window > 0): "
            + ", ".join(f"σ={SIGMAS[i]:g}:{int(a['n_defined_fano'][i])}" for i in range(len(SIGMAS)))
            + "."
        )
        for i, sig in enumerate(SIGMAS):
            derivs = a["dF_dI"][i, a["interior"]]
            finite = derivs[np.isfinite(derivs)]
            if finite.size:
                lines.append(
                    f"- N={int(n)}, σ={sig:g}: min dF/dI (interior, finite)={float(np.min(finite)):.6g}, "
                    f"max={float(np.max(finite)):.6g}."
                )
        lines.append("")

    lines.append(
        "- No lock deviations. Graphs were independent per (N, σ, r, trial). "
        "Sample sd and Var_window used ddof=1 over the 160 pooled windows. "
        "OLS used the locked formula. m is the slope of log10(F) vs log10(I) "
        "over the 10 interior points. δ = β + m/2. "
        "The Fano-factor slope is diagnostic only and did not enter the verdict."
    )
    lines.append("")
    lines.append(
        "Raw window-level F_window is in `results.csv`. "
        "Derived m, β, −m/2, δ, Fano slope and tables are in `betas.json`."
    )
    lines.append("")
    (ROOT / "RESULTS.md").write_text("\n".join(lines) + "\n")


def lock_commit():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        return "UNKNOWN"


# ---------------------------------------------------------------------------
# Timing + main
# ---------------------------------------------------------------------------

def time_one_trial(n, sigma, r, seed_ss, label):
    t0 = time.perf_counter()
    rng = np.random.default_rng(seed_ss)
    F_windows = run_trial(int(n), K, sigma, r, rng)
    dt = time.perf_counter() - t0
    Fmean = float(np.mean(F_windows))
    print(f"timing probe ({label}): {dt:.3f} s, mean F_window={Fmean:.6g}", flush=True)
    return dt, Fmean


def n_idx(n):
    return int(np.argmin(np.abs(N_VALUES - n)))


def sig_idx(sigma):
    return int(np.argmin(np.abs(SIGMAS - sigma)))


def r_idx(r):
    return int(np.argmin(np.abs(R_VALUES - r)))


def main():
    estimate_only = "--estimate-only" in sys.argv
    lock_hash = lock_commit()
    print(f"lock commit: {lock_hash}", flush=True)

    master = np.random.SeedSequence(MASTER_SEED)
    n_jobs_per_N = len(SIGMAS) * len(R_VALUES) * N_TRIALS
    n_jobs = len(N_VALUES) * n_jobs_per_N
    # +3 reserved for timing probes only; NEVER used in the sweep.
    children = master.spawn(n_jobs + 3)
    probe_ss_n2000_worst = children[-1]
    probe_ss_n8000_worst = children[-2]
    probe_ss_n8000_mid = children[-3]
    sweep_children = children[:n_jobs]

    print("Running timing probes (not part of the recorded sweep)...", flush=True)
    dt_2000, F_2000 = time_one_trial(2000, 1.1, 0.1, probe_ss_n2000_worst, "N=2000 σ=1.1 r=0.1")
    dt_8000_w, F_8000_w = time_one_trial(8000, 1.1, 0.1, probe_ss_n8000_worst, "N=8000 σ=1.1 r=0.1")
    dt_8000_m, F_8000_m = time_one_trial(8000, 1.0, float(R_VALUES[5]), probe_ss_n8000_mid, "N=8000 σ=1.0 mid-r")

    n_workers = min(7, os.cpu_count() or 1)
    dt_8000 = max(dt_8000_w, dt_8000_m)
    estimate_s = (dt_2000 * n_jobs_per_N + dt_8000 * n_jobs_per_N) / n_workers * 1.15
    timed = {
        "n2000_worst_s": dt_2000,
        "n8000_worst_s": dt_8000_w,
        "n8000_mid_s": dt_8000_m,
        "F_n2000_worst_probe": F_2000,
        "F_n8000_worst_probe": F_8000_w,
        "F_n8000_mid_probe": F_8000_m,
        "estimate_s": estimate_s,
        "n_workers": n_workers,
    }
    print(
        f"estimate: {estimate_s:.0f} s ({estimate_s/60:.1f} min) for {n_jobs} trials "
        f"({n_jobs_per_N} per N) on {n_workers} workers",
        flush=True,
    )
    if estimate_s > RUNTIME_CAP_S:
        print(
            f"STOP: estimated runtime {estimate_s/60:.1f} min exceeds the 25 min cap. "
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
    for n in N_VALUES:
        for sigma in SIGMAS:
            for r in R_VALUES:
                for t in range(N_TRIALS):
                    jobs.append((int(n), float(sigma), float(r), t, sweep_children[idx]))
                    idx += 1
    assert idx == n_jobs

    F_windows = np.full((len(N_VALUES), len(SIGMAS), len(R_VALUES), N_TRIALS, N_WINDOWS), np.nan)

    t0 = time.perf_counter()
    done = 0
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(trial_job, job) for job in jobs]
        for fut in as_completed(futs):
            n, sigma, r, trial, Fw = fut.result()
            F_windows[n_idx(n), sig_idx(sigma), r_idx(r), trial, :] = Fw
            done += 1
            if done % 24 == 0 or done == n_jobs:
                elapsed = time.perf_counter() - t0
                print(
                    f"progress {done}/{n_jobs}  elapsed {elapsed:.1f}s  "
                    f"last mean F={float(np.mean(Fw)):.6g} (N={n}, σ={sigma}, r={r:.3e}, trial={trial})",
                    flush=True,
                )

    elapsed_s = time.perf_counter() - t0
    if np.isnan(F_windows).any():
        raise RuntimeError(f"missing windows: {np.isnan(F_windows).sum()}")

    analyses = []
    per_N = {}
    for iN, n in enumerate(N_VALUES):
        a = analyze_one_N(F_windows[iN])
        analyses.append(a)
        vstr, reasons = verdict_one_N(a["deltas"])
        per_N[int(n)] = {"verdict": vstr, "reasons": reasons}

    ov_str, ov_reasons = overall_verdict(per_N)
    write_outputs(F_windows, analyses, per_N, ov_str, ov_reasons, elapsed_s, n_workers, lock_hash, timed)

    for n in N_VALUES:
        rec = per_N[int(n)]
        a = analyses[n_idx(n)]
        print(f"N={int(n)} m:", {f"{SIGMAS[i]:g}": a["ms"][i] for i in range(len(SIGMAS))}, flush=True)
        print(f"N={int(n)} betas:", {f"{SIGMAS[i]:g}": a["betas"][i] for i in range(len(SIGMAS))}, flush=True)
        print(f"N={int(n)} -m/2:", {f"{SIGMAS[i]:g}": a["minus_m_over_2"][i] for i in range(len(SIGMAS))}, flush=True)
        print(f"N={int(n)} deltas:", {f"{SIGMAS[i]:g}": a["deltas"][i] for i in range(len(SIGMAS))}, flush=True)
        print(f"N={int(n)} Fano slopes:", {f"{SIGMAS[i]:g}": a["fano_slopes"][i] for i in range(len(SIGMAS))}, flush=True)
        print(f"N={int(n)} verdict:", rec["verdict"], rec["reasons"], flush=True)
    print("overall verdict:", ov_str, ov_reasons, flush=True)
    print(f"wrote results.csv, betas.json, RESULTS.md in {elapsed_s:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
