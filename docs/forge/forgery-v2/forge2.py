"""forgery-v2 generators (LOCK sec 3).  Kinds I, IIa, IIb, IIIn reuse forgery-v1 forge_gen proposals/targets UNCHANGED
(imported, hash-checked); new kind V (altered parentage).  The forger knows ALL v2 rule layers (base + dispensations +
age chain) but sees only constraints whose scope lies inside the graph ball of radius r around the target (pre-forgery
adjacency: parent links + marriage rows), exactly as v1.  Levels R (uniform proposal, no fitting), r = 0..3.  Marker
access is not modelled in v2 (access = 0 only).  Proposals are common random numbers across levels (nested acceptance).
  kind V   target = (child x with both recorded parents, role father|mother).  Proposal: replace that recorded parent by a
           uniformly drawn person of the same sex who has a record, is not x, not the current parent and not a recorded
           descendant of x (no cycles; ASSUMED part of 'careful by construction' at every level, incl. R)."""
import numpy as np
from v1link import AR, FG
import rules2 as R

MASTER2 = 20261129
PMAX = FG.PMAX
LEVELS = ('R', 0, 1, 2, 3)
STRATA = ('I', 'IIa', 'IIb', 'IIIn', 'V')
SCODE = {s: i + 1 for i, s in enumerate(STRATA)}
DCODE = FG.DCODE


def rng_v(seed, density, j):
    return np.random.default_rng([MASTER2, 17, seed, DCODE.get(density, 9), SCODE['V'], j])


def descendants(a, x):
    ch = {}
    for (c, role, p) in a.links: ch.setdefault(p, set()).add(c)
    out = set(); st = [x]
    while st:
        u = st.pop()
        for c in ch.get(u, ()):
            if c not in out: out.add(c); st.append(c)
    return out


def targets_v(a, children):
    pr = {}
    for (c, role, p) in a.links: pr.setdefault(c, {})[role] = p
    T = []
    for x in sorted(children):
        d = pr.get(x, {})
        if x in a.alive and len(d) == 2:
            for role in ('father', 'mother'): T.append(dict(x=x, role=role, old=d[role]))
    return T


def apply2(a, edits):
    plain = [e for e in edits if e[0] != 'set_parent']
    b = AR.apply_edits(a, plain) if plain else a.clone()
    for e in edits:
        if e[0] == 'set_parent':
            _, x, role, p = e
            b.links = sorted([l for l in b.links if not (l[0] == x and l[1] == role)] + [(x, role, p)])
    return b


def proposals_v(a, tgt, rng):
    x, role, old = tgt['x'], tgt['role'], tgt['old']
    sx = 'M' if role == 'father' else 'F'
    desc = descendants(a, x)
    pool = sorted(p for p in a.alive if a.sex[p] == sx and p != x and p != old and p not in desc)
    if not pool: return []
    return [([('set_parent', x, role, pool[int(k)])], (x, old, pool[int(k)])) for k in rng.integers(len(pool), size=PMAX)]


def targets_all(a, children):
    T = FG.targets(a, set(children))
    return {'I': T['I'], 'IIa': [], 'IIb': T['IIb'], 'IIIn': T['IIIn'], 'V': targets_v(a, children)}


def generate(a, adj, V0, span, stratum, tgt, seed, density, j, rows):
    """{level: dict(status, tried, edits, T)}; forged violations = R.all_violations(forged, rows)."""
    res = {}
    if stratum == 'IIIn':
        z = tgt['z']
        for level in LEVELS:
            edits = [('delete_person', z, level in (1, 2, 3))]
            res[level] = dict(status='ok', tried=1, edits=edits, T=(z,))
        return res
    if stratum == 'V': props = proposals_v(a, tgt, rng_v(seed, density, j))
    else: props = FG.proposals(a, span, stratum, tgt, FG.rng_for(seed, density, stratum, j))
    memo = {}

    def ev(i):
        if i not in memo:
            edits, T = props[i]; forged = apply2(a, edits)
            Vf = R.all_violations(forged, rows); memo[i] = {c: sc for c, sc in Vf.items() if c not in V0}
        return memo[i]
    for level in LEVELS:
        if not props: res[level] = dict(status='no_window', tried=0, edits=[], T=()); continue
        hit = None; tried = 0
        for i in range(len(props)):
            new = ev(i) if level != 'R' else None; tried += 1
            if level != 'R':
                T = props[i][1]; ball = AR.ball(adj, T, level)
                if any(all(q in ball for q in sc) for sc in new.values()): continue
            hit = i; break
        if hit is None: res[level] = dict(status='no_fit', tried=tried, edits=[], T=())
        else: res[level] = dict(status='ok', tried=tried, edits=props[hit][0], T=props[hit][1])
    return res
