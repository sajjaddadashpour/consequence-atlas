"""Analysis (LOCK sec 5-7).  usage: python fv2_analyze.py RESULTS.jsonl.gz [out_prefix]
Cluster bootstrap over targets (B = 2000, RNG [20261129, 11]); per-seed medians [IQR]; rule of three (3/N) for 0 events.
Power floor per cell: >= 30 scorable forgeries AND >= 8 distinct targets; a dispensation layer additionally needs >= 8
constraint rows (dispA 2, dispB 6 -> descriptive only; dispC 8 -> scorable).  Otherwise NOT-TESTABLE, never KILLED."""
import json, sys, gzip, collections
import numpy as np

B_BOOT = 2000; FLOOR_N = 30; FLOOR_T = 8; FLOOR_ROWS = 8
LAYER_ROWS = {'dispA': 2, 'dispB': 6, 'dispC': 8}
LEVELS = ('R', 0, 1, 2, 3); STRATA = ('I', 'IIa', 'IIb', 'IIIn', 'V'); DENS = ('headline', 'nosupp', 'recdecay')
KS = (16, 20, 32, 51, 128); H = 'headline'
LAYERS = ('base', 'dispA', 'dispB', 'dispC', 'chain', 'base+dispC', 'base+chain', 'all')
RNG = np.random.default_rng([20261129, 11])
P_NP = 0.01; N_KIDS = 46; E_TRIO_UNREL = 3 / 16; E_TRIO_BRO = 3 / 32


def load(fn):
    rows = []
    op = gzip.open if fn.endswith('.gz') else open
    for l in op(fn, 'rt'):
        t = json.loads(l); assert 'error' not in t, t['error']; rows += t['rows']
    return rows


def cluster_key(r):
    if r.get('task') == 'dna' and r['stratum'] in ('honest', 'eps0.01', 'eps0.05'): return r['seed']
    return (r['stratum'], r['target']) if r['stratum'] != 'IIa' else (r['stratum'], r['seed'], r['job'])


def ok(rows): return [r for r in rows if r['status'] == 'ok']


def rate(rows, m): rows = ok(rows); return float(np.mean([m(r) for r in rows])) if rows else float('nan')


def power(rows): rows = ok(rows); return len(rows), len({r['target'] for r in rows})


def testable(rows): n, t = power(rows); return n >= FLOOR_N and t >= FLOOR_T


def boot(groups, metrics, fn):
    """paired cluster bootstrap over the union of clusters of the groups; returns (point, (lo, hi))."""
    univ = sorted({cluster_key(r) for g in groups for r in ok(g)}, key=str); idx = {k: i for i, k in enumerate(univ)}
    S = []; C = []
    for g, m in zip(groups, metrics):
        s = np.zeros(len(univ)); c = np.zeros(len(univ))
        for r in ok(g): i = idx[cluster_key(r)]; s[i] += m(r); c[i] += 1
        S.append(s); C.append(c)
    pt = fn(*[s.sum() / c.sum() for s, c in zip(S, C)])
    w = RNG.multinomial(len(univ), np.ones(len(univ)) / len(univ), size=B_BOOT)
    st = []
    for b in range(B_BOOT):
        vals = []
        for s, c in zip(S, C):
            den = (w[b] * c).sum(); vals.append((w[b] * s).sum() / den if den > 0 else np.nan)
        st.append(fn(*vals))
    st = np.array(st, float); st = st[~np.isnan(st)]
    return pt, (float(np.quantile(st, 0.025)), float(np.quantile(st, 0.975)))


def per_seed(rows, m):
    by = collections.defaultdict(list)
    for r in ok(rows): by[r['seed']].append(m(r))
    v = np.array([np.mean(x) for x in by.values()]) if by else np.array([np.nan])
    q1, med, q3 = np.quantile(v, [0.25, 0.5, 0.75]); assert q1 <= med <= q3
    return f'{med:.3f} [{q1:.3f}, {q3:.3f}]'


def fci(pt, ci): return f'{pt:.3f} [{ci[0]:.3f}, {ci[1]:.3f}]'


def r3(n): return f'0/{n} (95% upper bound 3/N = {3 / n:.4f})' if n else 'n/a'


def main(fn, outp=''):
    rows = load(fn); L = []; P = L.append; V = {}
    cell = collections.defaultdict(list)
    for r in rows: cell[(r.get('density', 'dna'), r['stratum'], r['level'])].append(r)
    P('# forgery-v2 analysis output\n')
    P(f'rows: {len(rows)}')
    # ---------------- integrity
    P('\n## Integrity')
    ctrl = [r for r in rows if r['level'] == 'CTRL']
    nfa = sum(r[f'c_{l}'] for r in ctrl for l in LAYERS) + sum(r['dna128_t1'] for r in ctrl)
    P(f'- true-record control rows: {len(ctrl)}; false alarms on any layer (rules or DNA K=128): {nfa} -> {r3(len(ctrl)) if nfa == 0 else nfa}')
    viol = []
    for (d, s, lv), rs in cell.items():
        if d == 'dna' or lv == 'CTRL': continue
        for r in ok(rs):
            if s in ('I', 'IIa', 'IIb', 'IIIn') and (r['c_dispA'] or r['c_dispB'] or r['c_dispC']): viol.append(('disp', d, s, lv))
            if s in ('IIa', 'IIb', 'IIIn') and r['c_chain']: viol.append(('chain', d, s, lv))
            if s == 'V' and lv in (1, 2, 3) and r['c_base']: viol.append(('baseV', d, s, lv))
            if s in ('I', 'IIa', 'IIb') and lv in (1, 2, 3) and r['c_base']: viol.append(('baseI/II', d, s, lv))
            if s in ('I', 'IIa', 'IIb') and r['dna128_t1']: viol.append(('dnaI/II', d, s, lv))
    ivr = [r for r in rows if r['stratum'] in ('IV-unrelated', 'IV-brother')]
    viol += [('IV-others', r['target']) for r in ivr if r['others_flagged']]
    P(f'- DERIVED-NULL checks (dispensations 0 for I/IIa/IIb/IIIn; chain 0 for IIa/IIb/IIIn; base 0 for V and I/II at r>=1; DNA-register 0 for I/II; kind IV flags only the target trio): violations = {len(viol)} {collections.Counter(v[0] for v in viol) if viol else ""}')
    V['derived_null_violations'] = len(viol)
    rad = collections.Counter()
    for (d, s, lv), rs in cell.items():
        if d == H and lv in (1, 2, 3):
            for r in ok(rs):
                for l in ('dispC', 'chain'):
                    if r[f'c_{l}']: rad[(s, lv, l, r[f'rad_{l}'])] += 1
    P(f'- scope radius of newly violated long-reach constraints (headline, r>=1): {dict(sorted(rad.items(), key=str))}')
    # ---------------- layer table
    P('\n## Rules-only catch rate by layer (no DNA), headline; cluster-bootstrap 95% CI; n forgeries / targets')
    P('| kind | level | n / tgt | base | dispA* | dispB* | dispC | chain | base+dispC | base+chain | all | DNA-register K=128 |')
    P('|---|---|---|---|---|---|---|---|---|---|---|---|')
    for s in STRATA:
        for lv in LEVELS:
            rs = cell[(H, s, lv)]
            if not ok(rs): P(f'| {s} | {lv} | 0 | ' + ' | '.join('-' for _ in range(9)) + ' |'); continue
            n, t = power(rs)
            vals = [f"{rate(rs, lambda r, l=l: r[f'c_{l}']):.3f}" for l in LAYERS]
            P(f'| {s} | {lv} | {n} / {t} | ' + ' | '.join(vals) + f" | {rate(rs, lambda r: r['dna128_t1']):.3f} |")
    P('\\* dispA (2 rows) and dispB (6 rows) are below the 8-row floor: descriptive only.')
    P('\nno_fit counts (forger found no acceptable proposal in 200), headline: ' + str({(s, lv): sum(r['status'] == 'no_fit' for r in cell[(H, s, lv)]) for s in STRATA for lv in LEVELS if any(r['status'] != 'ok' for r in cell[(H, s, lv)])}))
    P('\n## Other densities (r = 1): base / dispC / chain / base+dispC / all')
    for d in DENS:
        for s in STRATA:
            rs = cell[(d, s, 1)]
            if ok(rs): P(f"- {d} {s}: n {power(rs)} | " + ' / '.join(f"{rate(rs, lambda r, l=l: r[f'c_{l}']):.3f}" for l in ('base', 'dispC', 'chain', 'base+dispC', 'all')))
    P('\n## Kind V (altered parentage) at headline: DNA-vs-register catch by K (trio, t = 1)')
    for lv in LEVELS:
        rs = cell[(H, 'V', lv)]
        if ok(rs): P(f'- level {lv}: ' + ', '.join(f"K={K} {rate(rs, lambda r, K=K: r[f'dna{K}_t1']):.3f}" for K in KS))
    rowsV = collections.Counter(x for r in ok(cell[(H, 'V', 1)]) for x in r['disp_rows'])
    P(f'- dispensation rows fired by r = 1 kind-V fakes (headline): {dict(rowsV)}')
    # ---------------- F7
    P('\n## F7 (CONJECTURE): combined_dispensations raise r = 1 rules-only catch of topological fakes (V and/or IIIn) by >= 0.05 '
      '(point) with paired lower 95% bound > 0, while kind I stays 0.000')
    f7 = {}
    for s in ('V', 'IIIn'):
        rs = cell[(H, s, 1)]
        if not testable(rs): f7[s] = 'NOT-TESTABLE'; P(f'- {s}: NOT-TESTABLE {power(rs)}'); continue
        pt, ci = boot([rs, rs], [lambda r: r['c_base+dispC'], lambda r: r['c_base']], lambda a, b: a - b)
        f7[s] = 'PASS' if (pt >= 0.05 and ci[0] > 0) else 'FAIL'
        P(f"- {s}: base {rate(rs, lambda r: r['c_base']):.3f}, base+dispC {rate(rs, lambda r: r['c_base+dispC']):.3f}; increment {fci(pt, ci)}; per-seed dispC {per_seed(rs, lambda r: r['c_dispC'])} -> {f7[s]}")
    kI = rate(cell[(H, 'I', 1)], lambda r: r['c_dispC'])
    P(f'- kind I r = 1 dispC catch: {kI:.3f} (DERIVED 0; must be 0.000)')
    topo = 'PASS' if 'PASS' in f7.values() else ('NOT-TESTABLE' if all(v == 'NOT-TESTABLE' for v in f7.values()) else 'FAIL')
    V['F7'] = dict(per_stratum=f7, kindI=kI, verdict=('SURVIVED' if topo == 'PASS' and kI == 0 else ('NOT-TESTABLE' if topo == 'NOT-TESTABLE' else 'KILLED')))
    # sensitivity
    for key, lab in (('c_dispC_no_m025', 'without contested m025'), ('c_dispC_altm019', 'm019 coded as first cousins (Historian gloss)')):
        rs = cell[(H, 'V', 1)]
        pt, ci = boot([rs, rs], [lambda r, k=key: int(r['c_base'] or r[k]), lambda r: r['c_base']], lambda a, b: a - b)
        ch = (pt >= 0.05 and ci[0] > 0) != (f7.get('V') == 'PASS')
        P(f'- sensitivity V, {lab}: increment {fci(pt, ci)} -> verdict {"CHANGES" if ch else "unchanged"}')
        V['F7'][f'sens_{key}'] = dict(pt=pt, ci=ci, changes=bool(ch))
    P(f"F7: **{V['F7']['verdict']}**")
    # ---------------- F8
    P('\n## F8 (CONJECTURE): age-chain rules raise r = 1 rules-only catch of kind I above 0 (point > 0 and lower 95% bound > 0)')
    rs = cell[(H, 'I', 1)]
    if not testable(rs): V['F8'] = 'NOT-TESTABLE'; P('- NOT-TESTABLE')
    else:
        pt, ci = boot([rs, rs], [lambda r: r['c_base+chain'], lambda r: r['c_base']], lambda a, b: a - b)
        V['F8'] = 'SURVIVED' if (pt > 0 and ci[0] > 0) else 'KILLED'
        P(f"- kind I r = 1: base {rate(rs, lambda r: r['c_base']):.3f}, base+chain {rate(rs, lambda r: r['c_base+chain']):.3f}, increment {fci(pt, ci)}; n/targets {power(rs)}")
        for d in ('nosupp', 'recdecay'):
            r2 = cell[(d, 'I', 1)]
            if ok(r2): P(f"- descriptive {d}: chain {rate(r2, lambda r: r['c_chain']):.3f} (n/targets {power(r2)})")
        for lv in (2, 3):
            P(f"- descriptive headline r = {lv}: chain {rate(cell[(H, 'I', lv)], lambda r: r['c_chain']):.3f}")
        P(f"- descriptive kind V r = 1 chain: {rate(cell[(H, 'V', 1)], lambda r: r['c_chain']):.3f}")
    P(f"F8: **{V['F8']}**")
    # ---------------- F6
    P('\n## Kind IV (misattributed paternity), DNA-vs-register trio check, error-free markers')
    P('| K | IV-unrelated | IV-brother | difference (paired, cluster over children) | outbred analytic unrel / brother | single-parent unrel / brother | t=2 unrel / brother |')
    P('|---|---|---|---|---|---|---|')
    U = cell[('dna', 'IV-unrelated', 'careful')]; Bc = cell[('dna', 'IV-brother', 'careful')]
    f6 = {}
    for K in KS:
        pt, ci = boot([U, Bc], [lambda r, K=K: r[f'dna{K}_t1'], lambda r, K=K: r[f'dna{K}_t1']], lambda a, b: a - b)
        f6[K] = dict(u=rate(U, lambda r, K=K: r[f'dna{K}_t1']), b=rate(Bc, lambda r, K=K: r[f'dna{K}_t1']), d=pt, ci=ci)
        P(f"| {K} | {f6[K]['u']:.3f} | {f6[K]['b']:.3f} | {fci(pt, ci)} | {1 - (1 - E_TRIO_UNREL) ** K:.3f} / {1 - (1 - E_TRIO_BRO) ** K:.3f} | "
          f"{rate(U, lambda r, K=K: r[f'dnasingle{K}']):.3f} / {rate(Bc, lambda r, K=K: r[f'dnasingle{K}']):.3f} | "
          f"{rate(U, lambda r, K=K: r[f'dna{K}_t2']):.3f} / {rate(Bc, lambda r, K=K: r[f'dna{K}_t2']):.3f} |")
    P(f'power: unrelated {power(U)}, brother {power(Bc)}; per-seed median [IQR] K=20: unrelated {per_seed(U, lambda r: r["dna20_t1"])}, brother {per_seed(Bc, lambda r: r["dna20_t1"])}')
    # empirical per-marker rate (from first-inconsistency positions, geometric MLE over K <= 128)
    for nm, rs in (('unrelated', U), ('brother', Bc)):
        fi = [r['first_incons'] for r in ok(rs)]; caught = [x for x in fi if x > 0]
        tot = sum(caught) + 128 * sum(1 for x in fi if x < 0)
        P(f'- empirical per-marker trio exclusion ({nm}, geometric MLE from first inconsistent marker, censored at 128): {len(caught) / tot:.4f}')
    if not (testable(U) and testable(Bc)): V['F6'] = 'NOT-TESTABLE'
    else:
        sub = {K: (f6[K]['d'] >= 0.10 and f6[K]['ci'][0] > 0) for K in (16, 20, 32)}
        sat = f6[128]['u'] > 0.99 and f6[128]['b'] > 0.99
        V['F6'] = dict(sub={str(k): v for k, v in sub.items()}, saturation128=sat,
                       verdict='SURVIVED' if all(sub.values()) and sat else ('MIXED' if any(sub.values()) else 'KILLED'))
        P(f'- F6 sub-criteria (diff >= 0.10 and lower bound > 0): {sub}; K=128 both > 0.99: {sat}')
    P(f"F6: **{V['F6'] if isinstance(V['F6'], str) else V['F6']['verdict']}**  (MIXED = some but not all of K = 16, 20, 32 pass)")
    # ---------------- F9 + background + epsilon
    P('\n## Background channel-disagreement floor (honest_error arm: 1% misattributed paternity per child, 46 children, unforged archive)')
    Hn = cell[('dna', 'honest', 'tree')]; nt = len(Hn)
    pnp = float(np.mean([r['n_np'] > 0 for r in Hn]))
    P(f'trees: {nt}; share with >= 1 misattributed child: {pnp:.3f} (theory 1 - 0.99^46 = {1 - 0.99 ** 46:.3f})')
    for K in KS:
        pt, ci = boot([Hn], [lambda r, K=K: r[f'dna{K}_t1']], lambda a: a)
        th = 1 - (1 - P_NP * (1 - (1 - E_TRIO_UNREL) ** K)) ** N_KIDS
        P(f'- K = {K}: trees with >= 1 DNA-vs-register discrepancy {fci(pt, ci)} (outbred theory {th:.3f}); per-seed {per_seed(Hn, lambda r, K=K: r[f"dna{K}_t1"])}')
    pt, ci = boot([Hn], [lambda r: r['dna128_t1']], lambda a: a)
    V['F9'] = dict(pt=pt, ci=ci, verdict=('NOT-TESTABLE' if nt < FLOOR_N else ('SURVIVED' if pt >= 0.30 else 'KILLED')))
    P(f"F9 (K = 128 share >= 0.30): **{V['F9']['verdict']}** ({fci(pt, ci)}). Label: background rate of channel disagreement in an unforged archive, NOT a false-alarm rate.")
    P('\n## True false alarms from genotyping error (biologically accurate record)')
    for eps in ('0.01', '0.05'):
        E = cell[('dna', f'eps{eps}', 'tree')]
        for t in (1, 2, 3):
            P(f'- eps = {eps}, tolerance t = {t}: trees flagged ' + ', '.join(f"K={K} {rate(E, lambda r, K=K, t=t: r[f'dna{K}_t{t}']):.3f}" for K in KS)
              + '; per-child ' + ', '.join(f"K={K} {rate(E, lambda r, K=K, t=t: r[f'frac_child{K}_t{t}']):.4f}" for K in KS))
    P('- eps = 0 control: the honest-arm trees without misattribution show ' +
      str(sum(r['dna128_t1'] for r in Hn if r['n_np'] == 0)) + f' flags in {sum(1 for r in Hn if r["n_np"] == 0)} trees -> {r3(sum(1 for r in Hn if r["n_np"] == 0))}')
    open(outp + 'analysis_output.md', 'w').write('\n'.join(L) + '\n'); json.dump(V, open(outp + 'verdicts.json', 'w'), indent=1, default=str)
    print('\n'.join(L))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '')
