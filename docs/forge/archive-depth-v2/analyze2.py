"""archive-depth v2 analysis (LOCK v2 §5-§6), committed WITH the lock, before any scored output exists.
Per-seed medians [IQR] (numpy linear percentiles, R9); every median must lie inside its IQR (checked)."""
import json, math, sys, os
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr
import armhb2 as A
OUT = []; IQR_BAD = []; V = {}
KM1 = A.KMAX + 1


def pr(*a):
    s = ' '.join(str(x) for x in a); OUT.append(s); print(s)


def mi(vals, name=''):
    v = np.asarray([x for x in vals if x is not None and not (isinstance(x, float) and math.isnan(x))], float)
    if len(v) == 0: return None
    q1, md, q3 = np.percentile(v, [25, 50, 75])
    if not (q1 - 1e-12 <= md <= q3 + 1e-12): IQR_BAD.append(name)
    return (float(md), float(q1), float(q3), len(v))


def f(m, d=3):
    if m is None: return 'n/a'
    return f'{m[0]:.{d}f} [{m[1]:.{d}f}, {m[2]:.{d}f}] (n={m[3]})'


def sp(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    if len(a) < 3 or np.all(a == a[0]) or np.all(b == b[0]): return float('nan')
    return float(spearmanr(a, b).correlation)


# ======================= Arm HB =======================
def hb(path='results_HB2.jsonl'):
    R = [json.loads(l) for l in open(path)]
    err = [r['seed'] for r in R if 'error' in r]; R = sorted([r for r in R if 'error' not in r], key=lambda r: r['seed'])
    pr(f'# Arm HB v2: seeds {[r["seed"] for r in R]} (errors {err}); capped {[(r["seed"], r["capped"]) for r in R if r["capped"]]}')
    kt = lambda r, c: KM1 if r['configs'][c]['k_tree'] is None else r['configs'][c]['k_tree']
    i400 = A.KGRID.index(400); i51 = A.KGRID.index(51)

    def links_stats(c):
        L0 = R[0]['configs'][c]['links']
        kl = np.array([[l['k_link'] for l in r['configs'][c]['links']] for r in R], float)  # seeds x links
        ok = np.array([(l['n_false'] > 0 and not l['true_cut']) for l in L0])
        k0 = np.array([l['k0'] for l in L0], float); kin = np.array([l['kin'] for l in L0], float)
        k95 = np.percentile(kl, 95, axis=0)
        exc = (k95 - k0)[ok]; ratio = (k95 / np.maximum(k0, 1))[ok]
        sps = [sp((kl[s] - k0)[ok], kin[ok]) for s in range(len(R))]
        return dict(n_ok=int(ok.sum()), n_pinned=int(sum(1 for l in L0 if l['n_false'] == 0 and not l['true_cut'])),
                    n_truecut=int(sum(l['true_cut'] for l in L0)), excess=mi(exc, c + 'exc'), ratio=mi(ratio, c + 'ratio'),
                    spearman=mi(sps, c + 'sp'), k0=mi(k0[ok], c + 'k0'), k95=mi(k95[ok], c + 'k95'),
                    n_false=mi([l['n_false'] for l in L0], c + 'nf'), capped_cells=int((kl > A.KMAX).sum()),
                    k95_link_seed=mi([KM1 if r['configs'][c]['k95_link'] is None else r['configs'][c]['k95_link'] for r in R], c + 'k95s'))

    def b1p(c, rates):
        P0 = R[0]['configs'][c]['per_child']
        kc = np.array([[p['k_child'] for p in r['configs'][c]['per_child']] for r in R], float)
        ok = np.array([p['true_in'] and p['n_pairs'] > 1 for p in P0])
        k0 = np.array([A.H.k0_pairs(p['n_ww'], p['n_hr'], rates) for p in P0], float)
        kin = np.array([p['kin'] for p in P0], float)
        k95 = np.percentile(kc, 95, axis=0); exc = (k95 - k0)[ok]
        sps = [sp((kc[s] - k0)[ok], kin[ok]) for s in range(len(R))]
        me = mi(exc, c + 'b1pexc'); ms = mi(sps, c + 'b1psp')
        return dict(n_ok=int(ok.sum()), n_truecut=int(sum(not p['true_in'] for p in P0)),
                    n_single=int(sum(p['true_in'] and p['n_pairs'] == 1 for p in P0)), excess=me, spearman=ms,
                    k0=mi(k0[ok], c + 'k0p'), k95=mi(k95[ok], c + 'k95p'), n_capped=int((kc[:, ok] > A.KMAX).sum()),
                    verdict='NOT-TESTABLE' if me is None or ms is None else ('KILLED' if (me[0] <= 0 or ms[0] <= 0) else 'SURVIVED'))

    def verdicts(N):
        c = f'N{N}'; ls = links_stats(c); a2a = mi([kt(r, c) for r in R], c + 'kt')
        v = dict(A2a=('KILLED' if a2a[0] > 200 else 'SURVIVED', a2a),
                 A2b=('KILLED' if ls['excess'][0] <= 0 else 'SURVIVED', ls),
                 B1=('KILLED' if (ls['ratio'][0] < 1.2 or ls['spearman'][0] <= 0) else 'SURVIVED', ls),
                 B1p=(b1p(c + '_trio', A.E_TRIO)['verdict'], b1p(c + '_trio', A.E_TRIO)))
        return v
    VN = {N: verdicts(N) for N in (12, 13, 14, 16)}
    for key in ('A2a', 'A2b', 'B1', 'B1p'):
        head = VN[14][key][0]; others = {N: VN[N][key][0] for N in (12, 13, 16)}
        final = head if all(o == head for o in others.values()) else 'MIXED'
        V[key] = dict(headline_N14=head, by_N=others, verdict=final)
    h = VN[14]
    pr('\n## Headline (N = 14, per-parent rule unless trio, MW = off, s = 1, nu = eps = 0)')
    pr(f"A2a k_tree (per-parent; >400 coded 401): {f(h['A2a'][1],1)} vs bar 200 -> {h['A2a'][0]}")
    ls = h['A2b'][1]
    pr(f"Links: scored {ls['n_ok']} of 92 (pinned by dates alone {ls['n_pinned']}; true parent cut by the rule {ls['n_truecut']}); "
       f"false candidates per link {f(ls['n_false'],1)}; capped (k_link > 400) cells {ls['capped_cells']}")
    pr(f"A2b excess k95_link - k0_link (median over links) {f(ls['excess'],1)} vs 0 -> {h['A2b'][0]}; k0 {f(ls['k0'],1)}; k95 {f(ls['k95'],1)}")
    pr(f"B1 ratio k95/k0 (median over links) {f(ls['ratio'],3)} vs 1.2; Spearman(k_link - k0, kin) per-seed {f(ls['spearman'])} -> {h['B1'][0]}")
    pr(f"v1-form per-seed k95 over links: {f(ls['k95_link_seed'],1)} (v1 bar 51/62, descriptive)")
    b = h['B1p'][1]
    pr(f"B1' (trio, rates 0.28125/0.1875): children scored {b['n_ok']} (true pair cut {b['n_truecut']}, pinned by dates {b['n_single']}); "
       f"k0 {f(b['k0'],1)}; k95 {f(b['k95'],1)}; excess {f(b['excess'],1)}; Spearman {f(b['spearman'])}; capped cells {b['n_capped']} -> {b['verdict']}")
    bpp = b1p('N14', A.E_PP)
    pr(f"B1' per-parent sensitivity (0.21875/0.125): excess {f(bpp['excess'],1)}; Spearman {f(bpp['spearman'])} -> {bpp['verdict']} (descriptive)")
    V['B1p_pp'] = dict(verdict=bpp['verdict'], excess=bpp['excess'], spearman=bpp['spearman'])
    pr('\n## N sweep (ASSUMED; headline N = 14). N = 0 is pure time order, descriptive only')
    pr('| N | A2a k_tree | A2b excess | B1 ratio / Spearman | B1\' excess / Spearman | median pairs | true pairs cut | k_tree trio | UT@51 / UT@400 (per-parent) |')
    pr('|---|---|---|---|---|---|---|---|---|')
    for N in (0, 12, 13, 14, 16):
        c = f'N{N}'; ls = links_stats(c); bb = b1p(c + '_trio', A.E_TRIO)
        P0 = R[0]['configs'][c]['per_child']
        pr(f"| {N} | {f(mi([kt(r, c) for r in R], c),0)} | {f(ls['excess'],1)} | {f(ls['ratio'],2)} / {f(ls['spearman'],3)} | "
           f"{f(bb['excess'],1)} / {f(bb['spearman'],3)} | {np.median([p['n_pairs'] for p in P0]):g} | {sum(not p['true_in'] for p in P0)} | "
           f"{f(mi([kt(r, c + '_trio') for r in R], c + 't'),0)} | {f(mi([r['configs'][c]['UT'][i51] for r in R], c+'u51'),1)} / {f(mi([r['configs'][c]['UT'][i400] for r in R], c+'u400'),1)} |")
    for key in ('A2a', 'A2b', 'B1', 'B1p'):
        pr(f"{key}: N14 {V[key]['headline_N14']}; N12/13/16 {V[key]['by_N']} -> final {V[key]['verdict']}")
    # unsolved share (item 4): every non-UT child counts as unsolved
    pr('\n## Unsolved share (non-unique, unique-but-wrong and empty all count as unsolved; no solver caps exist in HB)')
    for c in ('N14', 'N14_trio'):
        for k, ix in ((51, i51), (400, i400)):
            pr(f"{c} k={k}: unsolved {f(mi([1 - r['configs'][c]['UT'][ix] / 46 for r in R], c + str(k)))}; "
               f"UBW {f(mi([r['configs'][c]['UBW'][ix] for r in R], c+'ubw'+str(k)),1)}; EMPTY {f(mi([r['configs'][c]['EMPTY'][ix] for r in R], c+'em'+str(k)),1)}")
    # full siblings (item 7)
    L = [l for r in R for l in r['configs']['N14']['links']]
    Ls = [l for l in R[0]['configs']['N14']['links'] if l['n_sib'] > 0]
    sib_rate = mi([np.mean([l['sib_rate'] for l in r['configs']['N14']['links'] if l['n_sib']]) for r in R], 'sibrate') if Ls else None
    un_rate = mi([np.mean([l['unrel_rate'] for l in r['configs']['N14']['links'] if l['unrel_rate'] is not None]) for r in R], 'unrate')
    ksib = mi([np.median([l['k_sib'] for l in r['configs']['N14']['links'] if l['n_sib']]) for r in R], 'ksib') if Ls else None
    last = mi([sum(l['last_is_sib'] for l in r['configs']['N14']['links']) for r in R], 'lastsib')
    pr('\n## Full siblings of the true parent as candidates (N = 14, per-parent; reads the tree: diagnostic, labelled)')
    pr(f"links with >= 1 full-sib candidate after S1: {len(Ls)} of 92 ({sum(l['n_sib'] for l in Ls)} sib candidates); "
       f"per-marker exclusion rate, sibs {f(sib_rate,4)} vs unrelated (phi = 0) candidates {f(un_rate,4)}; "
       f"median k to exclude every sib {f(ksib,1)}; links whose hardest candidate is a sib {f(last,1)}")
    V['sibs'] = dict(n_links=len(Ls), sib_rate=sib_rate, unrel_rate=un_rate, k_sib=ksib, last_is_sib=last)
    # cost of record gaps (item 3)
    L0 = R[0]['configs']['N14']['links']
    pr('\n## Cost of record gaps (N = 14)')
    pr(f"links whose child birth is blank (rule cannot run): {sum(l['child_blank'] for l in L0)}; links with >= 1 false candidate "
       f"whose birth is blank: {sum(l['n_blank_false'] > 0 for l in L0)} ({sum(l['n_blank_false'] for l in L0)} candidate slots); "
       f"gap-limited links (hardest candidate has a blank birth), per seed {f(mi([sum(l['gap_limited'] for l in r['configs']['N14']['links']) for r in R], 'gl'),1)}")
    for c in ('nosupp', 'ranges_blank', 'alt_contested', 'unc_blank', 'unc_widen', 'recdecay', 'v1rule', 'decay', 'decay_recdecay'):
        P0 = R[0]['configs'][c]['per_child']; L0c = R[0]['configs'][c]['links']
        tri = f"{c}_trio" if f"{c}_trio" in R[0]['configs'] else None
        pr(f"{c}: k_tree {f(mi([kt(r, c) for r in R], c+'k'),0)}" + (f"; trio {f(mi([kt(r, tri) for r in R], tri),0)}" if tri else '')
           + f"; median pairs (seed {R[0]['seed']}) {np.median([p['n_pairs'] for p in P0]):g}; true pairs cut {sum(not p['true_in'] for p in P0)}; "
           f"links blank-child {sum(l['child_blank'] for l in L0c)}; links with blank-birth false candidate {sum(l['n_blank_false'] > 0 for l in L0c)}; "
           f"UT@400 {f(mi([r['configs'][c]['UT'][i400] for r in R], c+'u'),1)}; lost births {f(mi([r['configs'][c]['n_lost'] for r in R], c+'nl'),1)}")
    sens = {}
    for c in ('alt_contested', 'unc_blank', 'unc_widen', 'ranges_blank', 'nosupp', 'recdecay'):
        ls2 = links_stats(c); bb = b1p(c + '_trio', A.E_TRIO); a2 = mi([kt(r, c) for r in R], c)
        sens[c] = dict(A2a='KILLED' if a2[0] > 200 else 'SURVIVED', A2b='KILLED' if ls2['excess'][0] <= 0 else 'SURVIVED',
                       B1='KILLED' if (ls2['ratio'][0] < 1.2 or ls2['spearman'][0] <= 0) else 'SURVIVED', B1p=bb['verdict'])
        pr(f"verdicts under {c} (sensitivity, not scored): {sens[c]}")
    V['HB_sens'] = sens


# ======================= Arm K open =======================
def k2(path='results_K2.jsonl'):
    R = [json.loads(l) for l in open(path)]
    err = [r['seed'] for r in R if 'error' in r]; R = sorted([r for r in R if 'error' not in r], key=lambda r: r['seed'])
    pr(f'\n# Arm K-open v2: seeds {[r["seed"] for r in R]} (errors {err}); capped {[r["seed"] for r in R if r["capped"]]}')
    res = {}
    for m in ('0.0', '0.2', '0.05'):
        rows = [r['res'][m] for r in R]
        dlt = mi([x[0]['UT51'] - x[24]['UT51'] for x in rows], 'dlt' + m)
        mx = mi([max(abs(x[d]['UT51'] - x[24]['UT51']) for d in range(25)) for x in rows], 'mx' + m)
        res[m] = dict(delta=dlt, maxdev=mx, ut0=mi([x[0]['UT51'] for x in rows], 'u0' + m), ut24=mi([x[24]['UT51'] for x in rows], 'u24' + m),
                      kin0=mi([x[0]['kin'] for x in rows], 'k0' + m), kin24=mi([x[24]['kin'] for x in rows], 'k24' + m),
                      k95_0=mi([x[0]['k95'] for x in rows], 'q0' + m), k95_24=mi([x[24]['k95'] for x in rows], 'q24' + m),
                      nnat0=mi([x[0]['n_nat'] for x in rows]), nnat12=mi([x[12]['n_nat'] for x in rows], 'nn' + m))
        r_ = res[m]
        pr(f"m = {m}: UT@51 depth 0 {f(r_['ut0'])}, depth 24 {f(r_['ut24'])}; delta(0-24) {f(dlt)}; max|dev| {f(mx)}; "
           f"mean kinship(true father, false fathers) depth 0 {f(r_['kin0'],4)}, depth 24 {f(r_['kin24'],4)}; k95 depth 0 {f(r_['k95_0'],1)}, depth 24 {f(r_['k95_24'],1)}; native children at depth 12 {f(r_['nnat12'],1)}")
        pr('   per-depth median UT@51: ' + ' '.join(f"{np.median([x[d]['UT51'] for x in rows]):.3f}" for d in range(25)))
    closed = res['0.0']['delta'][0]; op = res['0.2']['delta'][0]
    if closed >= -0.05:
        v = 'NOT-TESTABLE'; why = f'closed arm did not replicate the v1 effect (delta {closed:.3f} >= -0.05)'
    else:
        v = 'KILLED' if op < -0.05 else 'SURVIVED'; why = f'open delta {op:.3f} vs -0.05 (closed {closed:.3f})'
    V['A1a_open'] = dict(verdict=v, why=why, res=res, strict_open=('KILLED' if res['0.2']['maxdev'][0] > 0.05 else 'SURVIVED'))
    pr(f"A1a-open: {v} ({why}); v1 strict criterion (max |dev| <= 0.05) in the open arm: {V['A1a_open']['strict_open']}; "
       f"m = 0.05 sensitivity delta {f(res['0.05']['delta'])}")


# ======================= Arm D2 =======================
def d2(path='results_D2.jsonl'):
    sys.path.insert(0, '/workspace/physics/archive-depth-v1'); import decay as DC
    import run_d2
    R = [json.loads(l) for l in open(path)]
    err = [r for r in R if 'error' in r]; R = [r for r in R if 'error' not in r]
    full = len(run_d2.qset()) * len(run_d2.NS) * len(run_d2.RHOS)
    cnt = defaultdict(int)
    for r in R: cnt[r['seed']] += 1
    done = sorted(s for s, c in cnt.items() if c == full); nS = len(done); R = [r for r in R if r['seed'] in done]
    log = json.load(open('runlog_D2.json'))
    pr(f'\n# Arm D2: seeds completed {done} ({nS}/10); records {len(R)}; errors {len(err)}; exact caps {sum(r["exact_capped"] for r in R)}; '
       f'D* caps {sum(1 for r in R if r.get("dstar_capped"))}; budget stop {log.get("budget_stop", False)}')
    cells = defaultdict(list)
    for r in R: cells[(r['N'], r['q'])].append(r)
    win = {}
    for (N, q), rs in cells.items():
        U = {rho: sum(1 for r in rs if r['rho'] == rho and r['count'] == 1 and not r['exact_capped']) for rho in run_d2.RHOS}
        rstar = next((rho for rho in run_d2.RHOS if U[rho] / nS >= 0.5), None)
        near = [rho for rho in run_d2.RHOS if rstar and 0.5 <= rho / rstar <= 2]
        win[(N, q)] = dict(rstar=rstar, all=[r for r in rs if r['rho'] in near],
                           ecap=sum(r['exact_capped'] for r in rs))
    solved = lambda r: r['count'] == 1 and not r['exact_capped'] and not r.get('dstar_capped') and r.get('dstar_solved')
    scored_ok = lambda r: r['count'] == 1 and not r['exact_capped'] and not r.get('dstar_capped')

    def cell(q, mode):
        inst = [r for N in run_d2.NS for r in win.get((N, q), dict(all=[]))['all']]
        if mode == 'scored': inst = [r for r in inst if scored_ok(r)]
        per = {}
        for s in done:
            ss = [r for r in inst if r['seed'] == s]
            if ss: per[s] = sum(1 for r in ss if not solved(r)) / len(ss)
        return inst, per
    _, p0 = cell(0.0, 'headline')
    res = {}
    for mode in ('headline', 'scored'):
        pr(f'\n## Arm D2, {mode} counting' + (' (non-unique, exact-capped, D*-capped and D*-unsolved all = unsolved)' if mode == 'headline' else ' (v1 rule, sensitivity)'))
        pr('| config | g | q | n instances | unsolved per-seed median [IQR] | excess over q=0 control |'); pr('|---|---|---|---|---|---|')
        for c in DC.ARMD_CONFIGS:
            for g in DC.ARMD_G:
                q = DC.armd_q(c, g); inst, per = cell(q, mode); m = mi(list(per.values()), f'{mode}{c}{g}') if per else None
                ex = mi([per[s] - p0[s] for s in per if s in p0], f'ex{mode}{c}{g}') if mode == 'headline' and per else None
                res[(mode, c, g)] = dict(n=len(inst), m=m, ex=ex)
                pr(f'| {c} | {g} | {q} | {len(inst)} | {f(m)} | {f(ex)} |')
        i0, pp0 = cell(0.0, mode)
        pr(f'q = 0 control ({mode}): n {len(i0)}; unsolved {f(mi(list(pp0.values()), mode + "q0"))}')

    def verdict(mode, rules, key='m'):
        for (c, g, thr, kind) in rules:
            if res[(mode, c, g)]['n'] < 20 or res[(mode, c, g)][key] is None: return 'NOT-TESTABLE', f'{c} g={g} has {res[(mode,c,g)]["n"]} instances'
        for (c, g, thr, kind) in rules:
            x = res[(mode, c, g)][key][0]
            if (kind == '<' and x < thr) or (kind == '>=' and x >= thr): return 'KILLED', f'{c} g={g} {x:.3f} {kind} {thr}'
        return 'SURVIVED', ', '.join(f'{c} g={g} {res[(mode,c,g)][key][0]:.3f}' for c, g, _, _ in rules)
    rules = {'P1-emp': [('C1', 9, 0.10, '<'), ('C1', 21, 0.50, '<')], 'P1n': [('C1n', 5, 0.10, '<'), ('C1n', 11, 0.50, '<')],
             'P2-emp': [('C2', 21, 0.80, '>=')]}
    for name, rl in rules.items():
        vh = verdict('headline', rl); vs = verdict('scored', rl); ve = verdict('headline', rl, 'ex')
        V[name + '_D2'] = dict(verdict=vh[0], why=vh[1], scored_only=vs, excess=ve)
        pr(f'{name} (D2): headline {vh}; scored-only sensitivity {vs}; excess-over-control secondary {ve}')
    xh = res[('headline', 'C1', 9)]['m']; xs = res[('scored', 'C1', 9)]['m']
    V['Chemist_selection'] = dict(verdict='NOT-TESTABLE' if (xh is None or xs is None) else ('SURVIVED' if xh[0] > xs[0] else 'KILLED'),
                                  headline=xh, scored=xs)
    pr(f"Chemist selection conjecture (headline C1 g=9 unsolved > scored-only): {V['Chemist_selection']['verdict']} ({f(xh)} vs {f(xs)})")


if __name__ == '__main__':
    parts = sys.argv[1:] or ['hb', 'k', 'd']
    if 'hb' in parts and os.path.exists('results_HB2.jsonl'): hb()
    if 'k' in parts and os.path.exists('results_K2.jsonl'): k2()
    if 'd' in parts and os.path.exists('results_D2.jsonl'): d2()
    pr('\nIQR check: ' + ('ALL medians inside IQR' if not IQR_BAD else f'VIOLATIONS {IQR_BAD}'))
    open('analysis_output.md', 'w').write('\n'.join(OUT) + '\n')
    json.dump(V, open('verdicts.json', 'w'), indent=1, default=str)
