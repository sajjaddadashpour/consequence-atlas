"""Scored Arm K-open v2 (closed m = 0, open m = 0.2 headline, m = 0.05 sensitivity). Seeds 20..39, 2 workers,
wall cap 1 h, per seed cap 600 s (capped = flagged)."""
import json, time, traceback
from multiprocessing import Pool
import armk2
SEEDS = range(20, 40); BUDGET = 3600; CAP = 600.0

def run_seed(seed):
    try:
        t = time.time(); r = armk2.run_seed(seed); dt = time.time() - t
        return dict(seed=seed, res=r, time=round(dt, 1), capped=dt > CAP)
    except Exception:
        return dict(seed=seed, error=traceback.format_exc())

if __name__ == '__main__':
    start = time.time(); log = dict(start=time.strftime('%Y-%m-%d %H:%M:%S %Z'), seeds=list(SEEDS)); done = 0
    with open('results_K2.jsonl', 'w') as fo, Pool(2) as pool:
        it = pool.imap_unordered(run_seed, SEEDS)
        while True:
            try: rec = it.next(timeout=max(1, BUDGET - (time.time() - start)))
            except StopIteration: break
            except Exception as e: print('BUDGET stop', repr(e)); log['budget_stop'] = True; pool.terminate(); break
            fo.write(json.dumps(rec) + '\n'); fo.flush(); done += 1
            print('seed', rec['seed'], 'done', done, 'ERROR' if 'error' in rec else '', flush=True)
    log.update(end=time.strftime('%Y-%m-%d %H:%M:%S %Z'), done=done, elapsed=time.time() - start)
    json.dump(log, open('runlog_K2.json', 'w'), indent=1); print('DONE', done)
