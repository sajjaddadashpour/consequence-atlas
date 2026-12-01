"""Shared code for sat-scale-v1. Locked by LOCK.md (see sha256 manifest there)."""
import ctypes, os, time
import numpy as np
from pysat.solvers import Minisat22

HERE = os.path.dirname(os.path.abspath(__file__))
_lib = ctypes.CDLL(os.path.join(HERE, "libfms.so"))
_lib.fms_run.restype = ctypes.c_longlong
_lib.fms_run.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_double,
                         ctypes.c_longlong, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_void_p]

RATIO = 4.27

def m_of(n):
    return int(np.floor(RATIO * n + 0.5))

def seed64(*ints):
    return int(np.random.SeedSequence([int(i) for i in ints]).generate_state(1, dtype=np.uint64)[0])

def gen_random(n, stream, idx):
    """Uniform random 3-SAT: 3 distinct variables per clause, random signs. Returns (m,3) int array."""
    rng = np.random.default_rng(np.random.SeedSequence([n, idx, stream, 1]))
    m = m_of(n)
    cl = np.zeros((m, 3), dtype=np.int32)
    for c in range(m):
        vs = rng.choice(n, size=3, replace=False) + 1
        sg = rng.integers(0, 2, size=3) * 2 - 1
        cl[c] = vs * sg
    return cl

def gen_planted(n, stream, idx):
    """Planted 3-SAT: fixed random hidden assignment; each clause is drawn uniformly among the
    clauses (3 distinct vars, signs) satisfied by it (rejection sampling). Returns (clauses, hidden)."""
    rng = np.random.default_rng(np.random.SeedSequence([n, idx, stream, 2]))
    hid = rng.integers(0, 2, size=n)  # 1=true
    m = m_of(n)
    cl = np.zeros((m, 3), dtype=np.int32)
    c = 0
    while c < m:
        vs = rng.choice(n, size=3, replace=False) + 1
        sg = rng.integers(0, 2, size=3) * 2 - 1
        if any((sg[j] > 0) == (hid[vs[j] - 1] == 1) for j in range(3)):
            cl[c] = vs * sg
            c += 1
    return cl, hid

def cdcl(clauses_list, conf_cap, want_model=False):
    """Minisat22, conflict-budgeted. Returns dict(status in SAT/UNSAT/UNDEC, conflicts, secs, model)."""
    s = Minisat22(bootstrap_with=clauses_list)
    s.conf_budget(int(conf_cap))
    t = time.perf_counter()
    r = s.solve_limited()
    dt = time.perf_counter() - t
    st = s.accum_stats()
    model = s.get_model() if (r is True and want_model) else None
    s.delete()
    return dict(status={True: "SAT", False: "UNSAT", None: "UNDEC"}[r], conflicts=int(st["conflicts"]), secs=dt, model=model)

def anneal(clauses_list, n, step_cap, seed, eta):
    """FMS on a clause list (each a list of 1..3 literals over vars 1..n). Empty formula -> 0 steps.
    Returns dict(solved, steps, accepted, secs). steps = Metropolis attempts."""
    m = len(clauses_list)
    if m == 0:
        return dict(solved=True, steps=0, accepted=0, secs=0.0)
    arr = np.zeros((m, 3), dtype=np.int32)
    for i, c in enumerate(clauses_list):
        arr[i, :len(c)] = c
    asg = np.zeros(n, dtype=np.int32)
    acc = ctypes.c_longlong(0)
    t = time.perf_counter()
    r = _lib.fms_run(n, m, arr.ctypes.data, float(eta), int(step_cap), ctypes.c_uint64(seed),
                     asg.ctypes.data, ctypes.byref(acc))
    dt = time.perf_counter() - t
    if r >= 0:  # verify
        for c in clauses_list:
            assert any((l > 0) == (asg[abs(l) - 1] == 1) for l in c), "annealer returned non-solution"
    return dict(solved=bool(r >= 0), steps=int(r if r >= 0 else step_cap), accepted=int(acc.value), secs=dt)

def reduce_formula(clauses_list, fixed):
    """fixed: dict var(1-based)->bool. Substitution only (no unit propagation).
    Returns (reduced clause list, has_empty_clause)."""
    out = []
    for c in clauses_list:
        sat = False; rest = []
        for l in c:
            v = abs(l)
            if v in fixed:
                if (l > 0) == fixed[v]:
                    sat = True; break
            else:
                rest.append(l)
        if sat: continue
        if not rest: return None, True
        out.append(rest)
    return out, False

def density(red, n_free):
    n1 = sum(1 for c in red if len(c) == 1); n2 = sum(1 for c in red if len(c) == 2); n3 = sum(1 for c in red if len(c) == 3)
    nf = max(n_free, 1)
    return dict(n_free=n_free, n1=n1, n2=n2, n3=n3, d2=n2 / nf, d3=n3 / nf)
