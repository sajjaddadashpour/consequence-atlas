"""Part B of claude-awareness-v4: brain-like rate model, seeds 40-49 (see LOCK.md).

python3 docs/forge/claude-awareness-v4/run_brain.py  -> v4_brain_by_seed.csv
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measures as M  # noqa: E402

N, MOD = 64, 16
SIGMA, TAU_U = 0.3, 25.0
T, BURN = 20000, 1000
TRIALS, STEPS = 200, 60
SEEDS = range(40, 50)
CONDS = ["awake", "nrem_anaesthesia", "seizure", "coma", "cerebellum", "feedforward"]


def modular_w(rng):
    mod = np.arange(N) // MOD
    same = mod[:, None] == mod[None, :]
    mask = np.where(same, rng.random((N, N)) < 0.3, rng.random((N, N)) < 0.05)
    np.fill_diagonal(mask, False)
    w = rng.standard_normal((N, N)) * mask
    return w / np.max(np.abs(np.linalg.eigvals(w)))


def condition(name, w_awake, rng):
    """Returns (W, g, c, b)."""
    if name == "awake":
        return w_awake, 0.95, 0.0, 0.0
    if name == "nrem_anaesthesia":
        return w_awake, 0.95, 2.0, 2.0
    if name == "seizure":
        return w_awake, 0.95, 4.0, 3.0
    if name == "coma":
        return w_awake, 0.2, 0.0, 0.0
    if name == "cerebellum":
        w = np.zeros((N, N))
        for ch in range(8):
            for j in range(1, 8):
                w[ch * 8 + j, ch * 8 + j - 1] = 0.95
        return w, 1.0, 0.0, 0.0
    if name == "feedforward":
        w = np.tril(rng.standard_normal((N, N)), -1)
        target = np.linalg.norm(w_awake, axis=1).mean()
        w *= target / np.linalg.norm(w, axis=1).mean()
        return w, 0.95, 0.0, 0.0
    raise ValueError(name)


def step(x, u, W, g, c, b, noise):
    """x, u: (..., N). Returns new (x, u)."""
    drive = g * x @ W.T + c * x.mean(axis=-1, keepdims=True) - b * u
    x_new = np.tanh(drive) + SIGMA * noise
    u_new = u + (x - u) / TAU_U
    return x_new, u_new


def run_condition(seed, ci, name):
    rng_w = np.random.default_rng(seed)
    w_awake = modular_w(rng_w)
    W, g, c, b = condition(name, w_awake, rng_w)
    rng = np.random.default_rng(seed * 100 + ci)
    x, u = np.zeros(N), np.zeros(N)
    xs, us = np.empty((T, N)), np.empty((T, N))
    for t in range(BURN + T):
        x, u = step(x, u, W, g, c, b, rng.standard_normal(N))
        if t >= BURN:
            xs[t - BURN], us[t - BURN] = x, u
    it = M.intent(xs, 16, 5, seed=seed)
    sd = xs.std(axis=0)
    starts = np.linspace(500, T - 1, TRIALS).astype(int)
    xa, ua = xs[starts].copy(), us[starts].copy()
    xb, ub = xa.copy(), ua.copy()
    xb[:, :MOD] += sd[:MOD]
    diff = np.empty((TRIALS, STEPS, N))
    for s in range(STEPS):
        nz = rng.standard_normal((TRIALS, N))
        xa, ua = step(xa, ua, W, g, c, b, nz)
        xb, ub = step(xb, ub, W, g, c, b, nz)
        diff[:, s] = xb - xa
    pot = M.potential_from_sig(M.significant(diff))
    corr = np.corrcoef(xs.T)
    off = corr[~np.eye(N, dtype=bool)]
    return {"seed": seed, "cond": name, **it, **pot, "A": pot["P2"] * it["I"],
            "theta_unit": M.theta_deg(pot["P2"], it["I"]),
            "mean_abs_corr": float(np.nanmean(np.abs(off))), "mean_corr": float(np.nanmean(off))}


def main():
    rows = []
    for seed in SEEDS:
        for ci, name in enumerate(CONDS):
            r = run_condition(seed, ci, name)
            rows.append(r)
            print(f"{seed} {name:17s} I={r['I']:.3f} P2={r['P2']:.3f} A={r['A']:.3f} th={r['theta_unit']:.1f}",
                  flush=True)
    out = HERE / "v4_brain_by_seed.csv"
    with out.open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)


if __name__ == "__main__":
    main()
