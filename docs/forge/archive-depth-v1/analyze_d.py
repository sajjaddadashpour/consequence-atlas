"""Arm D analysis (LOCK §4.1, §5): v5 rho*/near-window/scored-instance rules on completed seeds only."""
import json, math
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr
import decay as DC, run_d
OUT = []; BAD = []
def pr(*a): s = ' '.join(str(x) for x in a); OUT.append(s); print(s)
def mi(v, nm):
    v = np.asarray(v, float)
    if not len(v): return None
    q1, md, q3 = np.percentile(v, [25, 50, 75])
    if not (q1 <= md <= q3): BAD.append(nm)
    return (md, q1, q3, len(v))
R = [json.loads(l) for l in open('results_D.jsonl')]
err = [r for r in R if 'error' in r]; R = [r for r in R if 'error' not in r]
full = len(run_d.qset()) * len(run_d.NS) * len(run_d.RHOS)
cnt = defaultdict(int)
for r in R: cnt[r['seed']] += 1
done = sorted(s for s, c in cnt.items() if c == full); nS = len(done)
R = [r for r in R if r['seed'] in done]
log = json.load(open('runlog_D.json'))
pr(f'# Arm D: seeds completed {done} ({nS}/10); records {len(R)}; errors {len(err)}; exact caps {sum(r["exact_capped"] for r in R)}; '
   f'D* caps {sum(1 for r in R if r.get("dstar_capped"))}; budget stop: {log.get("budget_stop", False)}')
cells = defaultdict(list)
for r in R: cells[(r['N'], r['q'])].append(r)
scored = {}
for (N, q), rs in cells.items():
    U = {rho: sum(1 for r in rs if r['rho'] == rho and r['count'] == 1 and not r['exact_capped']) for rho in run_d.RHOS}
    rstar = next((rho for rho in run_d.RHOS if U[rho] / nS >= 0.5), None)
    near = [rho for rho in run_d.RHOS if rstar and 0.5 <= rho / rstar <= 2]
    scored[(N, q)] = dict(rstar=rstar, inst=[r for r in rs if r['rho'] in near and r['count'] == 1 and not r['exact_capped'] and not r.get('dstar_capped')],
                          ecap=sum(r['exact_capped'] for r in rs), U=U)
def cell(q):
    inst = [r for N in run_d.NS for r in scored.get((N, q), dict(inst=[]))['inst']]
    per = []
    for s in done:
        ss = [r for r in inst if r['seed'] == s]
        if ss: per.append(sum(1 for r in ss if not r['dstar_solved']) / len(ss))
    return inst, per
V = {}
pr('\n| config | g | q | rho* (N=8 / 12) | scored n | unsolved share per-seed median [IQR] | exact caps (N=8/12) |'); pr('|---|---|---|---|---|---|---|')
for c in DC.ARMD_CONFIGS:
    xs, ys = [], []
    for g in DC.ARMD_G:
        q = DC.armd_q(c, g); inst, per = cell(q); m = mi(per, f'{c}{g}') if per else None
        V[(c, g)] = dict(q=q, n=len(inst), m=m)
        pr(f'| {c} | {g} | {q} | {scored[(8,q)]["rstar"]} / {scored[(12,q)]["rstar"]} | {len(inst)} | '
           + ('n/a' if m is None else f'{m[0]:.3f} [{m[1]:.3f}, {m[2]:.3f}] (n={m[3]})') + f' | {scored[(8,q)]["ecap"]}/{scored[(12,q)]["ecap"]} |')
        if m is not None: xs.append(q); ys.append(m[0])
    sp = spearmanr(xs, ys).correlation if len(set(ys)) > 1 else float('nan')
    pr(f'Spearman(q_eff, median unsolved) for {c}: {sp:.3f} over {len(xs)} g values')
i0, p0 = cell(0.0); m0 = mi(p0, 'q0') if p0 else None
pr(f'q = 0 control: scored n {len(i0)}; unsolved {m0}')
def verdict(rules):
    for (c, g, thr, kind) in rules:
        if V[(c, g)]['n'] < 20 or V[(c, g)]['m'] is None: return 'NOT-TESTABLE', f'{c} g={g} has {V[(c,g)]["n"]} scored instances'
    for (c, g, thr, kind) in rules:
        x = V[(c, g)]['m'][0]
        if (kind == '<' and x < thr) or (kind == '>=' and x >= thr): return 'KILLED', f'{c} g={g} unsolved {x:.3f} {kind} {thr}'
    return 'SURVIVED', ''
for name, rules in (('P1-emp', [('C1', 9, 0.10, '<'), ('C1', 21, 0.50, '<')]), ('P1n', [('C1n', 5, 0.10, '<'), ('C1n', 11, 0.50, '<')]),
                    ('P2-emp', [('C2', 21, 0.80, '>=')])):
    v, why = verdict(rules); pr(f'{name}: {v} {why} | ' + '; '.join(f'{c} g={g}: n={V[(c,g)]["n"]}, unsolved {V[(c,g)]["m"]}' for c, g, _, _ in rules))
pr('UBW check: Arm D unique => true by construction; exact_acc<1 among unique: ' + str(sum(1 for r in R if r['count'] == 1 and not r['exact_capped'] and r['exact_acc'] < 1)))
pr('IQR check: ' + ('ALL medians inside IQR' if not BAD else f'VIOLATIONS {BAD}'))
open('analysis_D_output.md', 'w').write('\n'.join(OUT) + '\n')
