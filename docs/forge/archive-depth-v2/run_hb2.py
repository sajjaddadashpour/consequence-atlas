"""Scored Arm HB v2. Seeds 20..39, 2 workers, wall cap 1 h, per (seed, config) cap 300 s (capped = flagged)."""
import json, time, traceback, sys
from multiprocessing import Pool
import armhb2 as A
SEEDS = range(20, 40); BUDGET = 3600; CAP = 300.0
_D = {}

def data(mode):
    key = json.dumps(mode, sort_keys=True)
    if key not in _D: _D[key] = A.Data2(**mode)
    return _D[key]

def run_seed(seed, configs=None):
    try:
        rec = dict(seed=seed, configs={}, capped=[], timing={})
        Ms = {}
        for name, (bmode, cfg) in (configs or A.configs()).items():
            D = data(bmode); key = json.dumps(bmode, sort_keys=True)
            if key not in Ms: Ms[key] = A.H.Markers(D, seed)
            t = time.time(); rec['configs'][name] = A.evaluate2(D, Ms[key], cfg); dt = time.time() - t
            rec['timing'][name] = round(dt, 2)
            if dt > CAP: rec['capped'].append(name)
        return rec
    except Exception:
        return dict(seed=seed, error=traceback.format_exc())

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'results_HB2.jsonl'
    start = time.time(); log = dict(start=time.strftime('%Y-%m-%d %H:%M:%S %Z'), seeds=list(SEEDS)); done = 0
    with open(out, 'w') as fo, Pool(2) as pool:
        it = pool.imap_unordered(run_seed, SEEDS)
        while True:
            try: rec = it.next(timeout=max(1, BUDGET - (time.time() - start)))
            except StopIteration: break
            except Exception as e: print('BUDGET stop', repr(e)); log['budget_stop'] = True; pool.terminate(); break
            fo.write(json.dumps(rec) + '\n'); fo.flush(); done += 1
            print('seed', rec['seed'], 'done', done, 'ERROR' if 'error' in rec else '', flush=True)
    log.update(end=time.strftime('%Y-%m-%d %H:%M:%S %Z'), done=done, elapsed=time.time() - start)
    json.dump(log, open('runlog_HB2.json', 'w'), indent=1); print('DONE', done)
