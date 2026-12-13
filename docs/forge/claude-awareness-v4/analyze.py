"""Verdict values for claude-awareness-v4 from the committed outputs (see LOCK.md).

python3 docs/forge/claude-awareness-v4/analyze.py  -> v4_verdicts.json
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measures as M  # noqa: E402

CONDS = ["awake", "nrem_anaesthesia", "seizure", "coma", "cerebellum", "feedforward"]
GRID = np.logspace(-2, 3, 101)  # r, nats/step; spacing 0.05 decade


def brain(path: Path) -> dict:
    by: dict = {}
    for r in csv.DictReader(path.open()):
        by.setdefault(int(r["seed"]), {})[r["cond"]] = {k: float(r[k]) for k in ("I", "P2", "A")}
    seeds = sorted(by)
    w1 = sum(all(by[s]["awake"]["A"] > by[s][c]["A"] for c in CONDS[1:]) for s in seeds)
    w2 = sum(all(by[s][c]["I"] < by[s]["awake"]["I"] for c in ("nrem_anaesthesia", "seizure", "coma"))
             for s in seeds)

    def seed_mean_theta(scale):
        return {c: float(np.mean([M.theta_deg(by[s][c]["P2"], by[s][c]["I"], scale) for s in seeds]))
                for c in CONDS}

    th = seed_mean_theta(M.UNIT_SCALE)
    nearest = min(CONDS, key=lambda c: abs(th[c] - 45))
    wins = []
    for r in GRID:
        t = seed_mean_theta(r)
        wins.append(min(CONDS, key=lambda c: abs(t[c] - 45)) == "awake")
    window = [float(r) for r, w in zip(GRID, wins) if w]
    means = {c: {k: float(np.mean([by[s][c][k] for s in seeds])) for k in ("I", "P2", "A")} for c in CONDS}
    return {"W1_seeds": w1, "W2_seeds": w2, "theta_unit_seed_mean": th, "W3_nearest_45": nearest,
            "W3": nearest == "awake", "W4_decades": round(0.05 * sum(wins), 10),
            "W4_awake_window_r": [min(window), max(window)] if window else None, "means": means}


def ai(path: Path) -> dict:
    rows = {(r["model"], r["state"]): r for r in csv.DictReader(path.open())}
    f = lambda m, s, k: float(rows[(m, s)][k])  # noqa: E731
    kinds = ["mlp", "rnn", "lstm", "tf"]
    raised = sum(f(k, "trained", "A") > f(k, "untrained", "A") for k in kinds)
    w6 = (f("tf", "trained", "I") > 2 * f("tf", "trained", "stream_I")
          and f("tf", "trained", "I") > f("tf", "untrained", "I"))
    w7 = f("rnn", "trained", "I") > f("mlp", "trained", "I") and f("lstm", "trained", "I") > f("mlp", "trained", "I")
    years = [int(rows[(k, "trained")]["year"]) for k in kinds]
    rho = M.spearman([f(k, "trained", "A") for k in kinds], years)
    neg = [f"{k}/{s}" for (k, s), r in rows.items() for col in ("I_raw", "stream_I_raw")
           if r.get(col) not in (None, "") and float(r[col]) < 0]
    return {"W5_count": raised, "W6": bool(w6),
            "W6_parts": {"cache_I_trained": f("tf", "trained", "I"),
                         "stream_I_trained": f("tf", "trained", "stream_I"),
                         "cache_I_untrained": f("tf", "untrained", "I")},
            "W7": bool(w7), "W8_rho": rho, "W9_theta_unit": {k: f(k, "trained", "theta_unit") for k in kinds},
            "negative_raw_kl": neg}


def main():
    out = {"brain": brain(HERE / "v4_brain_by_seed.csv")}
    ai_csv = HERE / "v4_ai_models.csv"
    if ai_csv.exists():
        out["ai"] = ai(ai_csv)
    (HERE / "v4_verdicts.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
