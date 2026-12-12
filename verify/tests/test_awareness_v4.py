"""Tests for the claude-awareness-v4 measures and verdict file (Board item 0009, pass 1).

Numpy only: the simulations themselves are not rerun here (run_brain.py, run_ai.py need minutes and torch).
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

DIR = Path(__file__).resolve().parents[2] / "docs" / "forge" / "claude-awareness-v4"


def _load(name):
    sys.path.insert(0, str(DIR))
    try:
        spec = importlib.util.spec_from_file_location(f"aw4_{name}", DIR / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(DIR))


M = _load("measures")


def _ar1(A, T=40000, seed=0):
    rng = np.random.default_rng(seed)
    x, out = np.zeros(A.shape[0]), np.empty((T, A.shape[0]))
    for t in range(T):
        x = A @ x + rng.standard_normal(A.shape[0])
        out[t] = x
    return out


def _exact_kl(A):
    """Exact forward/reverse KL per step for x' = A x + e, e ~ N(0, I), at stationarity."""
    n = A.shape[0]
    C0 = np.linalg.solve(np.eye(n * n) - np.kron(A, A), np.eye(n).ravel()).reshape(n, n)
    C1 = A @ C0  # cov(x_{t+1}, x_t)
    sf = np.block([[C0, C1.T], [C1, C0]])
    sr = np.block([[C0, C1], [C1.T, C0]])
    return 0.5 * (np.trace(np.linalg.solve(sr, sf)) - 2 * n)


def test_lz76_known_value():
    # Kaspar & Schuster (1987) example: 0 | 001 | 10 | 100 | 1000 | 101 -> 6 phrases
    assert M.lz76([int(c) for c in "0001101001000101"]) == 6
    assert M.lz76([0] * 50) == 2
    assert M.lz76([]) == 0


def test_reversible_process_has_no_intent():
    x = _ar1(np.diag([0.2, 0.5, 0.8, 0.9]))
    assert M.intent(x)["I"] < 0.01


def test_rotation_matches_exact_kl():
    th = 0.4
    A = 0.9 * np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    est = M.intent_raw(_ar1(A), k=2)
    assert est == pytest.approx(_exact_kl(A), rel=0.05)


def test_fixed_estimator_never_negative_on_near_deterministic_cycle():
    # the case that broke the old estimator (claude-intent-origins-v1): a nearly noiseless oscillation
    t = np.arange(20000) * 0.05
    rng = np.random.default_rng(3)
    x = np.c_[np.cos(t), np.sin(t), np.cos(2 * t)] + 1e-4 * rng.standard_normal((len(t), 3))
    assert M.intent_raw(x) >= 0


def test_wide_projection_matches_tall():
    rng = np.random.default_rng(1)
    base = _ar1(np.array([[0.5, -0.4], [0.4, 0.5]]), T=300)
    x = base @ rng.standard_normal((2, 600))  # 300 samples, 600 units: the Gram-matrix path
    tall = M.kl_pairs(M.project(x[:, :250], 2))
    wide = M.kl_pairs(M.project(x, 2))
    assert tall == pytest.approx(wide, rel=1e-6)


def test_theta_unit_scale():
    assert M.theta_deg(1.0, M.UNIT_SCALE) == pytest.approx(45.0)
    assert M.theta_deg(0.5, 0.0) == 0.0
    assert M.UNIT_SCALE == pytest.approx(16 * math.log(2))


def test_potential_edges():
    sig = np.zeros((60, 64), dtype=bool)
    assert M.potential_from_sig(sig)["P2"] == 0.0
    sig[5:9, 3] = True
    out = M.potential_from_sig(sig)
    assert out["S"] == pytest.approx(1 / 64)
    assert out["P"] > 0
    assert M.subset_512(64) is None
    sub = M.subset_512(8192)
    assert len(sub) == 512 and len(set(sub.tolist())) == 512


def test_significance_rule():
    d = np.zeros((100, 2, 3))
    d[:, 0, 0] = 0.5 + 0.01 * np.random.default_rng(0).standard_normal(100)
    d[:, 1, 1] = 0.005  # below the 0.01 floor
    sig = M.significant(d)
    assert sig[0, 0] and not sig[1, 1] and sig.sum() == 1


def test_spearman():
    assert M.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert M.spearman([4, 3, 2, 1], [10, 20, 30, 40]) == pytest.approx(-1.0)


def test_verdict_file_reproduces_from_outputs():
    A = _load("analyze")
    saved = json.loads((DIR / "v4_verdicts.json").read_text())
    assert saved["brain"] == json.loads(json.dumps(A.brain(DIR / "v4_brain_by_seed.csv")))
    assert saved["ai"] == json.loads(json.dumps(A.ai(DIR / "v4_ai_models.csv")))
