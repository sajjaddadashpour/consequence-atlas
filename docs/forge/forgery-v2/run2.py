"""Scored run driver (forgery-v2).  Tasks: (seed, density) for the rules part; (seed, 'dna') for kinds IV, honest-error
and genotyping-error arms.  Scored seeds 60..79 (fresh: archive-depth v1 0-19, v2 20-39, forgery-v1 40-59).
usage: python run2.py OUT.jsonl [a-b] [workers] [--blind]   (--blind: write nothing but row counts; non-scored seeds 900+)"""
import json, sys, time, traceback, gzip
from multiprocessing import Pool
import numpy as np
import v1link
from v1link import AR, FG, real
import rules2 as R, forge2 as F2, genos as G

SEEDS = list(range(60, 80)); DENSITIES = ('headline', 'nosupp', 'recdecay'); BUDGET = 3600
TOLS = (1, 2, 3); REP_H = 50; REP_E = 50; P_NP = 0.01; EPSS = (0.01, 0.05)
ROWS = R.load_disp()
ALT_ENC = dict(R.ENCODING); ALT_ENC['m019_manuel_i_maria_aragon'] = R.ALT_M019
ROWS_ALT = R.load_disp(ALT_ENC)


def run_one(args):
    seed, what = args
    try:
        rows = _dna(seed) if what == 'dna' else _rules(seed, what)
        return dict(seed=seed, task=what, rows=rows)
    except Exception:
        return dict(seed=seed, task=what, error=traceback.format_exc())


def dna_flags(prefix, counts, sing=None):
    out = {}
    for K in G.KS:
        for t in TOLS: out[f'{prefix}{K}_t{t}'] = G.flag(counts, K, t)
        if sing is not None: out[f'{prefix}single{K}'] = G.flag(sing, K, 1)
    return out


def _rules(seed, density):
    D = real.data(density); lost = real.lost_for(density, D, seed); a = real.build_arch(D, lost)
    Dh = real.data('headline'); ah = real.build_arch(Dh); span = FG.span_of(ah)
    M = real.H.Markers(Dh, seed); Gn = G.Geno(Dh, M); g = Gn.geno()
    return core(a, list(D.children), span, g, Dh.gi, seed, density)


def core(a, children, span, g, gi, seed, density, check_baseline=True):
    V0 = R.all_violations(a, ROWS); adj = AR.adjacency(a)
    if check_baseline: assert not V0, V0                       # LOCK: unforged archive has 0 violations in every layer
    assert not R.disp_violations(a, ROWS_ALT)
    base_dna, _ = G.register_check(a, gi, g)
    assert G.flag(base_dna, 128, 1) == 0                       # true record + error-free markers: 0 DNA-register flags
    Tg = F2.targets_all(a, children)
    memo = {}

    def evaluate(edits, T):
        key = repr(edits)
        if key in memo: return memo[key]
        forged = F2.apply2(a, edits); Vf = R.all_violations(forged, ROWS)
        new = {c: sc for c, sc in Vf.items() if c not in V0}
        r = dict(n_new=len(new), types=sorted({c.split('|')[0] + ':' + c.split('|')[1] for c in new}))
        for L, ls in R.LAYERS.items():
            sel = {c: sc for c, sc in new.items() if R.layer_of(c) in ls}
            r[f'c_{L}'] = int(bool(sel))
            r[f'rad_{L}'] = max((AR.scope_radius(adj, T, sc) for sc in sel.values()), default=-1) if T else -1
        # contested-row sensitivity: dispC without m025
        r['c_dispC_no_m025'] = int(any(R.layer_of(c) in ('dispA', 'dispB') and not c.endswith(R.CONTESTED_IN_SET[0]) for c in new))
        # m019 ALT encoding sensitivity
        alt = {c for c in R.disp_violations(forged, ROWS_ALT)}
        r['c_dispC_altm019'] = int(bool(alt))
        r['disp_rows'] = sorted({c.split('|')[2] for c in new if R.layer_of(c) in ('dispA', 'dispB')})
        cnt, sing = G.register_check(forged, gi, g)
        r.update(dna_flags('dna', cnt))
        memo[key] = r; return r

    rows = []
    for stratum in F2.STRATA:
        tl = Tg[stratum]
        if stratum == 'IIa': jobs = [(j, {}) for j in range(FG.N_IIA)]
        elif stratum == 'IIb': jobs = [(i * FG.REP_IIB + k, t) for i, t in enumerate(tl) for k in range(FG.REP_IIB)]
        else: jobs = list(enumerate(tl))
        for j, tgt in jobs:
            memo.clear()
            res = F2.generate(a, adj, V0, span, stratum, tgt, seed, density, j, ROWS)
            if stratum == 'V': tk = f"{tgt['x']}|{tgt['role']}"
            else: tk = (tgt.get('y') or tgt.get('z') or ('|'.join(tgt['pair']) if 'pair' in tgt else None))
            for level, rec in sorted(res.items(), key=lambda kv: str(kv[0])):
                row = dict(seed=seed, density=density, stratum=stratum, job=j, level=level, status=rec['status'], tried=rec['tried'])
                row['target'] = tk if tk else '|'.join(rec['T'])
                if rec['status'] == 'ok':
                    row.update(evaluate(rec['edits'], rec['T'])); row['edits'] = repr(rec['edits'])[:200]
                rows.append(row)
            rows.append(dict(seed=seed, density=density, stratum=stratum, job=j, level='CTRL', status='ok', tried=0,
                             target=tk or '', **evaluate([], ())))
    return rows


def _dna(seed):
    Dh = real.data('headline'); M = real.H.Markers(Dh, seed)
    return dna_core(Dh, M, real.build_arch(Dh), seed)


def dna_core(Dh, M, a, seed):
    Gn = G.Geno(Dh, M); hap0 = Gn.haps(); g0 = hap0.sum(1).astype(np.int8); gi = Dh.gi
    kids = set(Dh.children); rows = []
    base, _ = G.register_check(a, gi, g0, children=kids); assert G.flag(base, 128, 1) == 0
    # kind IV: one forgery per (target child, arm) per seed
    for j, x in enumerate(sorted(kids)):
        f = Dh.rec[x][0]
        for arm, code in (('IV-unrelated', 1), ('IV-brother', 2)):
            rng = np.random.default_rng([F2.MASTER2, 21, seed, j, code])
            src = G.unrelated_source(Gn.K, rng) if arm == 'IV-unrelated' else G.brother_source(Gn, hap0, f, rng)
            g = Gn.geno({x: src})
            cnt, sing = G.register_check(a, gi, g, children=kids)
            others = int(any(v[-1] > 0 for c, v in cnt.items() if c != x))
            rows.append(dict(seed=seed, task='dna', stratum=arm, target=x, level='careful', status='ok',
                             father_founder=int(Dh.rec.get(f) is None), others_flagged=others,
                             first_incons=int(np.argmax(cnt[x] > 0) + 1) if cnt[x][-1] > 0 else -1,
                             **dna_flags('dna', cnt, sing)))
    # honest-error arm: 1% misattributed paternity per child (46 children), unforged archive
    for rep in range(REP_H):
        rng = np.random.default_rng([F2.MASTER2, 31, seed, rep])
        u = rng.random(len(kids)); ov = {}
        for x, uu in zip(sorted(kids), u):
            if uu < P_NP: ov[x] = G.unrelated_source(Gn.K, rng)
        g = Gn.geno(ov) if ov else g0
        cnt, _ = G.register_check(a, gi, g, children=kids)
        det = {K: sum(1 for x in ov if cnt[x][K - 1] > 0) for K in G.KS}
        rows.append(dict(seed=seed, task='dna', stratum='honest', target=f'{seed}|{rep}', level='tree', status='ok',
                         n_np=len(ov), **{f'n_det{K}': det[K] for K in G.KS}, **dna_flags('dna', cnt)))
    # genotyping-error arm: biologically accurate record, error eps per (person, marker)
    for ei, eps in enumerate(EPSS):
        for rep in range(REP_E):
            rng = np.random.default_rng([F2.MASTER2, 41, seed, rep, ei])
            g = G.with_errors(g0, eps, rng)
            cnt, _ = G.register_check(a, gi, g, children=kids)
            pc = {f'frac_child{K}_t{t}': float(np.mean([v[K - 1] >= t for v in cnt.values()])) for K in G.KS for t in TOLS}
            rows.append(dict(seed=seed, task='dna', stratum=f'eps{eps}', target=f'{seed}|{rep}', level='tree', status='ok',
                             **dna_flags('dna', cnt), **pc))
    return rows


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]; blind = '--blind' in sys.argv
    out = args[0]
    seeds = SEEDS if len(args) < 2 else list(range(int(args[1].split('-')[0]), int(args[1].split('-')[1]) + 1))
    workers = int(args[2]) if len(args) > 2 else 7
    tasks = [(s, 'dna') for s in seeds] + [(s, d) for s in seeds for d in DENSITIES]
    start = time.time(); log = dict(start=time.strftime('%Y-%m-%d %H:%M:%S %Z'), seeds=seeds, tasks=len(tasks), blind=blind); done = 0
    fo = None if blind else gzip.open(out, 'wt')
    with Pool(workers) as pool:
        it = pool.imap_unordered(run_one, tasks)
        while True:
            try: rec = it.next(timeout=max(1, BUDGET - (time.time() - start)))
            except StopIteration: break
            except Exception as e: print('BUDGET stop', repr(e)); log['budget_stop'] = True; pool.terminate(); break
            done += 1
            if 'error' in rec: print('task', rec['seed'], rec['task'], 'ERROR\n', rec['error'], flush=True)
            else: print('task', rec['seed'], rec['task'], 'rows', len(rec['rows']), f'{time.time() - start:.0f}s', flush=True)
            if fo is not None: fo.write(json.dumps(rec) + '\n'); fo.flush()
    if fo is not None: fo.close()
    log.update(end=time.strftime('%Y-%m-%d %H:%M:%S %Z'), done=done, elapsed=time.time() - start)
    if not blind: json.dump(log, open(out.replace('.jsonl.gz', '_runlog.json'), 'w'), indent=1)
    print('DONE', done, f'{time.time() - start:.0f}s')
