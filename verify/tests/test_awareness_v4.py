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


# ---- round 2 (Board 0009): pins asked for by the Physicist's mutants ---------------------------------

def test_potential_exact_value_pins_log2_normalisation():
    # units 1 and 3 on at both steps -> time-major bits 01010101: L = 8, p = 1/2, h = 1 bit,
    # LZ76 phrases 0 | 1 | 010101 = 3, so P = 3 * log2(8) / (8 * 1) = 1.125 and S = 2/4
    sig = np.zeros((2, 4), dtype=bool)
    sig[:, [1, 3]] = True
    out = M.potential_from_sig(sig)
    assert M.lz76([0, 1, 0, 1, 0, 1, 0, 1]) == 3
    assert out["P"] == pytest.approx(1.125)
    assert out["S"] == pytest.approx(0.5)
    assert out["P2"] == pytest.approx(0.5625)


def test_significance_needs_three_standard_errors():
    d = np.zeros((4, 1, 2))
    d[:, 0, 0] = [0.1, 0.1, 0.3, 0.3]  # mean 0.2, se 0.0577: 3.46 se -> significant
    d[:, 0, 1] = [0.0, 0.0, 0.3, 0.3]  # mean 0.15, se 0.0866: 1.73 se -> not significant (1 se would pass)
    sig = M.significant(d)
    assert sig[0, 0] and not sig[0, 1]


def test_shuffle_floor_is_subtracted():
    x = np.random.default_rng(5).standard_normal((400, 16))  # white noise: raw KL is finite-sample bias only
    out = M.intent(x)
    assert out["floor"] > 0
    assert out["I"] == pytest.approx(max(0.0, out["I_raw"] - out["floor"]))
    assert out["I"] < out["I_raw"]


def _ai_rows(tf_trained_I, tf_stream_I, tf_untrained_I):
    rows = []
    for kind, year in (("mlp", 2003), ("rnn", 1990), ("lstm", 1997), ("tf", 2017)):
        for state in ("untrained", "trained"):
            I = {"untrained": 1.0, "trained": 2.0}[state]
            if kind == "tf":
                I = tf_trained_I if state == "trained" else tf_untrained_I
            rows.append({"model": kind, "year": year, "state": state, "I": I, "A": I, "I_raw": I,
                         "stream_I": tf_stream_I if kind == "tf" else "", "stream_I_raw": "",
                         "theta_unit": 45.0})
    return rows


def test_w6_needs_the_untrained_clause(tmp_path):
    import csv
    A = _load("analyze")
    path = tmp_path / "ai.csv"
    for trained, untrained, expect in ((100.0, 50.0, True), (100.0, 150.0, False)):
        rows = _ai_rows(trained, 10.0, untrained)  # trained > 2 x stream in both cases
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        assert A.ai(path)["W6"] is expect


def test_corpus_pin_rejects_another_corpus(monkeypatch):
    src = (DIR / "run_ai.py").read_text()
    import ast as _ast, hashlib, os, re
    ns = {"ast": _ast, "re": re, "Path": Path, "os": os, "hashlib": hashlib}
    exec(src[src.index("CORPUS_ROOT ="):src.index("def corpus() ->")], ns)  # torch-free slice
    assert ns["CORPUS_LEN"] == 1_438_816 and len(ns["CORPUS_SHA256"]) == 64
    monkeypatch.delenv("AW4_ALLOW_OTHER_CORPUS", raising=False)
    with pytest.raises(SystemExit):
        ns["check_corpus"]("not the corpus")
    monkeypatch.setenv("AW4_ALLOW_OTHER_CORPUS", "1")
    assert ns["check_corpus"]("abc") == hashlib.sha256(b"abc").hexdigest()
