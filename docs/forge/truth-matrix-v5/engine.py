"""Truth-matrix v5 engine (general DAG). Implements LOCK.md @ ee62729."""
import itertools, time, threading
from collections import defaultdict
import numpy as np
from pysat.solvers import Glucose4
from pysat.card import CardEnc, EncType

G_SYN = 4
NS = (8, 12, 16, 20)
DS = (1, 2, 4)
QS = (0.0, 0.1, 0.25, 0.5, 0.75)
RHOS = (0.25, 0.5, 1.0, 2.0)
L_SEG = 16
SEEDS = 8
SEEDS_H = 10
M_MIG = 0.05
EXACT_CAP = 120.0
DSTAR_CAP = 180.0
DSTAR_CAP_H = 300.0


# ---------------- instance container ----------------
class Inst:
    """age[v]; par[x] = (p0, p1) as drawn (None for founders); cand[x] sorted list;
    route[x][ell]; origins [(v, ell)]; missing[v][ell] bool; living[v] bool."""
    def __init__(self, n, age, par, cand, L, living):
        self.n, self.age, self.par, self.cand, self.L, self.living = n, age, par, cand, L, living
        self.children = [x for x in range(n) if par[x] is not None]
        self.route = None; self.origins = None; self.missing = None

    def truth(self):
        return {x: tuple(sorted(self.par[x])) for x in self.children}


def gen_index(N, t, i):
    return t * N + i


def synth_pedigree(N, D, seed, G=G_SYN, m=M_MIG):
    rng = np.random.default_rng([seed, N, D, 0])
    n = N * (G + 1)
    age = [v // N for v in range(n)]
    par = [None] * n
    deme = [i * D // N for i in range(N)]
    for t in range(G - 1, -1, -1):
        for i in range(N):
            mem = [j for j in range(N) if deme[j] == deme[i]]
            p0 = mem[int(rng.integers(0, len(mem)))]
            um = float(rng.random())
            if um < 1 - m or D == 1:
                pool = [j for j in mem if j != p0]
            else:
                pool = [j for j in range(N) if j != p0]
            p1 = pool[int(rng.integers(0, len(pool)))]
            par[gen_index(N, t, i)] = (gen_index(N, t + 1, p0), gen_index(N, t + 1, p1))
    cand = [None] * n
    for t in range(G):
        for i in range(N):
            cand[gen_index(N, t, i)] = [gen_index(N, t + 1, j) for j in range(N)]
    living = [age[v] == 0 for v in range(n)]
    return age, par, cand, living


def add_genomes(inst, rho, q, key):
    """key = [seed, N, D]; routing then Poisson from rng_mut; missing draw from rng_miss."""
    n, L = inst.n, inst.L
    rng = np.random.default_rng(list(key) + [1])
    route = [None] * n
    order = sorted(inst.children, key=lambda x: (-inst.age[x], x))
    for x in order:
        route[x] = [int(rng.integers(0, 2)) for _ in range(L)]
    Gp = max(inst.age) + 1
    # Poisson counts in person-index order (equivalent to (t,i,ell) array order for synthetic)
    nm = rng.poisson(rho, (n, L))
    origins = [(v, ell) for v in range(n) for ell in range(L) for _ in range(int(nm[v, ell]))]
    draw = np.random.default_rng(list(key) + [2]).random((n, L))
    missing = [[(not inst.living[v]) and bool(draw[v, ell] < q) for ell in range(L)] for v in range(n)]
    inst.route, inst.origins, inst.missing = route, origins, missing
    return inst


def make_synth(N, D, rho, q, seed, L=L_SEG):
    age, par, cand, living = synth_pedigree(N, D, seed)
    inst = Inst(N * (G_SYN + 1), age, par, cand, L, living)
    return add_genomes(inst, rho, q, [seed, N, D])


# ---------------- data ----------------
def carriers(inst):
    """dict (ell) -> {origin v: set of carriers}"""
    n, L = inst.n, inst.L
    out = {}
    for ell in range(L):
        kids = defaultdict(list)
        for x in inst.children:
            kids[inst.par[x][inst.route[x][ell]]].append(x)
        out[ell] = kids
    return out


def observed_muts(inst):
    kidmap = carriers(inst)
    res = set()
    for (o, ell) in inst.origins:
        st = [o]; C = set()
        while st:
            v = st.pop(); C.add(v)
            st.extend(kidmap[ell][v])
        Cobs = frozenset(v for v in C if not inst.missing[v][ell])
        if Cobs:
            res.add((ell, Cobs))
    return sorted(res, key=lambda z: (z[0], tuple(sorted(z[1]))))


# ---------------- CNF ----------------
class _V:
    def __init__(self): self.n = 0
    def new(self):
        self.n += 1; return self.n


def encode(inst, muts):
    n, L, age = inst.n, inst.L, inst.age
    V = _V(); P, R, Q = {}, {}, {}
    cl = []
    for x in inst.children:
        cs = inst.cand[x]
        for s in (0, 1):
            for j in cs:
                P[(x, s, j)] = V.new()
        for ell in range(L):
            R[(x, ell)] = V.new()
            for j in cs:
                Q[(x, ell, j)] = V.new()
    for x in inst.children:
        cs = inst.cand[x]
        for s in (0, 1):
            lits = [P[(x, s, j)] for j in cs]
            cl.append(lits)
            for a in range(len(lits)):
                for b in range(a + 1, len(lits)):
                    cl.append([-lits[a], -lits[b]])
        for j in cs:
            for k in cs:
                if not (j < k):
                    cl.append([-P[(x, 0, j)], -P[(x, 1, k)]])
        for ell in range(L):
            r = R[(x, ell)]
            for j in cs:
                a, b, qv = P[(x, 0, j)], P[(x, 1, j)], Q[(x, ell, j)]
                cl += [[-a, -r, qv], [-b, r, qv], [-qv, a, b], [-qv, a, -r], [-qv, r, b]]
    # inverse candidate map
    inv = defaultdict(list)
    for x in inst.children:
        for j in inst.cand[x]:
            inv[j].append(x)
    isfounder = [inst.par[v] is None for v in range(n)]

    def add(lits):
        out = []
        for z in lits:
            if z is True: return
            if z is False: continue
            out.append(z)
        cl.append(out)

    def neg(z):
        if z is True: return False
        if z is False: return True
        return -z

    lat_by_ell = [[v for v in range(n) if inst.missing[v][ell]] for ell in range(L)]
    for ell, C in muts:
        tmax = max(age[v] for v in C)
        c, o = {}, {}
        live = set(lat_by_ell[ell]) | set(C)
        for v in live:
            c[v] = V.new() if inst.missing[v][ell] else True
        def cv(v):
            return c.get(v, False)
        for v in live:
            o[v] = V.new() if age[v] >= tmax else False
        def ov(v):
            return o.get(v, False)
        olits = [z for z in o.values() if z is not False]
        for v, z in o.items():
            if z is not False:
                add([-z, c[v]])
        for v in live:
            if isfounder[v]:
                add([neg(c[v]), ov(v)])
        # Q ∧ c[j] → c[x]: need c[j] not False and c[x] not True
        for j in live:
            for x in inv[j]:
                if cv(x) is True:
                    continue
                add([-Q[(x, ell, j)], neg(cv(j)), cv(x)])
        # Q ∧ c[x] → o[x] ∨ c[j]: need c[x] not False and c[j] not True
        for x in live:
            if isfounder[x]:
                continue
            for j in inst.cand[x]:
                if cv(j) is True:
                    continue
                add([-Q[(x, ell, j)], neg(cv(x)), ov(x), cv(j)])
        if len(olits) > 1:
            enc = CardEnc.atmost(lits=olits, bound=1, top_id=V.n, encoding=EncType.seqcounter)
            cl += enc.clauses
            V.n = max(V.n, enc.nv)
    return cl, V.n, P


def extract_H(model, P, inst):
    pos = set(l for l in model if l > 0)
    H = {}
    for x in inst.children:
        p = [None, None]
        for s in (0, 1):
            for j in inst.cand[x]:
                if P[(x, s, j)] in pos:
                    p[s] = j
        H[x] = (p[0], p[1])
    return H


def block_clause(H, P):
    # forbid this exact unordered map: OR_x (¬P0[x,a] ∨ ¬P1[x,b])
    cl = []
    for x, (a, b) in H.items():
        cl += [-P[(x, 0, a)], -P[(x, 1, b)]]
    return cl


def exact(inst, muts, cap=EXACT_CAP, count_cap=2):
    t0 = time.time()
    cl, nv, P = encode(inst, muts)
    s = Glucose4(bootstrap_with=cl)
    count, H1, capped = 0, None, False
    try:
        while count < count_cap:
            if time.time() - t0 > cap:
                capped = True; break
            rem = cap - (time.time() - t0)
            tm = threading.Timer(max(0.01, rem), s.interrupt); tm.start()
            ok = s.solve_limited(expect_interrupt=True)
            tm.cancel()
            if ok is None:
                capped = True; break
            s.clear_interrupt()
            if not ok:
                break
            H = extract_H(s.get_model(), P, inst)
            count += 1
            if H1 is None:
                H1 = H
            s.add_clause(block_clause(H, P))
    finally:
        s.delete()
    dt = time.time() - t0
    if dt > cap:
        capped = True
    return dict(count=count, capped=capped, time=dt, H=H1, cnf=(cl, nv, P), n_clauses=len(cl), n_vars=nv)


# ---------------- D* = pair-SAC/UP ----------------
def dstar(inst, cnf, cap=DSTAR_CAP):
    t0 = time.time()
    cl, nv, P = cnf
    truth = inst.truth()
    s = Glucose4(bootstrap_with=cl)
    dom = {x: [(a, b) for a, b in itertools.combinations(inst.cand[x], 2)] for x in inst.children}
    removed_true = False; capped = False; passes = 0; probes = 0
    try:
        changed = True
        while changed:
            changed = False; passes += 1
            for x in inst.children:
                if len(dom[x]) <= 1:
                    continue
                keep = []
                for (a, b) in dom[x]:
                    if time.time() - t0 > cap:
                        capped = True; break
                    probes += 1
                    st, _ = s.propagate(assumptions=[P[(x, 0, a)], P[(x, 1, b)]])
                    if not st:
                        s.add_clause([-P[(x, 0, a)], -P[(x, 1, b)]])
                        changed = True
                        if (a, b) == truth[x]:
                            removed_true = True
                    else:
                        keep.append((a, b))
                if capped:
                    break
                dom[x] = keep
                if len(keep) == 1:
                    s.add_clause([P[(x, 0, keep[0][0])]]); s.add_clause([P[(x, 1, keep[0][1])]])
            if capped:
                break
    finally:
        s.delete()
    unp = sum(1 for x in inst.children if len(dom[x]) != 1)
    correct = sum(1 for x in inst.children if len(dom[x]) == 1 and dom[x][0] == truth[x])
    return dict(solved=(unp == 0 and not capped and not removed_true), n_unpinned=unp,
                acc=correct / max(1, len(inst.children)), removed_true=removed_true,
                capped=capped, time=time.time() - t0, passes=passes, probes=probes,
                dom_sizes=sorted(len(d) for d in dom.values())[-3:])


# ---------------- greedy (descriptive) ----------------
def greedy(inst, muts):
    by = defaultdict(list)
    for ell, C in muts:
        by[ell].append((C, max(inst.age[v] for v in C)))
    def comp(x, j, ell):
        if inst.missing[x][ell] or inst.missing[j][ell]:
            return True
        for C, tmax in by[ell]:
            cx, cj = x in C, j in C
            if (not cx) and cj: return False
            if cx and (not cj) and inst.age[x] < tmax: return False
        return True
    H = {}
    for x in inst.children:
        sc = sorted((-sum(comp(x, j, ell) for ell in range(inst.L)), j) for j in inst.cand[x])
        H[x] = tuple(sorted((sc[0][1], sc[1][1])))
    return H


def accuracy(H, truth):
    if H is None: return None
    return sum(1 for x in truth if tuple(sorted(H[x])) == truth[x]) / max(1, len(truth))


# ---------------- brute force (validation) ----------------
def brute_count(inst, muts, cap=2):
    n, L = inst.n, inst.L
    by = defaultdict(list)
    for ell, C in muts:
        by[ell].append(C)
    ch = inst.children
    doms = [list(itertools.combinations(inst.cand[x], 2)) for x in ch]
    def seg_ok(H, ell):
        obs = {v for v in range(n) if not inst.missing[v][ell]}
        for bits in itertools.product((0, 1), repeat=len(ch)):
            up = {x: H[x][b] for x, b in zip(ch, bits)}
            A = {}
            for v in range(n):
                s = {v}; w = v
                while w in up:
                    w = up[w]; s.add(w)
                A[v] = s
            ok = True
            for C in by[ell]:
                good = False
                for o in range(n):
                    if not (o in C or o not in obs):
                        continue
                    Dd = {v for v in range(n) if o in A[v]} & obs
                    if Dd == C:
                        good = True; break
                if not good:
                    ok = False; break
            if ok:
                return True
        return False
    cnt = 0
    for combo in itertools.product(*doms):
        H = dict(zip(ch, combo))
        if all(seg_ok(H, ell) for ell in range(L)):
            cnt += 1
    return cnt


# ---------------- structure measures ----------------
def moral_graph(inst):
    g = {v: set() for v in range(inst.n)}
    for x in inst.children:
        a, b = inst.par[x]
        for p in (a, b):
            g[x].add(p); g[p].add(x)
        g[a].add(b); g[b].add(a)
    return g


def minfill_tw(g):
    g = {v: set(nb) - {v} for v, nb in g.items()}
    tw = 0
    while g:
        def fill(v):
            nb = list(g[v]); f = 0
            for i in range(len(nb)):
                for j in range(i + 1, len(nb)):
                    if nb[j] not in g[nb[i]]:
                        f += 1
            return f
        v = min(g, key=lambda x: (fill(x), len(g[x]), x))
        nb = g[v]
        tw = max(tw, len(nb))
        for a in nb:
            g[a] |= (nb - {a}); g[a].discard(v)
        del g[v]
    return tw


def exact_tw(g):
    """Subset DP (Bodlaender et al. 2006), n <= 16."""
    V = sorted(g); n = len(V)
    if n == 0: return 0
    idx = {v: k for k, v in enumerate(V)}
    adj = [0] * n
    for v in V:
        for u in g[v]:
            if u != v: adj[idx[v]] |= 1 << idx[u]
    def Qsize(S, v):
        # vertices outside S∪{v} adjacent to the component of v in G[S∪{v}]
        seen = 1 << v; st = [v]; out = 0
        while st:
            w = st.pop()
            nb = adj[w]
            out |= nb & ~S & ~(1 << v)
            nxt = nb & S & ~seen
            while nxt:
                b = nxt & -nxt; nxt ^= b; seen |= b; st.append(b.bit_length() - 1)
        return bin(out & ~seen).count('1')
    TW = {0: -1}
    full = (1 << n) - 1
    for S in range(1, full + 1):
        best = n
        T = S
        while T:
            b = T & -T; T ^= b; v = b.bit_length() - 1
            R = S & ~b
            val = max(TW[R], Qsize(R, v))
            if val < best: best = val
        TW[S] = best
    return TW[full]


def kinship(inst):
    order = sorted(range(inst.n), key=lambda v: (-inst.age[v], v))
    phi = {}
    done = []
    for x in order:
        p = inst.par[x]
        for y in done:
            if p is None:
                val = 0.0
            else:
                val = 0.5 * (phi[(p[0], y)] + phi[(p[1], y)])
            phi[(x, y)] = phi[(y, x)] = val
        phi[(x, x)] = 0.5 if p is None else 0.5 * (1 + phi[(p[0], p[1])])
        done.append(x)
    return phi


def F_of(inst, phi, x):
    p = inst.par[x]
    return 0.0 if p is None else phi[(p[0], p[1])]


def coupling(inst):
    ch = inst.children; L = inst.L
    tp = {x: tuple(sorted(inst.par[x])) for x in ch}
    kids = defaultdict(list)
    for x in ch:
        for p in set(tp[x]):
            kids[p].append(x)
    def seg_edges(ell):
        E = set()
        for p, ks in kids.items():
            if inst.missing[p][ell]:
                for a in range(len(ks)):
                    for b in range(a + 1, len(ks)):
                        E.add((min(ks[a], ks[b]), max(ks[a], ks[b])))
                if inst.par[p] is not None:  # p is itself a child vertex
                    for k in ks:
                        E.add((min(k, p), max(k, p)))
        return E
    fam_of = {x: tp[x] for x in ch}
    fams = sorted(set(fam_of.values()))
    def fam_frac(E):
        par = {f: f for f in fams}
        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]; a = par[a]
            return a
        for a, b in E:
            ra, rb = find(fam_of[a]), find(fam_of[b])
            if ra != rb: par[ra] = rb
        cnt = defaultdict(int)
        for f in fams: cnt[find(f)] += 1
        return max(cnt.values()) / len(fams)
    Eu = set(); fr = []
    for ell in range(L):
        E = seg_edges(ell); Eu |= E; fr.append(fam_frac(E))
    g = {x: set() for x in ch}
    for a, b in Eu:
        g[a].add(b); g[b].add(a)
    return dict(cf=fam_frac(Eu), cf_seg=float(np.mean(fr)), tw_miss=minfill_tw(g),
                n_fam=len(fams), m_edges=len(Eu))


def structure(inst):
    g = moral_graph(inst)
    tw = minfill_tw(g)
    phi = kinship(inst)
    Fs = [F_of(inst, phi, x) for x in inst.children]
    E = 2 * len(inst.children)
    # components of parent-child graph
    adj = defaultdict(set)
    for x in inst.children:
        for p in inst.par[x]:
            adj[x].add(p); adj[p].add(x)
    seen = set(); comps = 0
    for v in range(inst.n):
        if v in seen: continue
        comps += 1; st = [v]; seen.add(v)
        while st:
            w = st.pop()
            for u in adj[w]:
                if u not in seen: seen.add(u); st.append(u)
    return dict(tw=tw, Fbar=float(np.mean(Fs)) if Fs else 0.0, cycle_rank=E - inst.n + comps,
                n=inst.n)


# ---------------- converters (validation) ----------------
def from_generational(N, G, L, parent, route, origins, missing):
    n = N * (G + 1)
    age = [v // N for v in range(n)]
    par = [None] * n; cand = [None] * n
    rt = [None] * n
    for t in range(G):
        for i in range(N):
            x = gen_index(N, t, i)
            par[x] = (gen_index(N, t + 1, int(parent[t, i, 0])), gen_index(N, t + 1, int(parent[t, i, 1])))
            cand[x] = [gen_index(N, t + 1, j) for j in range(N)]
            rt[x] = [int(route[t, i, ell]) for ell in range(L)]
    inst = Inst(n, age, par, cand, L, [a == 0 for a in age])
    inst.route = rt
    inst.origins = [(gen_index(N, t, i), ell) for (t, i, ell) in origins]
    inst.missing = [[bool(missing[v // N, v % N, ell]) if missing is not None else False
                     for ell in range(L)] for v in range(n)]
    return inst
