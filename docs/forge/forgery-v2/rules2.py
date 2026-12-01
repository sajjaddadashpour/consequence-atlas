"""forgery-v2 long-reach rules (LOCK sec 2).  Layers:
  base  = forgery-v1 locked rule set (archive.violations, unchanged: L, M0-M4, I1; every scope within 1 step of an edit)
  dispA = dispensation rows with an explicit canonical degree (Historian's dispensations_supplement.csv, 2 rows)
  dispB = dispensation rows with a relationship term only (6 rows)
  chain = multi-generation age chain: ancestor-descendant at longest recorded path length L >= 2 needs b_desc_hi - b_anc_lo >= L*N
Kinship / ancestry is read ONLY from recorded parent links whose both ends have a record ('alive').  Canonical degree
(Germanic / canonical computation, DERIVED from canon law): for a common ancestor c reached in a steps from husband and b steps
from wife, degree = max(a, b); the couple's degree d_tree = min over common ancestors.  Per dispensation row two clauses:
  CLOSE   : d_tree < d_row  (the record implies a closer kinship than the dispensation states)            -> violated
  WITNESS : the stated pattern is NOT realised AND every ancestor slot of the husband to depth a and of the wife to
            depth b is filled by a recorded person (closed world inside those slots)                      -> violated
  explicit degree d: pattern = 'some common ancestor with max(a,b) = d', slots to depth d on both sides.
  term (a,b): pattern = 'some common ancestor at exactly a steps from husband and b from wife'.
Open world everywhere else: a missing ancestor never creates a violation."""
import csv, hashlib
from v1link import AR

HD = '/workspace/historian/habsburg-pedigree/'
DISP_FILE = 'dispensations_supplement.csv'
DISP_HASH = 'f3740c8eb1d0697bc4b7fe6d41799091f3161604fd239d1f2735665a90052f87'
N_GAP = AR.N_GAP

# LOCKED encoding of the 8 kinship-bearing rows. key: (kind, value, keyword that must appear in the source text)
# term patterns are (steps from husband, steps from wife) to the common ancestor.
ENCODING = {
    'm025_ferdinand_aragon_isabella_castile': ('degree', 3, 'tercer grado'),
    'm032_albert_ii_elisabeth_luxembourg': ('degree', 4, '4. Grad'),
    'm001_philip_iv_mariana': ('term', (1, 2), 'uncle'),                 # uncle-niece
    'm007_philip_ii_anna_austria': ('term', (1, 2), 'Uncle-niece'),
    'm011_charles_ii_inner_austria_maria_anna_1551': ('term', (1, 2), 'Nichte'),
    'm008_philip_ii_mary_portugal': ('term', (2, 2), 'First cousins'),
    'm012_ferdinand_ii_maria_anna_1574': ('term', (2, 2), 'maternal cousin'),
    # Source (Zalama): Isabella I and Manuel I 'eran hijos de hermanas'.  Literal reading: Manuel and Isabella I are first
    # cousins, so Manuel (husband) and Maria (Isabella's daughter) are first cousins once removed: pattern (2, 3).
    # Historian's gloss 'i.e. first cousins' = (2, 2) is kept as ALT for the sensitivity/truth check only (LOCK sec 2.3).
    'm019_manuel_i_maria_aragon': ('term', (2, 3), 'hijos de hermanas'),
}
ALT_M019 = ('term', (2, 2), 'hijos de hermanas')
CONTESTED_IN_SET = ('m025_ferdinand_aragon_isabella_castile',)


def load_disp(encoding=None):
    enc = dict(ENCODING if encoding is None else encoding)
    assert hashlib.sha256(open(HD + DISP_FILE, 'rb').read()).hexdigest() == DISP_HASH
    rows = list(csv.DictReader(open(HD + DISP_FILE, encoding='utf-8')))
    assert len(rows) == 25
    out = []
    for r in rows:
        prec = r['degree_precision']
        if prec == 'none':
            assert r['marriage_id'] not in enc; continue
        kind, val, kw = enc[r['marriage_id']]
        assert kw in r['stated_kinship_text'], (r['marriage_id'], kw)
        if prec == 'explicit_canonical_degree':
            assert kind == 'degree' and r['canonical_degree'].startswith(str(val)), r['marriage_id']
            layer = 'dispA'
        else:
            assert prec == 'relationship_term_only' and kind == 'term'; layer = 'dispB'
        out.append(dict(id=r['marriage_id'], h=r['husband_id'], w=r['wife_id'], kind=kind, val=val, layer=layer,
                        contested=(r['contested'] == 'yes')))
    assert len(out) == 8 and sum(o['layer'] == 'dispA' for o in out) == 2
    return out


def parent_map(a):
    pm = {}
    for (c, role, p) in a.links:
        if c in a.alive and p in a.alive: pm.setdefault(c, {})[role] = p
    return pm


def anc_depths(pm, x, maxd):
    """{ancestor: set of path lengths} for all paths of length <= maxd (x itself at 0)."""
    out = {x: {0}}; fr = [(x, 0)]
    while fr:
        nf = []
        for (q, d) in fr:
            if d == maxd: continue
            for p in pm.get(q, {}).values():
                s = out.setdefault(p, set())
                if d + 1 not in s: s.add(d + 1); nf.append((p, d + 1))
        fr = nf
    return out


def slots_complete(pm, x, d):
    if d == 0: return True
    pr = pm.get(x, {})
    return 'father' in pr and 'mother' in pr and slots_complete(pm, pr['father'], d - 1) and slots_complete(pm, pr['mother'], d - 1)


def slot_persons(pm, x, d):
    out = {x}
    if d == 0: return out
    for p in pm.get(x, {}).values(): out |= slot_persons(pm, p, d - 1)
    return out


def path_nodes(pm, x, c, k):
    """persons on some path of length exactly k from x up to ancestor c."""
    if k == 0: return {x} if x == c else set()
    out = set()
    for p in pm.get(x, {}).values():
        s = path_nodes(pm, p, c, k - 1)
        if s: out |= s | {x}
    return out


def degree_info(pm, h, w, maxd=8):
    A = anc_depths(pm, h, maxd); B = anc_depths(pm, w, maxd)
    best = None
    for c in A:
        if c in B:
            a, b = min(A[c]), min(B[c]); d = max(a, b)
            if best is None or (d, a, b, c) < best: best = (d, a, b, c)
    return best, A, B


def disp_violations(a, rows, pm=None):
    pm = parent_map(a) if pm is None else pm; V = {}
    for r in rows:
        h, w = r['h'], r['w']
        if h not in a.alive or w not in a.alive: continue          # a missing spouse is caught by I1 / not checkable
        best, A, B = degree_info(pm, h, w)
        if r['kind'] == 'degree': d_row = r['val']; ah, bw = d_row, d_row
        else: ah, bw = r['val']; d_row = max(ah, bw)
        if best is not None and best[0] < d_row:
            d, x1, x2, c = best
            V[f"{r['layer']}|CLOSE|{r['id']}"] = tuple(sorted(path_nodes(pm, h, c, x1) | path_nodes(pm, w, c, x2)))
        if r['kind'] == 'degree': realised = best is not None and best[0] == d_row
        else: realised = any(ah in A[c] and bw in B[c] for c in A if c in B)
        if not realised and slots_complete(pm, h, ah) and slots_complete(pm, w, bw):
            V[f"{r['layer']}|WITNESS|{r['id']}"] = tuple(sorted(slot_persons(pm, h, ah) | slot_persons(pm, w, bw)))
    return V


def chain_violations(a, pm=None, N=N_GAP):
    """longest recorded path length L(anc, desc) >= 2; violated iff b_desc_hi - b_anc_lo < L*N (both births non-blank)."""
    pm = parent_map(a) if pm is None else pm; V = {}
    # longest path to each ancestor (DAG; cycle -> error)
    memo = {}
    def longest(x, stack=()):
        if x in memo: return memo[x]
        if x in stack: raise ValueError('cycle in recorded links at ' + x)
        res = {}
        for p in pm.get(x, {}).values():
            res.setdefault(p, (1, p))
            if res[p][0] < 1: res[p] = (1, p)
            for q, (L, via) in longest(p, stack + (x,)).items():
                if q not in res or res[q][0] < L + 1: res[q] = (L + 1, p)
        memo[x] = res; return res
    for x in sorted(a.alive):
        bx = a.binv.get(x)
        if bx is None: continue
        for q, (L, via) in longest(x).items():
            if L < 2: continue
            bq = a.binv.get(q)
            if bq is None: continue
            if bx[1] - bq[0] < L * N:
                # scope: x, q and the persons on one longest path
                path = [x]; cur = x
                while cur != q:
                    nxt = longest(cur)[q][1]; path.append(nxt); cur = nxt
                V[f'chain|{x}|{q}'] = tuple(sorted(set(path)))
    return V


def all_violations(a, rows):
    """{constraint id: scope}; ids are prefixed by layer (base ids are the v1 ids, prefixed 'base|')."""
    pm = parent_map(a)
    V = {'base|' + k: v for k, v in AR.violations(a).items()}
    V.update(disp_violations(a, rows, pm)); V.update(chain_violations(a, pm))
    return V


def layer_of(cid): return cid.split('|', 1)[0]
LAYERS = {'base': ('base',), 'dispA': ('dispA',), 'dispB': ('dispB',), 'dispC': ('dispA', 'dispB'), 'chain': ('chain',),
          'base+dispC': ('base', 'dispA', 'dispB'), 'base+chain': ('base', 'chain'), 'all': ('base', 'dispA', 'dispB', 'chain')}
