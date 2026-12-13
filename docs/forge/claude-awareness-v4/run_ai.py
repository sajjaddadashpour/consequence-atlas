"""Part A of claude-awareness-v4: character models across eras, fixed estimator, transformer on its cache.

python3 docs/forge/claude-awareness-v4/run_ai.py  -> v4_ai_models.csv
"""
from __future__ import annotations

import ast
import csv
import hashlib
import math
import os
import re
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measures as M  # noqa: E402

torch.set_num_threads(2)
CHARS = "abcdefghijklmnopqrstuvwxyz0123456789 .,;:'()-"
V, H, EMB, WIN, CTX = len(CHARS), 64, 16, 8, 32
STEPS_TRAIN, LR, BATCH, SEQ = 1500, 3e-3, 32, 64
GEN, TRIALS, TSTEPS, KICK_UNITS = 5000, 100, 60, 16
YEARS = {"mlp": 2003, "rnn": 1990, "lstm": 1997, "tf": 2017}


# Corpus pin (Board 0009 round 2): the corpus is every docstring in the host's Python 3.13 standard
# library, so it depends on the exact Python build. The committed run used Debian/Ubuntu python3.13
# 3.13.18 at /usr/lib/python3.13: 1,438,816 characters, sha256 of the ASCII text below. Another build
# gives a different corpus (a 0.36% shorter one flipped W7 in the Physicist's rerun), so run_ai.py
# stops on a mismatch unless AW4_ALLOW_OTHER_CORPUS=1 is set. AW4_CORPUS_ROOT points at another copy
# of that same Lib directory.
CORPUS_ROOT = os.environ.get("AW4_CORPUS_ROOT", "/usr/lib/python3.13")
CORPUS_LEN = 1_438_816
CORPUS_SHA256 = "5112b9c13323c36de57ffeec14c95df3ea2f1e27e5b7ec6206aa9cec6a4db294"


def corpus_text(root: Path) -> str:
    docs = []
    for p in sorted(root.rglob("*.py")):
        if any(part in {"site-packages", "dist-packages", "test", "tests", "idlelib"} for part in p.parts):
            continue
        try:
            tree = ast.parse(p.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError, ValueError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                d = ast.get_docstring(node)
                if d:
                    docs.append(d)
    text = " ".join(docs).lower()
    return re.sub(r"[^a-z0-9 .,;:'()\-]", " ", text)


def check_corpus(text: str) -> str:
    """Return the sha256 of the corpus text; raise if it is not the pinned corpus (unless allowed)."""
    digest = hashlib.sha256(text.encode("ascii")).hexdigest()
    if (len(text), digest) != (CORPUS_LEN, CORPUS_SHA256) and os.environ.get("AW4_ALLOW_OTHER_CORPUS") != "1":
        raise SystemExit(f"corpus differs from the pinned one: {len(text)} chars, sha256 {digest} "
                         f"(pinned {CORPUS_LEN}, {CORPUS_SHA256}); set AW4_ALLOW_OTHER_CORPUS=1 to run anyway")
    return digest


def corpus() -> np.ndarray:
    text = corpus_text(Path(CORPUS_ROOT))
    print(f"corpus: {len(text)} chars, sha256 {check_corpus(text)}", flush=True)
    lut = {c: i for i, c in enumerate(CHARS)}
    return np.array([lut[c] for c in text], dtype=np.int64)


# ---- models ---------------------------------------------------------------------------------------
class MLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb = nn.Embedding(V, EMB)
        self.hid = nn.Linear(WIN * EMB, H)
        self.out = nn.Linear(H, V)

    def hidden(self, win):  # win (B, WIN)
        return torch.tanh(self.hid(self.emb(win).flatten(1)))


class RNN(nn.Module):
    def __init__(self, lstm=False):
        super().__init__()
        self.lstm = lstm
        self.emb = nn.Embedding(V, EMB)
        self.cell = nn.LSTMCell(EMB, H) if lstm else nn.RNNCell(EMB, H)
        self.out = nn.Linear(H, V)

    def step(self, tok, state):  # returns (h, state)
        e = self.emb(tok)
        if self.lstm:
            h, c = self.cell(e, state)
            return h, (h, c)
        h = self.cell(e, state)
        return h, h

    def zero(self, b):
        z = torch.zeros(b, H)
        return (z, z.clone()) if self.lstm else z


class Attn(nn.Module):
    def __init__(self):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(H), nn.LayerNorm(H)
        self.q, self.k, self.v, self.o = (nn.Linear(H, H) for _ in range(4))
        self.mlp = nn.Sequential(nn.Linear(H, 4 * H), nn.GELU(), nn.Linear(4 * H, H))

    def forward(self, x):  # x (B, L, H); returns (x, k, v)
        B, L, _ = x.shape
        a = self.ln1(x)
        q, k, v = self.q(a), self.k(a), self.v(a)
        sh = lambda t: t.view(B, L, 4, H // 4).transpose(1, 2)  # noqa: E731
        y = F.scaled_dot_product_attention(sh(q), sh(k), sh(v), is_causal=True)
        x = x + self.o(y.transpose(1, 2).reshape(B, L, H))
        x = x + self.mlp(self.ln2(x))
        return x, k, v


class TF(nn.Module):
    def __init__(self):
        super().__init__()
        self.tok, self.pos = nn.Embedding(V, H), nn.Embedding(CTX, H)
        self.b1, self.b2 = Attn(), Attn()
        self.lnf, self.out = nn.LayerNorm(H), nn.Linear(H, V)

    def run(self, toks, kick=None):
        """toks (B, L <= CTX). kick (B, L, H) added to the layer-1 output, or None.
        Returns logits at the newest position, the stream (B, H) and the cache (B, 4, L, H)."""
        L = toks.shape[1]
        x = self.tok(toks) + self.pos(torch.arange(L))
        x, k1, v1 = self.b1(x)
        if kick is not None:
            x = x + kick
        x, k2, v2 = self.b2(x)
        stream = x[:, -1]
        return self.out(self.lnf(stream)), stream, torch.stack([k1, v1, k2, v2], 1)

    def logits_all(self, toks):
        L = toks.shape[1]
        x = self.tok(toks) + self.pos(torch.arange(L))
        x = self.b2(self.b1(x)[0])[0]
        return self.out(self.lnf(x))


def make(kind):
    torch.manual_seed(0)
    return {"mlp": MLP, "rnn": RNN, "lstm": lambda: RNN(True), "tf": TF}[kind]()


def train(model, kind, data):
    gen = torch.Generator().manual_seed(1)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    d = torch.from_numpy(data)
    seq = CTX if kind == "tf" else SEQ
    loss = None
    for _ in range(STEPS_TRAIN):
        idx = torch.randint(WIN, len(d) - seq - 1, (BATCH,), generator=gen)
        if kind == "mlp":
            pos = idx[:, None] + torch.arange(seq)[None]  # targets at pos, window before it
            win = torch.stack([d[pos - WIN + j] for j in range(WIN)], -1)  # (B, seq, WIN)
            logits = model.out(model.hidden(win.reshape(-1, WIN)))
            loss = F.cross_entropy(logits, d[pos].reshape(-1))
        elif kind == "tf":
            x = torch.stack([d[i:i + seq] for i in idx])
            y = torch.stack([d[i + 1:i + seq + 1] for i in idx])
            loss = F.cross_entropy(model.logits_all(x).reshape(-1, V), y.reshape(-1))
        else:
            x = torch.stack([d[i:i + seq] for i in idx])
            y = torch.stack([d[i + 1:i + seq + 1] for i in idx])
            st, outs = model.zero(BATCH), []
            for t in range(seq):
                h, st = model.step(x[:, t], st)
                outs.append(model.out(h))
            loss = F.cross_entropy(torch.stack(outs, 1).reshape(-1, V), y.reshape(-1))
        opt.zero_grad()
        loss.backward()
        opt.step()
    return loss.item()


def sample(logits, u):
    cdf = torch.cumsum(F.softmax(logits, -1), -1)
    return torch.searchsorted(cdf, u[:, None]).squeeze(1).clamp_max(V - 1)


def cache_vec(cache, n_tok=None):
    """cache (B, 4, L, H) -> (B, 4*CTX*H) ordered by age, newest first, zeros where unfilled."""
    B, _, L, _ = cache.shape
    out = torch.zeros(B, 4, CTX, H)
    out[:, :, :L] = cache.flip(2)
    return out.reshape(B, -1)


class Runner:
    """Advances B parallel copies of a model by one closed-loop step, sharing nothing but the uniforms."""

    def __init__(self, model, kind, toks, state=None):
        self.m, self.kind = model, kind
        self.toks = toks  # (B, n) history of tokens (all; the window is the tail)
        self.state = state
        self.kick_vec, self.kick_abs = None, None  # transformer kick (B, H) and its absolute index

    def step(self, u, kick_now=None):
        """kick_now (B, H) adds to the measured hidden at this step (MLP/RNN/LSTM); for the transformer
        it is added to the layer-1 output at the newest position for as long as that position stays in
        context. Returns the measured arrays."""
        m, B = self.m, self.toks.shape[0]
        out = {}
        if self.kind == "mlp":
            h = m.hidden(self.toks[:, -WIN:])
            if kick_now is not None:
                h = h + kick_now
            logits, out["x"] = m.out(h), h
        elif self.kind in ("rnn", "lstm"):
            h, st = m.step(self.toks[:, -1], self.state)
            if kick_now is not None:
                h = h + kick_now
                st = (h, st[1]) if self.kind == "lstm" else h
            self.state = st
            logits, out["x"] = m.out(h), h
        else:
            n = self.toks.shape[1]
            win = self.toks[:, -CTX:]
            L, start = win.shape[1], n - win.shape[1]
            if kick_now is not None:
                self.kick_vec, self.kick_abs = kick_now, n - 1
            kick = None
            if self.kick_vec is not None and start <= self.kick_abs < n:
                kick = torch.zeros(B, L, H)
                kick[:, self.kick_abs - start] = self.kick_vec
            logits, stream, cache = m.run(win, kick)
            out["x"], out["stream"] = cache_vec(cache, L), stream
        tok = sample(logits, u)
        self.toks = torch.cat([self.toks, tok[:, None]], 1)
        return out


@torch.no_grad()
def layer1_newest(model, toks):
    L = toks.shape[1]
    x = model.tok(toks) + model.pos(torch.arange(L))
    return model.b1(x)[0][:, -1]


@torch.no_grad()
def measure(model, kind, seed=0):
    model.eval()
    gen = torch.Generator().manual_seed(seed)
    us = torch.rand(GEN, generator=gen)
    space = CHARS.index(" ")
    # one space character to start; the MLP sees it padded to its 8-character window with spaces
    n0 = WIN if kind == "mlp" else 1
    r = Runner(model, kind, torch.full((1, n0), space, dtype=torch.long),
               state=model.zero(1) if kind in ("rnn", "lstm") else None)
    xs, streams, l1s, snaps = [], [], [], {}
    starts = np.linspace(500, GEN - TSTEPS - 1, TRIALS).astype(int)
    start_set = set(starts.tolist())
    for t in range(GEN):
        if t in start_set:
            snaps[t] = (r.toks[:, -CTX:].clone(), None if r.state is None else
                        tuple(s.clone() for s in r.state) if isinstance(r.state, tuple) else r.state.clone())
        if kind == "tf":
            l1s.append(layer1_newest(model, r.toks[:, -CTX:])[0].numpy())
        o = r.step(us[t:t + 1])
        xs.append(o["x"][0].numpy())
        if kind == "tf":
            streams.append(o["stream"][0].numpy())
    xs = np.array(xs)
    res = {}
    it = M.intent(xs, 16, 5, seed=seed)
    res.update(it)
    kick_src = np.array(l1s) if kind == "tf" else xs
    sd = torch.from_numpy(kick_src[:, :KICK_UNITS].std(axis=0)).float()
    kvec = torch.zeros(H)
    kvec[:KICK_UNITS] = sd
    # paired trials, batched: copies 0..T-1 unkicked, T..2T-1 kicked
    toks = torch.cat([snaps[s][0] for s in starts] * 2, 0)
    state = None
    if kind in ("rnn", "lstm"):
        if kind == "lstm":
            hs = torch.cat([snaps[s][1][0] for s in starts] * 2, 0)
            cs = torch.cat([snaps[s][1][1] for s in starts] * 2, 0)
            state = (hs, cs)
        else:
            state = torch.cat([snaps[s][1] for s in starts] * 2, 0)
    tr = Runner(model, kind, toks, state=state)
    ug = torch.Generator().manual_seed(seed + 1)
    diffs, sdiffs = [], []
    for s in range(TSTEPS):
        u = torch.rand(TRIALS, generator=ug).repeat(2)
        kick_now = None
        if s == 0:
            kick_now = torch.zeros(2 * TRIALS, H)
            kick_now[TRIALS:] = kvec  # only the second half is kicked
        o = tr.step(u, kick_now)
        x = o["x"].numpy()
        diffs.append(x[TRIALS:] - x[:TRIALS])
        if kind == "tf":
            st = o["stream"].numpy()
            sdiffs.append(st[TRIALS:] - st[:TRIALS])
    diff = np.stack(diffs, 1)
    pot = M.potential_from_sig(M.significant(diff), M.subset_512(diff.shape[2]))
    res.update(pot)
    res["A"] = pot["P2"] * it["I"]
    res["theta_unit"] = M.theta_deg(pot["P2"], it["I"])
    res["units"] = int(xs.shape[1])
    if kind == "tf":
        sit = M.intent(np.array(streams), 16, 5, seed=seed)
        spot = M.potential_from_sig(M.significant(np.stack(sdiffs, 1)))
        res.update({"stream_I": sit["I"], "stream_I_raw": sit["I_raw"], "stream_floor": sit["floor"],
                    "stream_P2": spot["P2"], "stream_S": spot["S"], "stream_A": spot["P2"] * sit["I"]})
    alphabet = np.array(list(CHARS))
    res["sample"] = "".join(alphabet[r.toks[0, n0:n0 + 120].numpy()])
    return res


def main():
    data = corpus()
    print("corpus chars", len(data), flush=True)
    rows = []
    for kind in ["mlp", "rnn", "lstm", "tf"]:
        for state in ["untrained", "trained"]:
            model = make(kind)
            loss = train(model, kind, data) if state == "trained" else None
            r = measure(model, kind)
            row = {"model": kind, "year": YEARS[kind], "state": state, "loss": loss, **r}
            rows.append(row)
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items() if k != "sample"},
                  flush=True)
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with (HERE / "v4_ai_models.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=keys)
        wr.writeheader()
        wr.writerows(rows)


if __name__ == "__main__":
    main()
