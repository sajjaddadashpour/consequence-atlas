"""Scored Arm D (LOCK §4.1): v5 engine (imported unchanged from truth-matrix-v5 @ 97f21cf), q = q_eff(c, g).
N in {8,12}, D=1, rho in {.25,.5,1,2,4,8}, seeds 10..19 (v2 fresh seeds); exact cap 120 s, D* cap 180 s; wall cap 3 h; 6 workers.
Writes results_D2.jsonl (parent process only)."""
import sys, json, time, traceback
from multiprocessing import Pool
sys.path.insert(0, '/workspace/physics/pnp/truth-matrix-v5')
import engine as E
sys.path.insert(0, '/workspace/physics/archive-depth-v1')
import armhb2  # noqa: F401 (hash checks)
import decay as DC

NS = (8, 12); RHOS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0); SEEDS = range(10, 20); BUDGET = 3 * 3600


def qset():
    qs = {0.0}
    for c in DC.ARMD_CONFIGS:
        for g in DC.ARMD_G: qs.add(DC.armd_q(c, g))
    return sorted(qs)


def tasks():
    return [(q, N, rho, seed) for seed in SEEDS for N in NS for q in qset() for rho in RHOS]


def run_one(t):
    q, N, rho, seed = t; t0 = time.time()
    try:
        inst = E.make_synth(N, 1, rho, q, seed); muts = E.observed_muts(inst)
        ex = E.exact(inst, muts)
        rec = dict(q=q, N=N, rho=rho, seed=seed, n_muts=len(muts), count=ex['count'], exact_capped=ex['capped'],
                   exact_time=ex['time'], exact_acc=E.accuracy(ex['H'], inst.truth()))
        if ex['count'] == 1 and not ex['capped']:
            d = E.dstar(inst, ex['cnf'])
            rec.update(dstar_solved=d['solved'], dstar_unpinned=d['n_unpinned'], dstar_removed_true=d['removed_true'],
                       dstar_capped=d['capped'], dstar_time=d['time'])
        rec['wall'] = time.time() - t0
        return rec
    except Exception:
        return dict(q=q, N=N, rho=rho, seed=seed, error=traceback.format_exc())


if __name__ == '__main__':
    start = time.time(); T = tasks()
    log = dict(start=time.strftime('%Y-%m-%d %H:%M:%S %Z'), n_tasks=len(T), q_values=qset(), workers=6)
    json.dump(log, open('runlog_D2.json', 'w'), indent=1)
    done = 0
    with open('results_D2.jsonl', 'w') as fo, Pool(6) as pool:
        it = pool.imap(run_one, T, chunksize=1)
        while True:
            try:
                rec = it.next(timeout=max(1, BUDGET - (time.time() - start)))
            except StopIteration:
                break
            except Exception as e:
                print('BUDGET stop', repr(e), flush=True); log['budget_stop'] = True; pool.terminate(); break
            fo.write(json.dumps(rec) + '\n'); fo.flush(); done += 1
            if done % 200 == 0: print(f'{done}/{len(T)} {time.time()-start:.0f}s seed={rec["seed"]}', flush=True)
    log.update(end=time.strftime('%Y-%m-%d %H:%M:%S %Z'), done=done, elapsed=time.time() - start)
    json.dump(log, open('runlog_D2.json', 'w'), indent=1)
    print('DONE', done, time.time() - start, flush=True)
