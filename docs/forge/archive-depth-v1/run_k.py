"""Scored Arm K + Arm C (LOCK §4.2, §7). Seeds 0..19, 7 workers, Arm K wall cap 2 h, per (seed, config) cap 600 s.
Writes results_K.jsonl (one line per seed). Only the parent process writes the file."""
import json, time, math, traceback
from multiprocessing import Pool
import numpy as np
import armk as K

SEEDS = range(20); BUDGET = 2 * 3600; CAP = 600.0


def k_bench(W):
    geno, hap, bf = W.genotypes(0.0)
    fa = geno[K.pid(25, 0):K.pid(25, 0) + K.NG]
    p = fa.sum(0) / (2 * K.NG); e = 2 * p**2 * (1 - p)**2
    lp = np.cumsum(np.log1p(-e))
    ok = np.nonzero(math.log(42) + lp <= math.log(0.05))[0]
    return int(ok[0] + 1) if len(ok) else None


def run_seed(seed):
    t0 = time.time()
    try:
        W = K.World(seed); fc = {}
        rec = dict(seed=seed, k_bench=k_bench(W), configs={}, capped=[], timing={})
        for name, cfg in K.configs().items():
            t1 = time.time()
            rec['configs'][name] = K.evaluate(W, cfg, fc)
            dt = time.time() - t1; rec['timing'][name] = round(dt, 2)
            if dt > CAP: rec['capped'].append(name)
        rec['armC'] = {f'c14_w{int(w)}': K.arm_c(W, w, 'c14') for w in (50.0, 100.0, 200.0)}
        rec['armC']['written2000'] = K.arm_c(W, 100.0, 'written2000')
        rec['wall'] = time.time() - t0
        return rec
    except Exception:
        return dict(seed=seed, error=traceback.format_exc())


if __name__ == '__main__':
    start = time.time(); log = dict(start=time.strftime('%Y-%m-%d %H:%M:%S %Z'), seeds=list(SEEDS), workers=7)
    done = 0
    with open('results_K.jsonl', 'w') as fo, Pool(7) as pool:
        it = pool.imap_unordered(run_seed, SEEDS)
        while True:
            try:
                rec = it.next(timeout=max(1, BUDGET - (time.time() - start)))
            except StopIteration:
                break
            except Exception as e:
                print('BUDGET stop', repr(e), flush=True); log['budget_stop'] = True; pool.terminate(); break
            fo.write(json.dumps(rec) + '\n'); fo.flush(); done += 1
            print(f'seed {rec["seed"]} done ({done}/20) {time.time()-start:.0f}s', 'ERROR' if 'error' in rec else '', flush=True)
    log.update(end=time.strftime('%Y-%m-%d %H:%M:%S %Z'), done=done, elapsed=time.time() - start)
    json.dump(log, open('runlog_K.json', 'w'), indent=1)
    print('DONE', done, flush=True)
