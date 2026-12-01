"""v5 scored grid (LOCK §7). Usage: python3 run.py"""
import json, time, os, sys, glob, traceback
from multiprocessing import Pool
import engine as E

HFOLDER = '/workspace/historian/habsburg-pedigree/'
BUDGET = 3 * 3600


def task_list():
    T = []
    for seed in range(E.SEEDS):
        for N in E.NS:
            for D in E.DS:
                for q in E.QS:
                    for rho in E.RHOS:
                        T.append(('S', N, D, q, rho, seed))
    return T


def run_one(task):
    arm, N, D, q, rho, seed = task
    t0 = time.time()
    try:
        inst = E.make_synth(N, D, rho, q, seed)
        muts = E.observed_muts(inst)
        ex = E.exact(inst, muts)
        truth = inst.truth()
        rec = dict(arm=arm, N=N, D=D, q=q, rho=rho, seed=seed, n_muts=len(muts),
                   count=ex['count'], exact_capped=ex['capped'], exact_time=ex['time'],
                   exact_acc=E.accuracy(ex['H'], truth), n_clauses=ex['n_clauses'], n_vars=ex['n_vars'])
        if ex['count'] == 1 and not ex['capped']:
            d = E.dstar(inst, ex['cnf'])
            rec.update(dstar_solved=d['solved'], dstar_unpinned=d['n_unpinned'], dstar_acc=d['acc'],
                       dstar_removed_true=d['removed_true'], dstar_capped=d['capped'],
                       dstar_time=d['time'], dstar_passes=d['passes'], dstar_probes=d['probes'])
        rec['greedy_acc'] = E.accuracy(E.greedy(inst, muts), truth)
        rec.update(E.structure(inst))
        rec.update(E.coupling(inst))
        rec['wall'] = time.time() - t0
        return rec
    except Exception:
        return dict(arm=arm, N=N, D=D, q=q, rho=rho, seed=seed, error=traceback.format_exc())


if __name__ == '__main__':
    start = time.time()
    hfiles = [f for f in glob.glob(HFOLDER + '**/*', recursive=True) if os.path.isfile(f)]
    hstat = dict(checked_at=time.strftime('%Y-%m-%d %H:%M:%S %Z'), files=hfiles)
    print('Arm H folder files at scored-run start:', hfiles, flush=True)
    T = task_list()
    log = dict(start=hstat['checked_at'], n_tasks=len(T), workers=7, habsburg=hstat)
    json.dump(log, open('runlog.json', 'w'), indent=1)
    done = 0
    with open('results_synth.jsonl', 'w') as fo, Pool(7) as pool:
        it = pool.imap(run_one, T, chunksize=1)
        while True:
            try:
                rec = it.next(timeout=max(1, BUDGET - (time.time() - start)))
            except StopIteration:
                break
            except Exception as e:
                print('BUDGET or error stop:', repr(e), flush=True)
                log['budget_stop'] = True
                pool.terminate()
                break
            fo.write(json.dumps(rec) + '\n'); fo.flush()
            done += 1
            if done % 60 == 0:
                print(f'{done}/{len(T)} {time.time()-start:.0f}s last seed={rec["seed"]}', flush=True)
    log.update(end=time.strftime('%Y-%m-%d %H:%M:%S %Z'), done=done, elapsed=time.time() - start)
    json.dump(log, open('runlog.json', 'w'), indent=1)
    print('DONE', done, time.time() - start, flush=True)
