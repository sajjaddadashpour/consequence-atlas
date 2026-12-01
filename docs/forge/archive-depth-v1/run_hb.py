"""Scored Arm HB (LOCK §4.3, A1(d), A3). Seeds 0..19, 7 workers, wall cap 1 h, per (seed, config) cap 300 s.
Writes results_HB.jsonl (parent process only)."""
import json, time, traceback
from multiprocessing import Pool
import armhb as H
BUDGET = 3600; CAP = 300.0

def run_seed(seed):
    try:
        D = H.Data(); M = H.Markers(D, seed); rec = dict(seed=seed, configs={}, capped=[], timing={})
        for name, cfg in H.configs().items():
            t = time.time(); rec['configs'][name] = H.evaluate(D, M, cfg); dt = time.time() - t
            rec['timing'][name] = round(dt, 2)
            if dt > CAP: rec['capped'].append(name)
        return rec
    except Exception:
        return dict(seed=seed, error=traceback.format_exc())

if __name__ == '__main__':
    start = time.time(); log = dict(start=time.strftime('%Y-%m-%d %H:%M:%S %Z'), hashes=H.FROZEN); done = 0
    with open('results_HB.jsonl', 'w') as fo, Pool(7) as pool:
        it = pool.imap_unordered(run_seed, range(20))
        while True:
            try: rec = it.next(timeout=max(1, BUDGET - (time.time() - start)))
            except StopIteration: break
            except Exception as e: print('BUDGET stop', repr(e)); log['budget_stop'] = True; pool.terminate(); break
            fo.write(json.dumps(rec) + '\n'); fo.flush(); done += 1
            print('seed', rec['seed'], 'done', done, 'ERROR' if 'error' in rec else '', flush=True)
    log.update(end=time.strftime('%Y-%m-%d %H:%M:%S %Z'), done=done, elapsed=time.time() - start)
    json.dump(log, open('runlog_HB.json', 'w'), indent=1); print('DONE', done)
