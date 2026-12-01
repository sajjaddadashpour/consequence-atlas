"""Arm H and H- scored runs (LOCK A1). Usage: python3 run_h.py H|Hminus"""
import json, time, sys, traceback
from multiprocessing import Pool
import engine as E
import habsburg as HB

VAR = sys.argv[1]
DM = (VAR == 'Hminus')
BUDGET = 3600


def run_one(task):
    q, rho, seed = task
    t0 = time.time()
    try:
        inst, info = HB.make_H(rho, q, seed, drop_medium=DM)
        muts = E.observed_muts(inst)
        ex = E.exact(inst, muts)
        truth = inst.truth()
        rec = dict(arm=VAR, q=q, rho=rho, seed=seed, n_muts=len(muts), count=ex['count'],
                   exact_capped=ex['capped'], exact_time=ex['time'], exact_acc=E.accuracy(ex['H'], truth),
                   n_clauses=ex['n_clauses'])
        if ex['count'] == 1 and not ex['capped']:
            d = E.dstar(inst, ex['cnf'], cap=E.DSTAR_CAP_H)
            rec.update(dstar_solved=d['solved'], dstar_unpinned=d['n_unpinned'], dstar_acc=d['acc'],
                       dstar_removed_true=d['removed_true'], dstar_capped=d['capped'],
                       dstar_time=d['time'], dstar_passes=d['passes'], dstar_probes=d['probes'])
        rec['greedy_acc'] = E.accuracy(E.greedy(inst, muts), truth)
        rec.update(E.structure(inst)); rec.update(E.coupling(inst))
        rec['wall'] = time.time() - t0
        return rec
    except Exception:
        return dict(arm=VAR, q=q, rho=rho, seed=seed, error=traceback.format_exc())


if __name__ == '__main__':
    start = time.time()
    T = [(q, rho, seed) for q in E.QS for rho in E.RHOS for seed in range(E.SEEDS_H)]
    log = dict(start=time.strftime('%Y-%m-%d %H:%M:%S %Z'), n_tasks=len(T), variant=VAR)
    done = 0
    with open(f'results_{VAR}.jsonl', 'w') as fo, Pool(7) as pool:
        it = pool.imap(run_one, T, chunksize=1)
        while True:
            try:
                rec = it.next(timeout=max(1, BUDGET - (time.time() - start)))
            except StopIteration:
                break
            except Exception as e:
                print('BUDGET stop', repr(e), flush=True); log['budget_stop'] = True
                pool.terminate(); break
            fo.write(json.dumps(rec) + '\n'); fo.flush(); done += 1
    log.update(end=time.strftime('%Y-%m-%d %H:%M:%S %Z'), done=done, elapsed=time.time() - start)
    json.dump(log, open(f'runlog_{VAR}.json', 'w'), indent=1)
    print('DONE', VAR, done, time.time() - start, flush=True)
