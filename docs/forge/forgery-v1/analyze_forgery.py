"""Analysis (LOCK sec 6-8).  usage: python analyze_forgery.py RESULTS.jsonl [out_prefix]
Catch layers per forgery:  rule (any NEW violated constraint, baseline = 0), emptyK (a child's candidate set becomes
empty at K markers; K=0 = records only), copy (independent copy contradicts the forged record).
catch_in(K) = rule OR emptyK  (in-archive; HEADLINE K = 128);  catch_all = catch_in(K) OR copy(T=521).
Silent corruption (in-archive) = some child that was UT at K becomes W or N, and NOT catch_in(K).
Bootstrap: cluster bootstrap over targets, B = 2000, RNG [20261128, 11].  Power floor: >= 30 scorable forgeries AND >= 8
distinct targets per cell, else NOT-TESTABLE."""
import json, sys, collections
import numpy as np

B_BOOT = 2000; FLOOR_N = 30; FLOOR_T = 8; K_HEAD = 128; T_HEAD = 521
LEVELS = ('R', 0, 1, 2, 3); STRATA = ('I', 'IIa', 'IIb', 'IIIn', 'IIIl'); DENS = ('headline', 'nosupp', 'recdecay')
RNG = np.random.default_rng([20261128, 11])


def load(fn):
    rows = []
    for l in open(fn):
        t = json.loads(l)
        assert 'error' not in t, t['error']
        rows += t['rows']
    return rows


def metric(r, name):
    if name == 'rule': return r['rule']
    if name.startswith('empty'): return r[name]
    if name == 'catch_in': return int(r['rule'] or r[f'empty{K_HEAD}'])
    if name == 'catch_in0': return int(r['rule'] or r['empty0'])
    if name == 'catch_all': return int((r['rule'] or r[f'empty{K_HEAD}']) or r[f'copy{T_HEAD}'])
    if name == 'copy': return r[f'copy{T_HEAD}']
    if name == 'pcopy': return r[f'pcopy{T_HEAD}']
    if name == 'sc_any': return int(r[f'sc_any{K_HEAD}'] and not (r['rule'] or r[f'empty{K_HEAD}']))
    if name == 'sc_wrong': return int(r[f'sc_wrong{K_HEAD}'] and not (r['rule'] or r[f'empty{K_HEAD}']))
    if name.startswith('sc_any@'):
        K = int(name.split('@')[1]); return int(r[f'sc_any{K}'] and not (r['rule'] or r[f'empty{K}']))
    if name.startswith('sc_wrong@'):
        K = int(name.split('@')[1]); return int(r[f'sc_wrong{K}'] and not (r['rule'] or r[f'empty{K}']))
    if name.startswith('catch_in@'):
        K = int(name.split('@')[1]); return int(r['rule'] or r[f'empty{K}'])
    raise KeyError(name)


def cluster_key(r):
    return (r['stratum'], r['target']) if r['stratum'] != 'IIa' else (r['stratum'], r['seed'], r['job'])


class Cells:
    def __init__(self, rows):
        self.cell = collections.defaultdict(list)
        for r in rows:
            self.cell[(r['density'], r['stratum'], r['level'], r['access'])].append(r)

    def ok(self, key): return [r for r in self.cell.get(key, []) if r['status'] == 'ok']

    def power(self, key):
        ok = self.ok(key); return len(ok), len({r['target'] for r in ok})

    def testable(self, key):
        n, t = self.power(key); return n >= FLOOR_N and t >= FLOOR_T

    def arrays(self, key, name, universe):
        s = np.zeros(len(universe)); c = np.zeros(len(universe)); idx = {k: i for i, k in enumerate(universe)}
        for r in self.ok(key):
            i = idx[cluster_key(r)]; s[i] += metric(r, name); c[i] += 1
        return s, c

    def rate(self, key, name):
        ok = self.ok(key)
        return float(np.mean([metric(r, name) for r in ok])) if ok else float('nan')

    def boot(self, keys, names, fn):
        """paired cluster bootstrap over the union of clusters of the given cells; fn(rates...) -> statistic."""
        univ = sorted({cluster_key(r) for k in keys for r in self.ok(k)}, key=str)
        A = [self.arrays(k, n, univ) for k, n in zip(keys, names)]
        pt = fn(*[a[0].sum() / max(a[1].sum(), 1) for a in A])
        draws = []
        for _ in range(B_BOOT):
            ii = RNG.integers(0, len(univ), len(univ))
            draws.append(fn(*[a[0][ii].sum() / max(a[1][ii].sum(), 1) for a in A]))
        d = np.array(draws, float); d = d[np.isfinite(d)]
        return pt, (float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))) if len(d) else (float('nan'),) * 2

    def boot_indep(self, k1, n1, k2, n2, fn):
        """independent cluster bootstrap of two cells (different cluster universes), statistic fn(rate1, rate2)."""
        u1 = sorted({cluster_key(r) for r in self.ok(k1)}, key=str); u2 = sorted({cluster_key(r) for r in self.ok(k2)}, key=str)
        a1 = self.arrays(k1, n1, u1); a2 = self.arrays(k2, n2, u2)
        pt = fn(a1[0].sum() / a1[1].sum(), a2[0].sum() / a2[1].sum()); dr = []
        for _ in range(B_BOOT):
            i1 = RNG.integers(0, len(u1), len(u1)); i2 = RNG.integers(0, len(u2), len(u2))
            dr.append(fn(a1[0][i1].sum() / a1[1][i1].sum(), a2[0][i2].sum() / a2[1][i2].sum()))
        return pt, (float(np.percentile(dr, 2.5)), float(np.percentile(dr, 97.5)))


def fmt(x): return 'nan' if x != x else f'{x:.3f}'
def fci(pt, ci): return f'{fmt(pt)} [{fmt(ci[0])}, {fmt(ci[1])}]'
def rateci(C, key, name):
    pt, ci = C.boot([key], [name], lambda a: a); return fci(pt, ci)


def combine(vs):
    vs = [v for v in vs if v != 'NOT-TESTABLE']
    if not vs: return 'NOT-TESTABLE'
    if all(v == 'SURVIVED' for v in vs): return 'SURVIVED'
    if all(v == 'KILLED' for v in vs): return 'KILLED'
    return 'MIXED'


def main(fn, outp):
    rows = load(fn); C = Cells(rows); L = []; V = {}
    P = lambda s='': L.append(s)
    P(f'# forgery-v1 analysis output ({fn}); {len(rows)} rows; K_HEAD = {K_HEAD}; T_HEAD = {T_HEAD}; B = {B_BOOT}')
    # ---- run integrity
    seeds = sorted({r['seed'] for r in rows}); P(f'seeds scored: {seeds[0]}..{seeds[-1]} (n={len(seeds)})')
    ctrl = [r for r in rows if r['level'] == 'CTRL']
    bad = [r for r in ctrl if r['rule'] or any(r[f'empty{K}'] or r[f'sc_any{K}'] for K in (0, 51, 128, 400)) or r[f'copy{T_HEAD}']]
    P(f'TRUE-RECORD CONTROL: {len(ctrl)} re-inserted true records, false alarms (any layer) = {len(bad)} ({len(bad)/max(1,len(ctrl)):.4f})')
    V['control_false_alarms'] = dict(n=len(ctrl), false=len(bad))
    # ---- headline table
    P('\n## Cell table (headline density; access = 0).  n = scorable forgeries / distinct targets; no_fit = share of generated forgeries with no accepted fake')
    P('| stratum | level | n/targets | no_fit | rule | empty0 | empty128 | catch_in (rule or empty128) | copy521 (obs / analytic) | catch_all | SC_any@128 | SC_wrong@128 | SC_any@51 | SC_any@0 | max scope radius of new violations |')
    P('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for s in STRATA:
        for lv in LEVELS:
            key = ('headline', s, lv, 0); allr = C.cell.get(key, [])
            if not allr: continue
            n, t = C.power(key); nf = 1 - n / len(allr)
            if n == 0: P(f'| {s} | {lv} | 0/0 | {nf:.2f} | - | - | - | - | - | - | - | - | - | - | - |'); continue
            nt = '' if C.testable(key) else ' **(below floor: NOT-TESTABLE)**'
            ok = C.ok(key); rad = max(r['rad'] for r in ok)
            P(f"| {s} | {lv} | {n}/{t}{nt} | {nf:.2f} | {rateci(C,key,'rule')} | {fmt(C.rate(key,'empty0'))} | {rateci(C,key,'empty'+str(K_HEAD))} | {rateci(C,key,'catch_in')} | "
              f"{fmt(C.rate(key,'copy'))} / {fmt(C.rate(key,'pcopy'))} | {rateci(C,key,'catch_all')} | {rateci(C,key,'sc_any')} | {fmt(C.rate(key,'sc_wrong'))} | {fmt(C.rate(key,'sc_any@51'))} | {fmt(C.rate(key,'sc_any@0'))} | {rad} |")
    # ---- marker-access
    P('\n## Forger with marker access (access = 1): catch_in, scorable forgeries, no-fit / access-reject share')
    P('| density | stratum | level | n/targets | status counts | catch_in | SC_any@128 |'); P('|---|---|---|---|---|---|---|')
    for d in DENS:
        for s in STRATA:
            for lv in (0, 1):
                key = (d, s, lv, 1)
                if key not in C.cell: continue
                n, t = C.power(key); st = dict(collections.Counter(r['status'] for r in C.cell[key]))
                flag = '' if C.testable(key) else ' (NOT-TESTABLE)'
                P(f"| {d} | {s} | {lv} | {n}/{t}{flag} | {st} | {fmt(C.rate(key,'catch_in')) if n else '-'} | {fmt(C.rate(key,'sc_any')) if n else '-'} |")
    # ---- density table
    P('\n## Density rows (access 0): catch_in by level')
    P('| density | stratum | level | n/targets | catch_in | catch_in@0 (records only) | SC_any@128 |'); P('|---|---|---|---|---|---|---|')
    for d in DENS:
        for s in STRATA:
            for lv in LEVELS:
                key = (d, s, lv, 0); n, t = C.power(key)
                if n: P(f"| {d} | {s} | {lv} | {n}/{t}{'' if C.testable(key) else ' (NOT-TESTABLE)'} | {rateci(C,key,'catch_in')} | {fmt(C.rate(key,'catch_in0'))} | {fmt(C.rate(key,'sc_any'))} |")
    # ---- marker-budget sweep, headline, careful r=1
    P('\n## Marker-budget sweep (headline, level 1, access 0): catch_in@K and SC_any@K')
    P('| stratum | ' + ' | '.join(f'catch_in@{K}' for K in (0, 51, 128, 400)) + ' | ' + ' | '.join(f'SC_any@{K}' for K in (0, 51, 128, 400)) + ' | ' + ' | '.join(f'SC_wrong@{K}' for K in (0, 51, 128, 400)) + ' |')
    P('|---|' + '---|' * 12)
    for s in STRATA:
        key = ('headline', s, 1, 0)
        if C.power(key)[0]:
            P(f'| {s} | ' + ' | '.join(fmt(C.rate(key, f'catch_in@{K}')) for K in (0, 51, 128, 400)) + ' | ' + ' | '.join(fmt(C.rate(key, f'sc_any@{K}')) for K in (0, 51, 128, 400)) + ' | ' + ' | '.join(fmt(C.rate(key, f'sc_wrong@{K}')) for K in (0, 51, 128, 400)) + ' |')
    # ---- copy half-life sweep
    P('\n## Independent-copy half-life sweep (headline, level 1, access 0): observed copy catch and analytic expectation')
    P('| stratum | ' + ' | '.join(f'obs T={t} / analytic' for t in (260, 521, 1042)) + ' |'); P('|---|---|---|---|')
    for s in STRATA:
        key = ('headline', s, 1, 0); ok = C.ok(key)
        if ok: P(f'| {s} | ' + ' | '.join(f"{np.mean([r[f'copy{t}'] for r in ok]):.3f} / {np.mean([r[f'pcopy{t}'] for r in ok]):.3f}" for t in (260, 521, 1042)) + ' |')

    # ---- derived-null verification
    P('\n## DERIVED-NULL verification (LOCK sec 5): in-archive layers must be 0 where scope/inference arguments say so')
    dn = []
    for d in DENS:
        for s in ('I', 'IIa', 'IIb'):
            for lv in (1, 2, 3):
                for ac in (0, 1):
                    ok = C.ok((d, s, lv, ac)); dn.append((d, s, lv, ac, len(ok), sum(r['rule'] + r['empty0'] + r['empty128'] + r['empty400'] + r['empty51'] for r in ok)))
        for s in ('IIa', 'IIb'):
            for lv in LEVELS:
                for ac in (0, 1):
                    ok = C.ok((d, s, lv, ac)); dn.append((d, s, lv, ac, len(ok), sum(r['empty0'] + r['empty51'] + r['empty128'] + r['empty400'] + sum(r[f'sc_any{K}'] for K in (0, 51, 128, 400)) for r in ok)))
        for s in ('IIIn', 'IIIl'):
            for lv in (1, 2, 3):
                ok = C.ok((d, s, lv, 0)); dn.append((d, s, lv, 0, len(ok), sum(r['rule'] for r in ok)))
        ok = C.ok((d, 'IIIl', 1, 0)); dn.append((d, 'IIIl', 1, 0, len(ok), sum(r['empty400'] + r['empty128'] + r['empty51'] + r['empty0'] + sum(r[f'sc_any{K}'] for K in (0, 51, 128, 400)) for r in ok)))
    viol = [x for x in dn if x[5]]
    P(f'checked {len(dn)} (density, stratum, level, access) groups; groups with a non-zero count where the derivation says 0: {len(viol)}')
    for x in viol: P('  DERIVATION VIOLATED:', x)
    V['derived_null_violations'] = [list(map(str, x)) for x in viol]
    maxrad = max((r['rad'] for r in rows if r['status'] == 'ok'), default=-1)
    P(f'max scope radius over ALL new violated constraints in ALL forgeries: {maxrad} (the locked rule set has no constraint whose scope reaches beyond radius 1 of a single forged record; r = 2, 3 are therefore identical to r = 1 for the rule layer, DERIVED)')
    V['max_scope_radius'] = int(maxrad)

    # ---- predictions
    H = 'headline'
    P('\n## PREDICTIONS (all CONJECTURE; thresholds fixed in LOCK sec 6)')
    # F1
    P('\n### F1  random fakes caught >= 3x more often than careful (r = 1): in-archive catch_in; SURVIVED iff ratio >= 3 (or r1 = 0 < R) AND paired-bootstrap lower bound of (R - r1) > 0')
    f1 = {}
    for s in ('I', 'IIa', 'IIb', 'IIIn'):
        kR, k1 = (H, s, 'R', 0), (H, s, 1, 0)
        if not (C.testable(kR) and C.testable(k1)): f1[s] = 'NOT-TESTABLE'; P(f'- {s}: NOT-TESTABLE (power floor)'); continue
        d_pt, d_ci = C.boot([kR, k1], ['catch_in', 'catch_in'], lambda a, b: a - b)
        cR, c1 = C.rate(kR, 'catch_in'), C.rate(k1, 'catch_in')
        ratio_ok = (c1 == 0 and cR > 0) or (c1 > 0 and cR / c1 >= 3)
        f1[s] = 'SURVIVED' if (ratio_ok and d_ci[0] > 0) else 'KILLED'
        P(f'- {s}: catch_in R = {cR:.3f}, r1 = {c1:.3f}, ratio = {"inf" if c1 == 0 and cR > 0 else (fmt(cR/c1) if c1 > 0 else "n/a")}, diff {fci(d_pt, d_ci)} -> **{f1[s]}**')
    V['F1'] = dict(per_stratum=f1, overall=combine(f1.values()))
    P(f'F1 overall: **{V["F1"]["overall"]}**  (null expectation: ratio 1, difference 0)')
    # F2
    P('\n### F2  careful (r = 1, no marker access) in-archive catch < 0.20 (Historian).  Scored only where the null is not derived 0 (IIIn); I, IIa, IIb are DERIVED-NULL (listed, not scored)')
    f2 = {}
    for s in STRATA:
        key = (H, s, 1, 0)
        if s in ('I', 'IIa', 'IIb'):
            P(f"- {s}: DERIVED-NULL (not scored): observed catch_in {rateci(C, key, 'catch_in') if C.power(key)[0] else 'n/a'}"); continue
        if not C.testable(key): f2[s] = 'NOT-TESTABLE'; P(f'- {s}: NOT-TESTABLE (n/targets {C.power(key)})'); continue
        c = C.rate(key, 'catch_in'); f2[s] = 'SURVIVED' if c < 0.2 else 'KILLED'
        P(f"- {s}: catch_in {rateci(C, key, 'catch_in')} -> **{f2[s]}**")
    V['F2'] = dict(per_stratum=f2, overall=combine(f2.values()))
    P(f'F2 overall: **{V["F2"]["overall"]}**  (null expectation: forger knowledge irrelevant, catch(r=1) = catch(R))')
    # F3
    P('\n### F3  silent corruption > 0 for careful fakes (r = 1, in-archive, K = 128): SURVIVED iff SC_any lower 95% bound > 0.  Scored on I and IIIn; IIa, IIb, IIIl DERIVED-NULL (inference unaffected)')
    f3 = {}
    for s in STRATA:
        key = (H, s, 1, 0)
        if s in ('IIa', 'IIb', 'IIIl'):
            P(f"- {s}: DERIVED-NULL (not scored): observed SC_any {fmt(C.rate(key,'sc_any')) if C.power(key)[0] else 'n/a'}"); continue
        if not C.testable(key): f3[s] = 'NOT-TESTABLE'; P(f'- {s}: NOT-TESTABLE'); continue
        pt, ci = C.boot([key], ['sc_any'], lambda a: a); pw, cw = C.boot([key], ['sc_wrong'], lambda a: a)
        npos = sum(metric(r, 'sc_any') for r in C.ok(key)); f3[s] = 'SURVIVED' if ci[0] > 0 else 'KILLED'
        P(f'- {s}: SC_any {fci(pt, ci)} ({npos} forgeries with SC), SC_wrong {fci(pw, cw)} -> **{f3[s]}**')
    V['F3'] = dict(per_stratum=f3, overall=combine(f3.values()))
    P(f'F3 overall: **{V["F3"]["overall"]}**  (null expectation: 0)')
    # F4
    P('\n### F4  detection rises with record density: random fakes (level R), catch_in headline vs recdecay; SURVIVED iff lower bound of (headline - recdecay) > 0 (strata I, IIa, IIb)')
    f4 = {}
    for s in ('I', 'IIa', 'IIb'):
        k1, k2 = (H, s, 'R', 0), ('recdecay', s, 'R', 0)
        if not (C.testable(k1) and C.testable(k2)): f4[s] = 'NOT-TESTABLE'; P(f'- {s}: NOT-TESTABLE'); continue
        pt, ci = C.boot_indep(k1, 'catch_in', k2, 'catch_in', lambda a, b: a - b)
        f4[s] = 'SURVIVED' if ci[0] > 0 else 'KILLED'
        P(f"- {s}: headline {fmt(C.rate(k1,'catch_in'))} vs recdecay {fmt(C.rate(k2,'catch_in'))}; diff {fci(pt, ci)}; nosupp {fmt(C.rate(('nosupp', s, 'R', 0),'catch_in'))} -> **{f4[s]}**")
    V['F4'] = dict(per_stratum=f4, overall=combine(f4.values()))
    P(f'F4 overall: **{V["F4"]["overall"]}**  (null expectation: difference 0)')
    # F5
    P('\n### F5  (Philosopher) catch falls with r AND stays above 0 at r = 1 through the outer channels (markers, independent copy). (a) point estimates of catch_in non-increasing R >= 0 >= 1 >= 2 >= 3 and paired lower bound of (R - 3) > 0; (b) catch_all(r = 1) lower 95% bound > 0.  Scored on I, IIa, IIb, IIIn (IIIl NOT-TESTABLE if below floor)')
    f5 = {}
    for s in STRATA:
        keys = [(H, s, lv, 0) for lv in LEVELS]
        if not all(C.testable(k) for k in keys): f5[s] = 'NOT-TESTABLE'; P(f'- {s}: NOT-TESTABLE (floor: {[C.power(k) for k in keys][:2]}...)'); continue
        rates = [C.rate(k, 'catch_in') for k in keys]
        mono = all(rates[i] >= rates[i + 1] - 1e-12 for i in range(len(rates) - 1))
        dpt, dci = C.boot([keys[0], keys[4]], ['catch_in', 'catch_in'], lambda a, b: a - b)
        apt, aci = C.boot([keys[2]], ['catch_all'], lambda a: a)
        f5[s] = 'SURVIVED' if (mono and dci[0] > 0 and aci[0] > 0) else 'KILLED'
        P(f"- {s}: catch_in by r = {[round(x,3) for x in rates]} monotone={mono}; (R - r3) {fci(dpt, dci)}; catch_all(r=1) {fci(apt, aci)} -> **{f5[s]}**")
    V['F5'] = dict(per_stratum=f5, overall=combine(f5.values()))
    P(f'F5 overall: **{V["F5"]["overall"]}**  (null expectation: no fall with r; outer channels add 0)')
    open(outp + 'analysis_output.md', 'w').write('\n'.join(L) + '\n'); json.dump(V, open(outp + 'verdicts.json', 'w'), indent=1)
    print('\n'.join(L))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '')
