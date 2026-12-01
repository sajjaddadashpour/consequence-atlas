"""Phase B: scored runs for every selected instance."""
import sys, json, os, multiprocessing as mp
import numpy as np
from common import *
from config import *

def solve_pair(L, n, anneal_seed):
    c = cdcl(L, CDCL_CAP); a = anneal(L, n, STEP_CAP, anneal_seed, ETA)
    return dict(cdcl_status=c["status"], conflicts=c["conflicts"], cdcl_secs=c["secs"],
                ann_solved=a["solved"], steps=a["steps"], ann_secs=a["secs"])

def task(args):
    n, i, filt, stream = args
    L = [list(map(int, c)) for c in gen_random(n, stream, i)]
    sol = {abs(l): (l > 0) for l in filt["model"] if abs(l) <= n}
    assert all(any((l > 0) == sol[abs(l)] for l in c) for c in L), "filter model is not a solution"
    rec = dict(n=n, i=i)
    rec["hard"] = solve_pair(L, n, seed64(n, i, stream, 100))
    # planted control instance (same n, idx)
    pc, _ = gen_planted(n, stream, i)
    rec["planted"] = solve_pair([list(map(int, c)) for c in pc], n, seed64(n, i, stream, 101))
    rec["rev"] = {}
    for fi, f in enumerate(FRACS):
        k = int(np.floor(f * n))
        S = np.random.default_rng(np.random.SeedSequence([n, i, stream, fi, 3])).choice(n, size=k, replace=False) + 1
        out = {}
        # TRUE arm: fix S to the stated solution
        red, emp = reduce_formula(L, {int(v): sol[int(v)] for v in S}); assert not emp
        d = density(red, n - k)
        out["true"] = dict(dens=d, **solve_pair(red, n, seed64(n, i, stream, 200 + fi)))
        # RANDOM arm: same S, random values, resampled until CDCL (screen) confirms SAT
        cnt = dict(draws=0, trivial_unsat=0, unsat=0, undec=0); acc = None
        for r in range(R_MAX):
            rng = np.random.default_rng(np.random.SeedSequence([n, i, stream, fi, 4, r]))
            vals = rng.integers(0, 2, size=k)
            fx = {int(v): bool(b) for v, b in zip(S, vals)}
            cnt["draws"] += 1
            red, emp = reduce_formula(L, fx)
            if emp: cnt["trivial_unsat"] += 1; continue
            sc = cdcl(red, SCREEN_CAP)
            if sc["status"] == "UNSAT": cnt["unsat"] += 1; continue
            if sc["status"] == "UNDEC": cnt["undec"] += 1; continue
            acc = dict(red=red, screen_conflicts=sc["conflicts"], screen_secs=sc["secs"], draw=r); break
        out["rand_counts"] = cnt
        if acc is None:
            out["rand"] = None
        else:
            a = anneal(acc["red"], n, STEP_CAP, seed64(n, i, stream, 300 + fi), ETA)
            out["rand"] = dict(dens=density(acc["red"], n - k), draw=acc["draw"], conflicts=acc["screen_conflicts"],
                               cdcl_secs=acc["screen_secs"], cdcl_status="SAT", ann_solved=a["solved"], steps=a["steps"], ann_secs=a["secs"])
        rec["rev"][str(f)] = out
    return rec

if __name__ == "__main__":
    stream = int(sys.argv[1]); outdir = sys.argv[2]; par = int(sys.argv[3]); sizes = [int(x) for x in sys.argv[4].split(",")]
    for n in sizes:
        inst = json.load(open(f"{outdir}/instances_n{n}.json"))
        tasks = [(n, s["i"], s, stream) for s in inst["selected"]]
        fn = f"{outdir}/results_n{n}.jsonl"
        with mp.get_context("fork").Pool(par) as pool, open(fn, "w") as fh:
            for rec in pool.imap_unordered(task, tasks):
                fh.write(json.dumps(rec) + "\n"); fh.flush()
        print("done", n, flush=True)
