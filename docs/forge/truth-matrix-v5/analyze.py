"""v5 analysis (LOCK §3-§5). Reads results_synth.jsonl, runlog.json."""
import json, math
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr
import engine as E

R = [json.loads(l) for l in open('results_synth.jsonl')]
errs = [r for r in R if 'error' in r]
R = [r for r in R if 'error' not in r]
log = json.load(open('runlog.json'))
per_seed = defaultdict(int)
for r in R: per_seed[r['seed']] += 1
full = len(E.NS) * len(E.DS) * len(E.QS) * len(E.RHOS)
seeds_done = sorted(s for s, c in per_seed.items() if c == full)
R = [r for r in R if r['seed'] in seeds_done]
nS = len(seeds_done)
out = dict(n_records=len(R), errors=len(errs), seeds_done=seeds_done)
P = []
def pr(*a):
    s = ' '.join(str(x) for x in a); P.append(s); print(s)

def sp(x, y):
    if len(set(x)) < 2 or len(set(y)) < 2: return 0.0
    return float(spearmanr(x, y).correlation)

BINS = [('B1 ≤6', 0, 6), ('B2 7–8', 7, 8), ('B3 9–10', 9, 10), ('B4 11–12', 11, 12), ('B5 13–14', 13, 14), ('B6 ≥15', 15, 999)]
def binof(tw):
    for k, (nm, lo, hi) in enumerate(BINS):
        if lo <= tw <= hi: return k

# cells
cells = defaultdict(list)
for r in R: cells[(r['N'], r['D'], r['q'])].append(r)
celltab = []
scored = []; q0 = []
caps = dict(exact=sum(r['exact_capped'] for r in R), dstar=sum(1 for r in R if r.get('dstar_capped')))
removed_true = sum(1 for r in R if r.get('dstar_removed_true'))
for key in sorted(cells):
    rs = cells[key]
    U = {}
    for rho in E.RHOS:
        sub = [r for r in rs if r['rho'] == rho]
        U[rho] = sum(1 for r in sub if r['count'] == 1 and not r['exact_capped'])
    rstar = next((rho for rho in E.RHOS if U[rho] / nS >= 0.5), None)
    near = [rho for rho in E.RHOS if rstar and 0.5 <= rho / rstar <= 2]
    inst = [r for r in rs if r['rho'] in near and r['count'] == 1 and not r['exact_capped']
            and not r.get('dstar_capped')]
    dcap = sum(1 for r in rs if r['rho'] in near and r.get('dstar_capped'))
    ecap = sum(1 for r in rs if r['exact_capped'])
    if key[2] > 0: scored += inst
    else: q0 += inst
    tws = [r['tw'] for r in rs]
    celltab.append(dict(N=key[0], D=key[1], q=key[2], U='/'.join(str(U[rho]) for rho in E.RHOS), rstar=rstar,
                        n=len(inst), unsolved=sum(1 for r in inst if not r['dstar_solved']),
                        tw=float(np.mean(tws)), tw_miss=float(np.mean([r['tw_miss'] for r in rs])),
                        cf=float(np.mean([r['cf'] for r in rs])), ecap=ecap, dcap=dcap))
pr(f"seeds completed: {seeds_done} ({nS}); records {len(R)}; errors {len(errs)}; exact caps {caps['exact']}; D* caps {caps['dstar']}; D* removed a true pair: {removed_true}")
pr("\n## Per cell (N, D, q)")
pr("| N | D | q | U at ρ=¼,½,1,2 | ρ* | scored n | D*-unsolved | tw mean | tw_miss mean | cf mean | exact caps | D* caps |")
pr("|---|---|---|---|---|---|---|---|---|---|---|---|")
for c in celltab:
    pr(f"| {c['N']} | {c['D']} | {c['q']} | {c['U']} | {c['rstar']} | {c['n']} | {c['unsolved']} | {c['tw']:.2f} | {c['tw_miss']:.2f} | {c['cf']:.2f} | {c['ecap']} | {c['dcap']} |")

# bins
def summarize(rs):
    n = len(rs); u = sum(1 for r in rs if not r['dstar_solved'])
    return dict(n=n, unsolved=u, share=(u / n if n else None),
                t_exact=float(np.median([r['exact_time'] for r in rs])) if n else None,
                t_iqr=(float(np.percentile([r['exact_time'] for r in rs], 25)), float(np.percentile([r['exact_time'] for r in rs], 75))) if n else None,
                tw_med=(float(np.median([r['tw'] for r in rs])), float(np.percentile([r['tw'] for r in rs], 25)), float(np.percentile([r['tw'] for r in rs], 75))) if n else None,
                t_dstar=float(np.median([r['dstar_time'] for r in rs])) if n else None,
                twm=float(np.mean([r['tw_miss'] for r in rs])) if n else None,
                cf=float(np.mean([r['cf'] for r in rs])) if n else None,
                Ns=sorted(set(r['N'] for r in rs)))
pr("\n## By treewidth bin (scored instances: unique, near-window, q>0)")
pr("| bin | scored n | D*-unsolved | share | scored? | exact t median [IQR] (s) | median D* t (s) | mean tw_miss | mean cf | N present |")
pr("|---|---|---|---|---|---|---|---|---|---|")
binstat = []
for k, (nm, lo, hi) in enumerate(BINS):
    rs = [r for r in scored if binof(r['tw']) == k]
    s = summarize(rs); s['bin'] = nm; s['k'] = k; s['scored'] = s['n'] >= 20; binstat.append(s)
    f = lambda v, fmt: ('—' if v is None else format(v, fmt))
    pr(f"| {nm} | {s['n']} | {s['unsolved']} | {f(s['share'], '.3f')} | {'yes' if s['scored'] else 'no'} | {f(s['t_exact'], '.3g')} [{'—' if s['t_iqr'] is None else format(s['t_iqr'][0], '.3g')}–{'—' if s['t_iqr'] is None else format(s['t_iqr'][1], '.3g')}] | {f(s['t_dstar'], '.3g')} | {f(s['twm'], '.2f')} | {f(s['cf'], '.2f')} | {s['Ns']} |")
# all-instance tw distribution
pr("\nAll-instance tw distribution (every record, any q/ρ): " + ', '.join(
    f"{nm}: {sum(1 for r in R if binof(r['tw']) == k)}" for k, (nm, lo, hi) in enumerate(BINS)))
pr("Mean tw by (N, D): " + '; '.join(f"N={N},D={D}: {np.mean([r['tw'] for r in R if r['N']==N and r['D']==D]):.2f} (max {max(r['tw'] for r in R if r['N']==N and r['D']==D)})" for N in E.NS for D in E.DS))

pr("\n## By N (scored)")
pr("| N | scored n | D*-unsolved | share | exact t median [IQR] (s) | tw median [IQR] |")
pr("|---|---|---|---|---|---|")
for N in E.NS:
    rs = [r for r in scored if r['N'] == N]; s = summarize(rs)
    if s['n']:
        pr(f"| {N} | {s['n']} | {s['unsolved']} | {s['share']:.3f} | {s['t_exact']:.3g} [{s['t_iqr'][0]:.3g}–{s['t_iqr'][1]:.3g}] | {s['tw_med'][0]:.0f} [{s['tw_med'][1]:.0f}–{s['tw_med'][2]:.0f}] |")
    else:
        pr(f"| {N} | 0 | — | — | — | — |")
pr("\n## By q (scored; q=0 control separate)")
pr("| q | n | D*-unsolved | share | median exact t (s) | mean cf |")
pr("|---|---|---|---|---|---|")
for q in E.QS:
    rs = q0 if q == 0 else [r for r in scored if r['q'] == q]; s = summarize(rs)
    pr(f"| {q}{' (control)' if q==0 else ''} | {s['n']} | {s['unsolved']} | {('—' if s['share'] is None else format(s['share'], '.3f'))} | {('—' if s['t_exact'] is None else format(s['t_exact'], '.3g'))} | {('—' if s['cf'] is None else format(s['cf'], '.2f'))} |")
pr("\n## By N × tw bin (scored n / unsolved / median exact t)")
for N in E.NS:
    row = []
    for k, (nm, lo, hi) in enumerate(BINS):
        rs = [r for r in scored if r['N'] == N and binof(r['tw']) == k]
        if rs: row.append(f"{nm}: {len(rs)}/{sum(1 for r in rs if not r['dstar_solved'])}/{np.median([r['exact_time'] for r in rs]):.3g}s")
    pr(f"N={N}: " + '; '.join(row))

# verdicts
V = {}
sb = [b for b in binstat if b['scored']]
gate = any(b['scored'] and b['k'] >= 3 for b in binstat)
b1 = binstat[0]
if not b1['scored']: V['M1'] = ('NOT-TESTABLE', f"B1 has {b1['n']} < 20")
else:
    sol = 1 - b1['share']
    V['M1'] = ('SURVIVED' if sol >= 0.95 else 'KILLED', f"D* solved {b1['n']-b1['unsolved']}/{b1['n']} = {sol:.3f}")
if not gate:
    why = 'no scored bin with tw > 10 (gate)'
    V['M2'] = ('NOT-TESTABLE', why); V['M3'] = ('NOT-TESTABLE', why); V['M4'] = ('NOT-TESTABLE', why + '; also Arm H NOT-RUN')
else:
    rho_s = sp([b['k'] for b in sb], [b['share'] for b in sb])
    top = sb[-1]['share']
    a, b = rho_s > 0, top >= 0.20
    V['M2'] = ({2: 'SURVIVED', 1: 'MIXED', 0: 'KILLED'}[a + b], f"Spearman(bin, share) = {rho_s:.3f} over {len(sb)} scored bins; highest scored bin {sb[-1]['bin']} share = {top:.3f}")
    groups = defaultdict(list)
    for r in scored: groups[(r['N'], binof(r['tw']))].append(r)
    G = [(np.mean([r['tw'] for r in g]), N, math.log10(np.median([r['exact_time'] for r in g])), len(g)) for (N, k), g in groups.items() if len(g) >= 5]
    if len(G) < 6: V['M3'] = ('NOT-TESTABLE', f"{len(G)} < 6 groups")
    else:
        X = np.array([[g[0], g[1]] for g in G]); y = np.array([g[2] for g in G])
        Z = (X - X.mean(0)) / X.std(0)
        A = np.column_stack([np.ones(len(y)), Z]); beta = np.linalg.lstsq(A, y, rcond=None)[0]
        def r2(col):
            A1 = np.column_stack([np.ones(len(y)), Z[:, col]]); b1_ = np.linalg.lstsq(A1, y, rcond=None)[0]
            res = y - A1 @ b1_; return 1 - res.var() / y.var()
        ok = beta[1] > 0 and beta[1] > beta[2]
        V['M3'] = ('SURVIVED' if ok else 'KILLED', f"{len(G)} groups; β_tw = {beta[1]:.3f}, β_N = {beta[2]:.3f}; R²(tw alone) = {r2(0):.3f}, R²(N alone) = {r2(1):.3f}; corr(tw, N) across groups = {np.corrcoef(X[:,0], X[:,1])[0,1]:.3f}")
        out['M3_groups'] = G
web = [r for r in scored if r['cf'] > 0.5]; noweb = [r for r in scored if r['cf'] <= 0.5]
sw = summarize(web); sn = summarize(noweb)
msg = f"no-web (cf ≤ 0.5): {sn['unsolved']}/{sn['n']}; web (cf > 0.5): {sw['unsolved']}/{sw['n']}"
if sn['n'] < 20 or sw['n'] < 20: V['M5'] = ('NOT-TESTABLE', msg + ' (a group < 20)')
elif sn['share'] >= 0.20: V['M5'] = ('KILLED', msg)
elif sw['share'] >= 0.20: V['M5'] = ('SURVIVED', msg)
else: V['M5'] = ('NOT-TESTABLE', msg + ' (both shares < 0.20: no hard search to locate)')
pr("\n## Verdicts (synthetic)")
for k in ['M1', 'M2', 'M3', 'M5']:
    pr(f"- {k}: **{V[k][0]}** — {V[k][1]}")
# descriptives
fail = [0 if r['dstar_solved'] else 1 for r in scored]
pr("\n## Descriptive (scored instances)")
pr(f"n = {len(scored)}, failures = {sum(fail)}")
for nm in ['tw', 'tw_miss', 'N', 'q', 'cf', 'cf_seg', 'Fbar']:
    pr(f"Spearman(fail, {nm}) = {sp(fail, [r[nm] for r in scored]):.3f}")
pr(f"Spearman(exact time, tw) = {sp([r['exact_time'] for r in scored], [r['tw'] for r in scored]):.3f}; (exact time, N) = {sp([r['exact_time'] for r in scored], [r['N'] for r in scored]):.3f}; (exact time, q) = {sp([r['exact_time'] for r in scored], [r['q'] for r in scored]):.3f}")
acc = [r['exact_acc'] for r in R if r['count'] == 1 and not r['exact_capped']]
pr(f"exact accuracy on all unique instances: mean {np.mean(acc):.4f} (n={len(acc)}); greedy accuracy mean on same: {np.mean([r['greedy_acc'] for r in R if r['count']==1 and not r['exact_capped']]):.3f}")
dq0 = summarize(q0)
pr(f"q=0 control: D* solved {dq0['n']-dq0['unsolved']}/{dq0['n']}")
pr(f"D* unpinned children among failures: {sorted(r['dstar_unpinned'] for r in scored if not r['dstar_solved'])[:50]}")

# ---------------- Arm H (LOCK A1) ----------------
import os
def h_scored(fn, nseeds=E.SEEDS_H):
    if not os.path.exists(fn): return None
    HR = [json.loads(l) for l in open(fn)]
    herr = [r for r in HR if 'error' in r]; HR = [r for r in HR if 'error' not in r]
    rows = []; sc = []
    for q in E.QS:
        rs = [r for r in HR if r['q'] == q]
        U = {rho: sum(1 for r in rs if r['rho'] == rho and r['count'] == 1 and not r['exact_capped']) for rho in E.RHOS}
        rstar = next((rho for rho in E.RHOS if U[rho] / nseeds >= 0.5), None)
        near = [rho for rho in E.RHOS if rstar and 0.5 <= rho / rstar <= 2]
        inst = [r for r in rs if r['rho'] in near and r['count'] == 1 and not r['exact_capped'] and not r.get('dstar_capped')]
        rows.append(dict(q=q, U='/'.join(str(U[rho]) for rho in E.RHOS), rstar=rstar, n=len(inst),
                         unsolved=sum(1 for r in inst if not r['dstar_solved']),
                         ecap=sum(1 for r in rs if r['exact_capped']), dcap=sum(1 for r in rs if r['rho'] in near and r.get('dstar_capped')),
                         t=float(np.median([r['exact_time'] for r in inst])) if inst else None,
                         n_done=len(rs)))
        if q > 0: sc += inst
    return dict(rows=rows, scored=sc, n=len(HR), err=len(herr), tw=HR[0]['tw'] if HR else None,
                nper=HR[0]['n'] if HR else None, removed_true=sum(1 for r in HR if r.get('dstar_removed_true')))
for var in ['H', 'Hminus']:
    h = h_scored(f'results_{var}.jsonl')
    if h is None:
        pr(f"\n## Arm {var}: no results file"); continue
    pr(f"\n## Arm {var} (Historian tree{' minus 5 medium links' if var=='Hminus' else ''}; n persons = {h['nper']}, tw = {h['tw']}; records {h['n']}, errors {h['err']}, D* removed true pair {h['removed_true']})")
    pr("| q | U at ρ=¼,½,1,2 (of 10) | ρ* | scored n | D*-unsolved | median exact t (s) | exact caps | D* caps |")
    pr("|---|---|---|---|---|---|---|---|")
    for r in h['rows']:
        pr(f"| {r['q']} | {r['U']} | {r['rstar']} | {r['n']} | {r['unsolved']} | {('—' if r['t'] is None else format(r['t'], '.3g'))} | {r['ecap']} | {r['dcap']} |")
    nH = h['nper']
    matched = [r for r in scored if r['tw'] <= 6 and nH / 2 <= r['n'] <= 2 * nH]
    hs = h['scored']
    uH = sum(1 for r in hs if not r['dstar_solved']); uM = sum(1 for r in matched if not r['dstar_solved'])
    shH = uH / len(hs) if hs else None; shM = uM / len(matched) if matched else None
    cnt_ok = len(hs) >= 10 and len(matched) >= 20
    base = f"H unsolved {uH}/{len(hs)}{'' if shH is None else f' = {shH:.3f}'}; matched synthetic (tw ≤ 6) unsolved {uM}/{len(matched)}{'' if shM is None else f' = {shM:.3f}'}"
    if not cnt_ok:
        m4 = ('NOT-TESTABLE', base + ' (count rule)'); m6 = ('NOT-TESTABLE', base + ' (count rule)')
    else:
        m4 = ('SURVIVED' if shH > shM else 'KILLED', base)
        m6 = ('SURVIVED' if (1 - shH) >= (1 - shM) else 'KILLED', base)
    gated = 'NOT-TESTABLE (gate: no scored synthetic bin with tw > 10)' if not gate else m4[0]
    if var == 'H':
        V['M4'] = (m4[0], m4[1] + f"; scored ungated per A1(4) since H tw = {h['tw']} ≤ 10 (small real pedigree). Gated reading: {gated}")
        V['M6'] = m6
    pr(f"{var}: M4 {m4[0]} — {m4[1]}; M6 {m6[0]}")
pr("\n## Verdicts (final, incl. Arm H)")
for k in ['M1', 'M2', 'M3', 'M4', 'M5', 'M6']:
    if k in V: pr(f"- {k}: **{V[k][0]}** — {V[k][1]}")

out['verdicts'] = V; out['bins'] = binstat; out['cells'] = celltab
json.dump(out, open('analysis.json', 'w'), indent=1, default=str)
open('analysis_output.txt', 'w').write('\n'.join(P) + '\n')
