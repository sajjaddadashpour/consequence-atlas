"""Scored run driver (forgery-v1).  One task = (seed, density).  Seeds 40..59 (fresh: v1 used 0-19, v2 20-39).
usage: python run_forgery.py OUT.jsonl [seeds a-b] [workers]    (non-scored smoke seeds: 900+)"""
import json, sys, time, traceback
from multiprocessing import Pool
import numpy as np
import real, archive as AR, forge_gen as FG, infer as IF

SEEDS = list(range(40, 60)); DENSITIES = ('headline', 'nosupp', 'recdecay'); BUDGET = 3600


def types_of(new): return sorted({c.split('|')[0] for c in new})


def run_one(args):
    seed, density = args
    try:
        return dict(seed=seed, density=density, rows=_run(seed, density))
    except Exception:
        return dict(seed=seed, density=density, error=traceback.format_exc())


def _run(seed, density):
    D = real.data(density); lost = real.lost_for(density, D, seed); a = real.build_arch(D, lost)
    Dh = real.data('headline'); ah = real.build_arch(Dh); span = FG.span_of(ah)
    bm = {p: (None if Dh.binv.get(p) is None else (Dh.binv[p][0] + Dh.binv[p][1]) / 2) for p in Dh.ids}
    bm = {p: v for p, v in bm.items() if v is not None}
    persons = sorted(D.ids); u = np.random.default_rng([FG.MASTER, 9, seed]).random(len(persons))
    surv = IF.copy_survival(persons, bm, u)
    M = real.H.Markers(D, seed); EX = IF.make_ex(D, M)
    children = list(D.children); truth = {x: D.rec[x] for x in children}
    return core(a, children, truth, EX, span, surv, seed, density)


def core(a, children, truth, EX, span, surv, seed, density, check_baseline=True):
    """generic driver: a = base Arch, children/truth/EX = inference inputs, surv = copy survival {T: {person: bool}}."""
    base = IF.outcomes(a, children, truth, EX)
    V0 = AR.violations(a); adj = AR.adjacency(a)
    if check_baseline: assert not V0, V0              # LOCK: baseline archive has zero violations (audited pre-lock)
    Tg = FG.targets(a, set(children))

    def marker_ok(forged, new):
        if len(forged.alive) == len(a.alive) and not any(c.startswith(('L|', 'I1')) for c in new): return True
        fo = IF.outcomes(forged, children, truth, EX)
        return IF.flags_from(base, fo)[f'empty{IF.K_HEAD}'] == 0

    memo = {}

    def evaluate(edits, T, stratum):
        key = (repr(edits), stratum)
        if key in memo: return memo[key]
        forged = AR.apply_edits(a, edits); Vf = AR.violations(forged)
        new = {c: sc for c, sc in Vf.items() if c not in V0}
        fo = IF.outcomes(forged, children, truth, EX); fl = IF.flags_from(base, fo)
        if edits: cf = IF.copy_flags(stratum, T, adj, surv)
        else: cf = {**{f'copy{t}': 0 for t in IF.T_COPY}, **{f'pcopy{t}': 0.0 for t in IF.T_COPY}}
        rad = max((AR.scope_radius(adj, T, sc) for sc in new.values()), default=-1) if T else -1
        r = dict(rule=int(bool(new)), n_new=len(new), rad=rad, types=types_of(new), **fl, **cf)
        memo[key] = r; return r

    rows = []
    for stratum in FG.STRATA:
        tl = Tg[stratum]
        if stratum == 'IIa': jobs = [(j, {}) for j in range(FG.N_IIA)]
        elif stratum == 'IIb': jobs = [(i * FG.REP_IIB + k, t) for i, t in enumerate(tl) for k in range(FG.REP_IIB)]
        else: jobs = list(enumerate(tl))
        for j, tgt in jobs:
            memo.clear()
            res = FG.generate(a, adj, V0, span, stratum, tgt, seed, density, j, marker_ok)
            tk = (tgt.get('y') or tgt.get('z') or ('|'.join(tgt['pair']) if 'pair' in tgt else None))
            for (level, access), rec in sorted(res.items(), key=lambda kv: (str(kv[0][0]), kv[0][1])):
                row = dict(seed=seed, density=density, stratum=stratum, job=j, level=level, access=access,
                           status=rec['status'], tried=rec['tried'])
                T = rec['T']
                row['target'] = tk if tk else '|'.join(T)
                if rec['status'] == 'ok':
                    row.update(evaluate(rec['edits'], T, stratum)); row['edits'] = repr(rec['edits'])[:200]
                rows.append(row)
            # true-record control: the unaltered record re-inserted (no edit) goes through the same evaluation path
            rows.append(dict(seed=seed, density=density, stratum=stratum, job=j, level='CTRL', access=0, status='ok', tried=0,
                             target=tk or '', **evaluate([], (), stratum)))
    return rows


if __name__ == '__main__':
    out = sys.argv[1]
    seeds = SEEDS if len(sys.argv) < 3 else list(range(int(sys.argv[2].split('-')[0]), int(sys.argv[2].split('-')[1]) + 1))
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    tasks = [(s, d) for s in seeds for d in DENSITIES]
    start = time.time(); log = dict(start=time.strftime('%Y-%m-%d %H:%M:%S %Z'), seeds=seeds, tasks=len(tasks)); done = 0
    with open(out, 'w') as fo, Pool(workers) as pool:
        it = pool.imap_unordered(run_one, tasks)
        while True:
            try: rec = it.next(timeout=max(1, BUDGET - (time.time() - start)))
            except StopIteration: break
            except Exception as e: print('BUDGET stop', repr(e)); log['budget_stop'] = True; pool.terminate(); break
            fo.write(json.dumps(rec) + '\n'); fo.flush(); done += 1
            print('task', rec['seed'], rec['density'], 'ERROR' if 'error' in rec else len(rec['rows']), flush=True)
    log.update(end=time.strftime('%Y-%m-%d %H:%M:%S %Z'), done=done, elapsed=time.time() - start)
    json.dump(log, open(out.replace('.jsonl', '_runlog.json'), 'w'), indent=1); print('DONE', done)
