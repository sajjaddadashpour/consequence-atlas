"""Descriptive median [IQR] across seeds for each verdict quantity (no verdict logic). Written after scoring."""
import json
import numpy as np
from scipy.stats import spearmanr
import engine as E
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('analyze.py').read().split("# verdicts")[0])  # reuse the scored-set definitions exactly
def mi(v):
    v = [x for x in v if x is not None]
    if not v: return 'n/a', True
    m, a, b = np.median(v), np.percentile(v, 25), np.percentile(v, 75)
    return f"{m:.3f} [{a:.3f}–{b:.3f}] (n={len(v)})", (a - 1e-12 <= m <= b + 1e-12)
lines = []; allok = True
def seedshare(rs, solved=False):
    out = []
    for s in seeds_done:
        x = [r for r in rs if r['seed'] == s]
        if x:
            u = sum(1 for r in x if not r['dstar_solved']) / len(x)
            out.append(1 - u if solved else u)
    return out
b = lambda k: [r for r in scored if binof(r['tw']) == k]
t, ok = mi(seedshare(b(0), solved=True)); allok &= ok; lines.append(f"M1 per-seed D*-solved share in B1: {t}")
for k, (nm, lo, hi) in enumerate(BINS):
    t, ok = mi(seedshare(b(k))); allok &= ok; lines.append(f"M2 per-seed unsolved share {nm}: {t}")
rhos = []
for s in seeds_done:
    sh = [(k, np.mean([0 if r['dstar_solved'] else 1 for r in b(k) if r['seed'] == s])) for k in range(6) if any(r['seed'] == s for r in b(k))]
    if len(sh) >= 3 and len(set(x[1] for x in sh)) > 1:
        rhos.append(spearmanr([x[0] for x in sh], [x[1] for x in sh]).correlation)
    elif len(sh) >= 3: rhos.append(0.0)
t, ok = mi(rhos); allok &= ok; lines.append(f"M2 per-seed Spearman(bin, unsolved share): {t}")
for k, (nm, lo, hi) in enumerate(BINS):
    t, ok = mi([r['exact_time'] for r in b(k)]); allok &= ok; lines.append(f"M3 per-instance exact time (s) {nm}: {t}")
for N in E.NS:
    t, ok = mi([r['exact_time'] for r in scored if r['N'] == N]); allok &= ok; lines.append(f"M3 per-instance exact time (s) N={N}: {t}")
matched = [r for r in scored if r['tw'] <= 6 and 75 / 2 <= r['n'] <= 150]
t, ok = mi(seedshare(matched)); allok &= ok; lines.append(f"M4/M6 matched synthetic (tw<=6) per-seed unsolved share: {t}; Arm H: no unique instance in 200 (H) or 200 (H-) runs, so no H value")
t, ok = mi(seedshare([r for r in scored if r['cf'] <= 0.5])); allok &= ok; lines.append(f"M5 per-seed unsolved share, no web (cf<=0.5): {t}")
t, ok = mi(seedshare([r for r in scored if r['cf'] > 0.5])); allok &= ok; lines.append(f"M5 per-seed unsolved share, web (cf>0.5): {t}")
for q in (0.1, 0.25, 0.5):
    t, ok = mi(seedshare([r for r in scored if r['q'] == q])); allok &= ok; lines.append(f"by q={q} per-seed unsolved share: {t}")
lines.append(f"ALL medians inside IQR: {allok}")
print('\n'.join(lines)); open('verdict_stats_output.txt', 'w').write('\n'.join(lines) + '\n')
