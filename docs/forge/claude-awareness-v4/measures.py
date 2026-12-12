"""Measures for claude-awareness-v4 (see LOCK.md): intent I, potential P2, awareness A, PRR angle.

Pure numpy. Imported by run_brain.py, run_ai.py and verify/tests/test_awareness_v4.py.
"""
from __future__ import annotations

import math

import numpy as np

UNIT_SCALE = 16 * math.log(2)  # nats per step: one bit per measured dimension (k = 16)


def project(x: np.ndarray, k: int = 16) -> np.ndarray:
    """Centre x (T, n) and project on its top k = min(k, rank) principal components."""
    x = np.asarray(x, dtype=float)
    x = x - x.mean(axis=0)
    if x.shape[1] > x.shape[0]:  # wide data: eigen-decompose the T x T Gram matrix instead
        g = x @ x.T
        vals, vecs = np.linalg.eigh(g)
        order = np.argsort(vals)[::-1]
        vals, vecs = vals[order], vecs[:, order]
        keep = vals > max(vals[0], 0) * 1e-12 if vals[0] > 0 else np.zeros_like(vals, dtype=bool)
        k = min(k, int(keep.sum()))
        return vecs[:, :k] * np.sqrt(vals[:k])
    _, s, vt = np.linalg.svd(x, full_matrices=False)
    keep = s > s[0] * 1e-10 if s.size and s[0] > 0 else np.zeros_like(s, dtype=bool)
    k = min(k, int(keep.sum()))
    return x @ vt[:k].T


def kl_pairs(y: np.ndarray) -> float:
    """Gaussian KL (nats/step) between forward and time-reversed pair distributions of y (T, k).

    Fixed estimator: Sf is the covariance of stacked pairs (PSD by construction), Sr the same with
    the blocks swapped, so the log-determinants cancel."""
    k = y.shape[1]
    if k == 0:
        return 0.0
    z = np.concatenate([y[:-1], y[1:]], axis=1)
    sf = np.cov(z, rowvar=False).reshape(2 * k, 2 * k)
    perm = np.r_[np.arange(k, 2 * k), np.arange(k)]
    sr = sf[np.ix_(perm, perm)]
    return float(0.5 * (np.trace(np.linalg.solve(sr, sf)) - 2 * k))


def intent_raw(x: np.ndarray, k: int = 16) -> float:
    return kl_pairs(project(x, k))


def intent(x: np.ndarray, k: int = 16, shuffles: int = 5, seed: int = 0) -> dict:
    """I = max(0, I_raw - mean I_raw of time-shuffled copies). Shuffling rows leaves the principal
    components unchanged, so the projection is computed once."""
    rng = np.random.default_rng(seed)
    y = project(x, k)
    raw = kl_pairs(y)
    floor = float(np.mean([kl_pairs(y[rng.permutation(len(y))]) for _ in range(shuffles)]))
    return {"I": max(0.0, raw - floor), "I_raw": raw, "floor": floor}


def lz76(bits) -> int:
    """Lempel-Ziv (1976) complexity: number of phrases (Kaspar & Schuster 1987 algorithm)."""
    s = bits if isinstance(bits, (bytes, bytearray)) else bytes(np.asarray(bits, dtype=np.uint8))
    n = len(s)
    if n == 0:
        return 0
    if n == 1:
        return 1
    c, l, i, k, k_max = 1, 1, 0, 1, 1
    while True:
        if s[i + k - 1] == s[l + k - 1]:
            k += 1
            if l + k > n:
                c += 1
                break
        else:
            if k > k_max:
                k_max = k
            i += 1
            if i == l:
                c += 1
                l += k_max
                if l + 1 > n:
                    break
                i, k, k_max = 0, 1, 1
            else:
                k = 1
    return c


def binary_entropy(p: float) -> float:
    if p <= 0 or p >= 1:
        return 0.0
    return -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def significant(diff: np.ndarray) -> np.ndarray:
    """diff: (trials, steps, units) kicked minus unkicked. Returns boolean (steps, units)."""
    m = diff.mean(axis=0)
    se = diff.std(axis=0, ddof=1) / math.sqrt(diff.shape[0])
    return (np.abs(m) > 3 * se) & (np.abs(m) > 0.01)


def potential_from_sig(sig: np.ndarray, subset: np.ndarray | None = None) -> dict:
    """sig: boolean (steps, units). P on `subset` units if given (time-major), S on all units."""
    s_frac = float(sig.any(axis=0).mean())
    m = sig if subset is None else sig[:, subset]
    flat = m.reshape(-1).astype(np.uint8)  # time-major: row t holds all units at step t
    L = flat.size
    p = float(flat.mean()) if L else 0.0
    h = binary_entropy(p)
    P = 0.0 if h == 0 else lz76(flat) * math.log2(L) / (L * h)
    return {"P": P, "S": s_frac, "P2": P * s_frac, "p_ones": p}


def subset_512(n_units: int) -> np.ndarray | None:
    if n_units <= 512:
        return None
    return np.sort(np.random.default_rng(0).choice(n_units, 512, replace=False))


def theta_deg(P2: float, I: float, scale: float = UNIT_SCALE) -> float:
    return math.degrees(math.atan2(I / scale, P2))


def spearman(a, b) -> float:
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    ra -= ra.mean()
    rb -= rb.mean()
    return float((ra * rb).sum() / math.sqrt((ra ** 2).sum() * (rb ** 2).sum()))
