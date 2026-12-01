"""Phase A: generate candidates in index order, decide SAT/UNSAT with Cadical153 (hard wall cap in a killed child)."""
import sys, json, time, multiprocessing as mp, os
from common import *
from config import *
from pysat.solvers import Cadical153

def worker(n, i, stream, q):
    L = [list(map(int, c)) for c in gen_random(n, stream, i)]
    s = Cadical153(bootstrap_with=L); t = time.perf_counter(); r = s.solve(); dt = time.perf_counter() - t
    q.put(("SAT" if r else "UNSAT", dt, [int(x) for x in s.get_model()] if r else None))

def decide(n, idxs, stream, par, secs):
    ctx = mp.get_context("fork"); running = {}; out = {}; todo = list(idxs)
    while todo or running:
        while todo and len(running) < par:
            i = todo.pop(0); q = ctx.Queue(); p = ctx.Process(target=worker, args=(n, i, stream, q)); p.start(); running[i] = (p, q, time.time())
        time.sleep(0.05)
        for i in list(running):
            p, q, t0 = running[i]
            if not q.empty():
                out[i] = q.get(); p.join(); del running[i]
            elif time.time() - t0 > secs:
                p.terminate(); p.join(); out[i] = ("UNDEC", time.time() - t0, None); del running[i]
            elif not p.is_alive():
                out[i] = ("UNDEC", time.time() - t0, None); del running[i]
    return out

if __name__ == "__main__":
    stream = int(sys.argv[1]); outdir = sys.argv[2]; sizes = [int(x) for x in sys.argv[3].split(",")]
    npersize = int(sys.argv[4]); par = int(sys.argv[5]); secs = float(sys.argv[6])
    os.makedirs(outdir, exist_ok=True)
    for n in sizes:
        res = {}; nxt = 0; B = par * 2
        while True:
            batch = list(range(nxt, min(nxt + B, MAX_CAND))); nxt += len(batch)
            if not batch: break
            res.update(decide(n, batch, stream, par, secs))
            sat = sorted(i for i, r in res.items() if r[0] == "SAT")
            print(n, "processed", nxt, "SAT", len(sat), flush=True)
            if len(sat) >= npersize: break
        sat = sorted(i for i, r in res.items() if r[0] == "SAT")[:npersize]
        last = max(sat) if sat else -1
        used = {i: r for i, r in res.items() if i <= last}  # candidates up to and including the last selected
        summ = dict(n=n, candidates_up_to_last_selected=len(used),
                    SAT=sum(r[0] == "SAT" for r in used.values()), UNSAT=sum(r[0] == "UNSAT" for r in used.values()),
                    UNDEC=sum(r[0] == "UNDEC" for r in used.values()), selected=len(sat))
        sel = [dict(i=i, filter_secs=res[i][1], model=res[i][2]) for i in sat]
        json.dump(dict(summary=summ, selected=sel), open(f"{outdir}/instances_n{n}.json", "w"))
        print(summ, flush=True)
