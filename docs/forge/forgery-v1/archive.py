"""forgery-v1 archive model: records, locked rule set (constraints with scopes), forger-visibility radius.
Generic over data (real Habsburg or synthetic toy). The rule predicates are the archive-depth v2 S1 predicates
(time-order gap N, mother age, parent alive) applied to RECORDED links, plus marriage / integrity rules (LOCK sec 3)."""
import datetime
from collections import deque

N_GAP = 14; AMAX = 50; DDAYS = 300      # v2 headline N = 14; v1 A3(g) D = 300 d; mother age <= 50
MARR_MIN_AGE = 14                        # ASSUMED, = N_GAP (marriage not before age 14)


def gap_excluded(child_iv, cand_iv, N):
    """v2 births.gap_excluded, verbatim logic: exclude iff cb_hi - pb_lo < N; blank never excludes."""
    if child_iv is None or cand_iv is None: return False
    return child_iv[1] - cand_iv[0] < N


def shift_year(d, dy):
    try: return d.replace(year=d.year + dy)
    except ValueError: return d.replace(year=d.year + dy, day=28)


class Arch:
    """Mutable record store. Fields: sex, binv (birth interval|None), dwin (death window|None), dayb/dayd (date,cal)|None,
    links [(child, role, parent)], marr [dict(id,h,w,s,e)], alive (set of person ids that have a row)."""
    def clone(self):
        b = Arch.__new__(Arch)
        b.sex = self.sex; b.dwin = self.dwin; b.dayd = self.dayd           # never edited in place
        b.binv = dict(self.binv); b.dayb = dict(self.dayb)
        b.links = list(self.links); b.marr = list(self.marr); b.alive = set(self.alive)
        return b

    def men(self): return sorted(p for p in self.alive if self.sex[p] == 'M')
    def women(self): return sorted(p for p in self.alive if self.sex[p] == 'F')


# ---------- v2 S1 predicates (exclusion of a candidate parent for child x)
def father_cut(a, x, f):
    cb = a.binv.get(x)
    if cb is None: return False
    cday = a.dayb.get(x); excl = None
    if cday is not None:
        fd = a.dayd.get(f)
        if fd is not None and fd[1] == cday[1] and fd[1]:
            excl = (cday[0] - fd[0]).days > DDAYS
    if excl is None:
        w = a.dwin.get(f); excl = w is not None and w[1] <= cb[0] - 2
    return bool(excl or gap_excluded(cb, a.binv.get(f), N_GAP))


def mother_cut(a, x, m):
    cb = a.binv.get(x)
    if cb is None: return False
    md = a.dwin.get(m); mb = a.binv.get(m)
    if md is not None and md[1] < cb[0]: return True
    if mb is not None and (cb[0] - mb[1] - 1 > AMAX): return True
    return gap_excluded(cb, mb, N_GAP)


def s1_sets(a, x):
    """candidate fathers / mothers of child x after S1 (v2 life_sets2, rule 'v2')."""
    fs = [f for f in a.men() if f != x]; ms = [m for m in a.women() if m != x]
    if a.binv.get(x) is None: return fs, ms
    return [f for f in fs if not father_cut(a, x, f)], [m for m in ms if not mother_cut(a, x, m)]


# ---------- constraint set: id -> scope (tuple of persons).  Violated = infeasible for every value consistent with intervals.
def violations(a):
    V = {}
    for (c, role, p) in a.links:
        if c not in a.alive or p not in a.alive:
            V[f'I1|{c}|{role}|{p}'] = (c, p); continue
        if (father_cut(a, c, p) if role == 'father' else mother_cut(a, c, p)):
            V[f'L|{c}|{role}'] = (c, p)
    for p in a.alive:                                                  # M0 own record: birth not after death
        b, d = a.binv.get(p), a.dwin.get(p)
        if b is not None and d is not None and b[0] > d[1]: V[f'M0|{p}'] = (p,)
    for r in a.marr:
        for q in (r['h'], r['w']):
            if q and q not in a.alive: V[f"I1m|{r['id']}|{q}"] = tuple(x for x in (r['h'], r['w']) if x); break
    rows = [r for r in a.marr if r['h'] in a.alive and r['w'] in a.alive]      # both spouses recorded
    for r in rows:
        s, e = r['s'], r['e']
        if s is not None:
            for q in (r['h'], r['w']):
                b, d = a.binv.get(q), a.dwin.get(q)
                if (b is not None and s - b[0] < MARR_MIN_AGE) or (d is not None and s > d[1]):
                    V[f"M2|{r['id']}"] = (r['h'], r['w'])
        if s is not None and e is not None and e < s: V[f"M3|{r['id']}"] = (r['h'], r['w'])
    pr = {}
    for (c, role, p) in a.links:
        if c in a.alive: pr.setdefault(c, {})[role] = p
    for c, d in pr.items():                                            # M1: child inside a marriage window of its recorded parents
        if len(d) < 2: continue
        f, m = d['father'], d['mother']; cb = a.binv.get(c)
        rr = [r for r in rows if r['h'] == f and r['w'] == m]
        if cb is None or not rr or f not in a.alive or m not in a.alive: continue
        ok = any(not ((r['s'] is not None and r['s'] > cb[1]) or (r['e'] is not None and r['e'] < cb[0] - 1)) for r in rr)
        if not ok: V[f'M1|{c}'] = (c, f, m)
    byp = {}
    for r in a.marr:
        for q in (r['h'], r['w']):
            if q and q in a.alive and r['s'] is not None: byp.setdefault(q, []).append(r)
    for q, rs in byp.items():                                          # M4: serial (non-overlapping) marriages
        rs = sorted(rs, key=lambda r: (r['s'], r['id']))
        for A, B in zip(rs, rs[1:]):
            if A['e'] is not None and B['s'] < A['e']:
                V[f"M4|{A['id']}|{B['id']}"] = tuple(sorted({x for x in (A['h'], A['w'], B['h'], B['w']) if x and x in a.alive}))
    return V


def adjacency(a):
    adj = {p: set() for p in a.alive}
    for (c, role, p) in a.links:
        if c in adj and p in adj: adj[c].add(p); adj[p].add(c)
    for r in a.marr:
        if r['h'] in adj and r['w'] in adj: adj[r['h']].add(r['w']); adj[r['w']].add(r['h'])
    return adj


def ball(adj, T, r):
    """persons within graph distance <= r of the target set T (pre-forgery archive)."""
    seen = {t: 0 for t in T if t in adj}; dq = deque(seen)
    while dq:
        u = dq.popleft()
        if seen[u] == r: continue
        for v in adj[u]:
            if v not in seen: seen[v] = seen[u] + 1; dq.append(v)
    return set(seen)


def scope_radius(adj, T, scope):
    """smallest r with scope inside ball(T, r) (BIG if unreachable)."""
    dist = {t: 0 for t in T if t in adj}; dq = deque(dist)
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if v not in dist: dist[v] = dist[u] + 1; dq.append(v)
    return max((dist.get(q, 99) for q in scope), default=0)


# ---------- edits (the forgery operations)
def apply_edits(a, edits):
    b = a.clone()
    for e in edits:
        op = e[0]
        if op == 'set_birth':
            _, pid, iv, dy = e
            b.binv[pid] = iv
            if b.dayb.get(pid) is not None and dy:
                d, cal = b.dayb[pid]; b.dayb[pid] = (shift_year(d, dy), cal)
        elif op == 'add_marriage':
            b.marr.append(dict(e[1]))
        elif op == 'delete_person':
            _, z, scrub = e
            b.alive.discard(z); b.binv.pop(z, None); b.dayb.pop(z, None)
            if scrub:
                b.links = [l for l in b.links if l[0] != z and l[2] != z]
                b.marr = [r for r in b.marr if r['h'] != z and r['w'] != z]
        else: raise ValueError(op)
    return b
