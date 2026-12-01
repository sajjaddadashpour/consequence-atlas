"""forge_gen.py -- the forgery generators (LOCK sec 2).  Deterministic given (archive, seed, density).  Historian may
review or reuse this script, with the fixed master seed below, to build the fake sets; nothing here reads markers or
scores anything.  Three kinds x forger-knowledge levels:
   kind I   legitimation-style re-dating: the birth year of a recorded child y is moved to another year inside the marriage
            window of its recorded parents (a window taken from marriages.csv).
   kind II  invented marriage: a new marriage row (husband, wife, start year s, end year s+d) that is not in marriages.csv.
            IIa: random pair, any dates.   IIb: a pair that are recorded parents of a child but have no marriage row
            (a 'legitimising' marriage).
   kind III omitted child: a recorded person with >= 1 recorded parent link is removed from the archive.
            IIIn: the person has recorded children (non-leaf).   IIIl: leaf (no recorded children).
Forger level L in {R, 0, 1, 2, 3}: R = uniform proposal, no fitting at all.  r = 0..3: the forger rejects any proposal that
violates a constraint of the locked rule set whose scope lies inside the ball of graph radius r around the target
(constraints outside the ball are invisible to him).  Proposals are common random numbers across levels, so accepted
sets are nested.  access=1: the forger additionally rejects proposals that make some child's candidate set empty at
K_HEAD markers (he can see the DNA channel)."""
import numpy as np
import archive as AR

MASTER = 20261128          # fixed master seed (RNG streams are [MASTER, 7, seed, density, stratum, target, kind])
PMAX = 200                 # proposals tried per forgery before 'no_fit'
W_FILL = 35                # years: open-ended marriage window filled to this width (ASSUMED fertile span)
D_MAX = 40                 # invented marriage lasts 1..40 years (ASSUMED)
REP_IIB = 5                # forgeries per (pair, seed) in stratum IIb
N_IIA = 40                 # forgeries per seed in stratum IIa
LEVELS = ('R', 0, 1, 2, 3)
STRATA = ('I', 'IIa', 'IIb', 'IIIn', 'IIIl')
SCODE = {s: i + 1 for i, s in enumerate(STRATA)}
DCODE = {'headline': 1, 'nosupp': 2, 'recdecay': 3}


def rng_for(seed, density, stratum, j, stream=0):
    return np.random.default_rng([MASTER, 7, seed, DCODE.get(density, 9), SCODE[stratum], j, stream])


def span_of(a_head):
    lo = min(b[0] for b in a_head.binv.values() if b is not None)
    hi = max(d[1] for d in a_head.dwin.values() if d is not None)
    return lo, hi


def marriage_rows(a):
    return [r for r in a.marr if r['h'] in a.alive and r['w'] in a.alive]


def recorded_pairs(a):
    pr = {}
    for (c, role, p) in a.links: pr.setdefault(c, {})[role] = p
    return pr


def targets(a, children):
    """target lists for the five strata, from the (possibly decayed) archive a and the baseline child list."""
    pr = recorded_pairs(a); rows = marriage_rows(a)
    pair_rows = {}
    for r in sorted(rows, key=lambda r: r['id']): pair_rows.setdefault((r['h'], r['w']), []).append(r)
    T = {s: [] for s in STRATA}
    for y in sorted(children):
        if y not in a.alive or a.binv.get(y) is None: continue
        d = pr.get(y, {})
        if len(d) < 2 or (d['father'], d['mother']) not in pair_rows: continue
        r = pair_rows[(d['father'], d['mother'])][0]; s, e = r['s'], r['e']
        if s is None and e is None: continue
        s0 = s if s is not None else e - W_FILL
        e0 = (e + 1) if e is not None else s + W_FILL
        T['I'].append(dict(y=y, win=(s0, e0), row=r['id']))
    rp = sorted({(d['father'], d['mother']) for c, d in pr.items() if len(d) == 2 and c in children})
    for (f, m) in rp:
        if (f, m) not in pair_rows and f in a.alive and m in a.alive: T['IIb'].append(dict(pair=(f, m)))
    parents = {p for (c, role, p) in a.links}
    for z in sorted(a.alive):
        if z in pr:
            T['IIIn' if z in parents else 'IIIl'].append(dict(z=z))
    return T


def _marriage_edit(h, w, s, d, k):
    return ('add_marriage', dict(id=f'FORGED{k}', h=h, w=w, s=s, e=s + d))


def proposals(a, span, stratum, tgt, rng):
    """list of (edits, T) of length <= PMAX (invalid draws are skipped, so fewer are possible)."""
    out = []
    if stratum == 'I':
        y = tgt['y']; lo, hi = a.binv[y]; s0, e0 = tgt['win']; mid = int(round((lo + hi) / 2))
        vals = [v for v in range(s0, e0 + 1) if not (lo <= v <= hi)]
        if not vals: return out
        for v in rng.choice(vals, size=PMAX):
            v = int(v); out.append(([('set_birth', y, (v, v), v - mid)], (y,)))
    elif stratum in ('IIa', 'IIb'):
        men, women = a.men(), a.women(); have = {(r['h'], r['w']) for r in a.marr}
        for k in range(PMAX):
            if stratum == 'IIa':
                h = men[int(rng.integers(len(men)))]; w = women[int(rng.integers(len(women)))]
            else:
                h, w = tgt["pair"]
            s = int(rng.integers(span[0], span[1] + 1)); d = int(rng.integers(1, D_MAX + 1))
            if (h, w) in have: continue
            out.append(([_marriage_edit(h, w, s, d, k)], (h, w)))
    return out


def generate(a, adj, V0, span, stratum, tgt, seed, density, j, marker_ok=None):
    """returns {(level, access): dict(status, tried, edits, T)} for every level and access in (0, 1).
    status: ok | no_fit | no_window | access_reject.  marker_ok(forged_archive, new_violation_ids) -> bool, or None."""
    res = {}
    if stratum in ('IIIn', 'IIIl'):
        z = tgt['z']
        for level in LEVELS:
            scrub = level in (1, 2, 3)         # r>=1 removes every reference to z (links, marriage rows); r<=0 only z's own row
            edits = [('delete_person', z, scrub)]
            forged = AR.apply_edits(a, edits)
            for access in (0, 1):
                st = 'ok'
                if access and (marker_ok is None or not marker_ok(forged, {c for c in AR.violations(forged) if c not in V0})):
                    st = 'access_reject'
                res[(level, access)] = dict(status=st, tried=1, edits=edits, T=(z,))
        return res
    rng = rng_for(seed, density, stratum, j)
    props = proposals(a, span, stratum, tgt, rng)
    memo = {}

    def ev(i):
        if i not in memo:
            edits, T = props[i]; forged = AR.apply_edits(a, edits)
            Vf = AR.violations(forged); new = {c: sc for c, sc in Vf.items() if c not in V0}
            memo[i] = (forged, new, T)
        return memo[i]
    for level in LEVELS:
        for access in (0, 1):
            if not props:
                res[(level, access)] = dict(status='no_window', tried=0, edits=[], T=()); continue
            hit = None; tried = 0
            for i in range(len(props)):
                forged, new, T = ev(i); tried += 1
                if level != 'R':
                    ball = AR.ball(adj, T, level)
                    if any(all(q in ball for q in sc) for sc in new.values()): continue
                if access and (marker_ok is None or not marker_ok(forged, set(new))): continue
                hit = i; break
                # 'R' with access=0 takes proposal 0 unconditionally
            if hit is None: res[(level, access)] = dict(status='no_fit', tried=tried, edits=[], T=())
            else: res[(level, access)] = dict(status='ok', tried=tried, edits=props[hit][0], T=props[hit][1])
    return res
