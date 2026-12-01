"""Arm HB (LOCK §4.3 + A1(d) + A3). Habsburg tree with real channels: S1 life windows -> S2 marriages -> S3 markers.
Ground truth = recorded tree (parent_links.csv). Markers simulated on the biological tree (= recorded unless nu)."""
import csv, math, hashlib, importlib.util, datetime
from collections import defaultdict
import numpy as np

HD = '/workspace/historian/habsburg-pedigree/'
FROZEN = {
    'parent_links.csv': 'e587ba5ede678531', 'marriages.csv': '371bb268947b1914', 'life_windows.csv': '90cb12b9d11cf9b8',
    'pedigree.csv': 'ce7d794b4cfe42e7', 'check_constraints.py': 'f8126b2c8d8cd3bf',
    'life_days.csv': '88509b91122e91a366f76dfe409b6544986f570c44c75fdc9f4ea68f85e9ad32',
    'check_constraints_married_off.py': 'c90e192f1328f65f33472186a39df8a885fbcdd228624fb2ee531626342873b5',
}
KMAX = 400
KGRID = (8, 16, 24, 32, 40, 51, 64, 80, 100, 128, 160, 200, 256, 320, 400)
BIG = 10 ** 9
E_TRIO = (0.28125, 0.1875); E_PP = (0.21875, 0.125)


def sha(fn):
    return hashlib.sha256(open(HD + fn, 'rb').read()).hexdigest()


def check_hashes():
    bad = {f: sha(f) for f, h in FROZEN.items() if not sha(f).startswith(h)}
    assert not bad, bad
    return True


def yri(v):
    v = (v or '').strip()
    try: return int(v)
    except ValueError: return None


def dday(s):
    try: return datetime.date.fromisoformat(s.strip())
    except Exception: return None


class Data:
    def __init__(self):
        check_hashes()
        self.people = {r['id']: r for r in csv.DictReader(open(HD + 'pedigree.csv', encoding='utf-8'))}
        self.life = {r['person_id']: r for r in csv.DictReader(open(HD + 'life_windows.csv', encoding='utf-8'))}
        self.days = {r['person_id']: r for r in csv.DictReader(open(HD + 'life_days.csv', encoding='utf-8'))}
        self.marr = list(csv.DictReader(open(HD + 'marriages.csv', encoding='utf-8')))
        links = [r for r in csv.DictReader(open(HD + 'parent_links.csv', encoding='utf-8')) if r['source'].strip() and r['confidence'].strip()]
        self.par = defaultdict(dict)
        for r in links: self.par[r['child_id']][r['parent_role']] = r['parent_id']
        self.n_links = len(links)
        self.ids = sorted(self.people)
        self.men = [p for p in self.ids if self.people[p]['sex'] == 'M']
        self.women = [p for p in self.ids if self.people[p]['sex'] == 'F']
        self.children = [p for p in self.ids if len(self.par.get(p, {})) == 2]
        # genealogy incl. anonymous founders for one-parent children (v5 A1(2) convention)
        self.gid = list(self.ids); bio = {}
        for c in self.ids:
            d = self.par.get(c, {})
            if len(d) == 2: bio[c] = (d['father'], d['mother'])
            elif len(d) == 1:
                a = 'anon_' + c; self.gid.append(a)
                bio[c] = (d['father'], a) if 'father' in d else (a, d['mother'])
        self.rec = bio
        order = []; seen = set()
        def visit(v):
            if v in seen: return
            seen.add(v)
            for p in bio.get(v, ()): visit(p)
            order.append(v)
        for v in self.gid: visit(v)
        self.order = order; self.gi = {v: i for i, v in enumerate(order)}
        self.phi = self.kinship()

    def kinship(self):
        n = len(self.order); phi = np.zeros((n, n))
        for i, v in enumerate(self.order):
            pr = self.rec.get(v)
            if pr is None:
                phi[i, i] = 0.5
            else:
                f, m = self.gi[pr[0]], self.gi[pr[1]]
                phi[i, i] = 0.5 * (1 + phi[f, m])
                for j in range(i):
                    phi[i, j] = phi[j, i] = 0.5 * (phi[f, j] + phi[m, j])
        return phi

    def F(self, pid):
        f, m = self.rec[pid]; return self.phi[self.gi[f], self.gi[m]]

    # ---- dates
    def year(self, pid, field):
        lw = self.life.get(pid, {}); v = yri(lw.get(field))
        return v if v is not None else yri(self.people.get(pid, {}).get(field))

    def ywin(self, pid, field):
        """year interval; uncertain widened by +-2 (R4)."""
        y = self.year(pid, field)
        if y is None: return None
        unc = (self.life.get(pid, {}).get(field.replace('_year', '_uncertain')) or '').strip().lower() == 'yes'
        return (y - 2, y + 2) if unc else (y, y)

    def dayinfo(self, pid, kind):
        r = self.days.get(pid, {})
        if r.get(kind + '_precision') != 'day' or not (r.get(kind + '_flag') or '').startswith('ok'): return None
        d = dday(r.get(kind + '_date', ''))
        return None if d is None else (d, r.get(kind + '_calendar'))

    # ---- S1 life windows (R4, A1(d), A3(g))
    def life_sets(self, x, amin=13, amax=50, D=300, father_rule='day'):
        """allowed fathers / mothers for child x; product set. Returns (fathers, mothers, info)."""
        cb = self.ywin(x, 'birth_year')
        fs = [f for f in self.men if f != x]; ms = [m for m in self.women if m != x]
        info = dict(day_child=False, n_day_pairs=0, n_fallback_pairs=0)
        if cb is None: return fs, ms, dict(info, unconstrained=True)
        cday = self.dayinfo(x, 'birth'); info['day_child'] = cday is not None
        okf = []
        for f in fs:
            excl = None
            if father_rule == 'day' and cday is not None:
                fd = self.dayinfo(f, 'death')
                if fd is not None and fd[1] == cday[1] and fd[1]:
                    info['n_day_pairs'] += 1
                    excl = (cday[0] - fd[0]).days > D
            if excl is None:
                info['n_fallback_pairs'] += 1
                w = self.ywin(f, 'death_year'); excl = w is not None and w[1] <= cb[0] - 2
            if not excl: okf.append(f)
        okm = []
        for m in ms:
            md = self.ywin(m, 'death_year'); mb = self.ywin(m, 'birth_year'); ex = False
            if md is not None and md[1] < cb[0]: ex = True
            if mb is not None and (cb[1] - mb[0] < amin or cb[0] - mb[1] - 1 > amax): ex = True
            if not ex: okm.append(m)
        return okf, okm, dict(info, unconstrained=False)

    # ---- S2 marriages, MW = on (records-only applicability, R6)
    def mw_on(self, x, flags):
        cb = self.year(x, 'birth_year')
        rows = [r for r in self.marr if r['husband_id'] in self.people and r['wife_id'] in self.people
                and r['independent_of_parentage'] in flags]
        ok = set()
        for r in rows:
            my, ey = yri(r['marriage_year']), yri(r['end_year'])
            if cb is not None and ((my is not None and my > cb) or (ey is not None and ey < cb - 1)): continue
            ok.add((r['husband_id'], r['wife_id']))
        return ok if ok else None  # None = unconstrained

    # ---- Historian compat (V7) and descriptive answer-reading clause
    def compat(self, x, lo=13, hi=50, slack=1, flags=None):
        cb = self.year(x, 'birth_year')
        fs = [f for f in self.men if f != x]; ms = [m for m in self.women if m != x]
        if cb is None: lf, lm = fs, ms
        else:
            lf = [f for f in fs if not (self.year(f, 'death_year') is not None and self.year(f, 'death_year') < cb - slack)]
            lm = []
            for m in ms:
                b, d = self.year(m, 'birth_year'), self.year(m, 'death_year')
                if (b is not None and (cb - b < lo or cb - b > hi)) or (d is not None and d < cb): continue
                lm.append(m)
        life = {(f, m) for f in lf for m in lm}
        U = {(f, m) for f in fs for m in ms}
        rows = [r for r in self.marr if r['husband_id'] in self.people and r['wife_id'] in self.people
                and (flags is None or r['independent_of_parentage'] in flags)]
        by = defaultdict(list)
        for r in rows: by[(r['husband_id'], r['wife_id'])].append(r)
        tp = self.rec[x]
        if tp not in by: mar = U
        else:
            mar = set()
            for k, rs in by.items():
                for r in rs:
                    my, ey = yri(r['marriage_year']), yri(r['end_year'])
                    if cb is None or not ((my is not None and my > cb) or (ey is not None and ey < cb - slack)):
                        mar.add(k); break
        return len(life), len(mar), len(life & mar)


def load_married_off():
    check_hashes()
    spec = importlib.util.spec_from_file_location('cc_moff', HD + 'check_constraints_married_off.py')
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod


class Markers:
    """Per seed: genotypes on the biological tree for nu, survival, errors. RNG [20261127, 3, seed, stream]."""
    def __init__(self, D: Data, seed):
        self.D = D; self.seed = seed
        rg = lambda s: np.random.default_rng([20261127, 3, seed, s])
        n = len(D.order); self.n = n
        g1 = rg(1)
        self.found = g1.integers(0, 2, size=(n, 2, KMAX), dtype=np.int8)       # founder alleles
        self.trans = g1.integers(0, 2, size=(n, 2, KMAX), dtype=np.int8)       # which grand-allele passed
        self.outside = g1.integers(0, 2, size=(n, 2, KMAX), dtype=np.int8)     # outside father per child (nu)
        self.mt_found = g1.integers(0, 20, size=n)
        self.u_surv = rg(2).random((n, KMAX), dtype=np.float32)
        self.u_mt = rg(2).random(n)
        g4 = rg(4); self.u_err = g4.random((n, KMAX), dtype=np.float32); self.err_off = g4.integers(1, 3, size=(n, KMAX), dtype=np.int8)
        self.u_np = rg(5).random(n)
        self.cache = {}

    def genotypes(self, nu):
        if nu in self.cache: return self.cache[nu]
        D = self.D; hap = np.zeros((self.n, 2, KMAX), np.int8); nonpat = np.zeros(self.n, bool)
        for i, v in enumerate(D.order):
            pr = D.rec.get(v)
            if pr is None: hap[i] = self.found[i]; continue
            f, m = D.gi[pr[0]], D.gi[pr[1]]
            if nu > 0 and v in D.par and 'father' in D.par[v] and self.u_np[i] < nu:
                nonpat[i] = True
                fh = self.outside[i]
            else:
                fh = hap[f]
            ar = np.arange(KMAX)
            hap[i, 0] = fh[self.trans[i, 0], ar]
            hap[i, 1] = hap[m][self.trans[i, 1], ar]
        g = hap.sum(1).astype(np.int8)
        mt = np.zeros(self.n, int)
        for i, v in enumerate(D.order):
            pr = D.rec.get(v); mt[i] = self.mt_found[i] if pr is None else mt[D.gi[pr[1]]]
        self.cache[nu] = (g, mt, nonpat); return self.cache[nu]

    def observed(self, nu, eps, decay):
        g, mt, nonpat = self.genotypes(nu); g = g.astype(np.int16).copy()
        if eps > 0:
            e = self.u_err < eps; g[e] = (g[e] + self.err_off[e]) % 3
        mt_ok = np.ones(self.n, bool)
        if decay:
            b = np.array([self.D.year(v, 'birth_year') if v in self.D.people else None for v in self.D.order], dtype=object)
            b = np.array([1500 if x is None else x for x in b], float)
            s = 2 ** (-(2026 - b) / 260.5); g[self.u_surv >= s[:, None].astype(np.float32)] = -1
            mt_ok = self.u_mt < 2 ** (-(2026 - b) / 521)
        return g, mt, mt_ok, nonpat


def first_idx(mask):
    """mask (..., K) -> first True index + 1 (number of markers needed), BIG if none."""
    any_ = mask.any(-1); return np.where(any_, mask.argmax(-1) + 1, BIG)


def spearman(a, b):
    from scipy.stats import spearmanr
    a = np.asarray(a, float); b = np.asarray(b, float)
    if np.all(a == a[0]) or np.all(b == b[0]): return float('nan')
    return float(spearmanr(a, b).correlation)


def k0_pairs(nww, nhr, e):
    for k in range(0, 5000):
        if nww * (1 - e[0]) ** k + nhr * (1 - e[1]) ** k <= 0.05: return k


def evaluate(D: Data, M: Markers, cfg, debug=False):
    """cfg: nu, eps, decay, mt, mode ('off'|'on_yes'|'on_yp'|'moff_all'|'moff_yes'), amin, amax, Dd, father_rule, trio."""
    g, mt, mt_ok, nonpat = M.observed(cfg['nu'], cfg['eps'], cfg['decay'])
    gi = D.gi
    mi = np.array([gi[v] for v in D.men]); wi = np.array([gi[v] for v in D.women])
    moff = load_married_off() if cfg['mode'].startswith('moff') else None
    per_child = []; links = []
    grid = np.array(KGRID)
    out = dict(UT=np.zeros(len(KGRID), int), UBW=np.zeros(len(KGRID), int), NU=np.zeros(len(KGRID), int),
               EMPTY=np.zeros(len(KGRID), int), conflict=np.zeros(len(KGRID), int))
    Ftot = 0.0; S1 = 0.0; S2 = 0.0; Sk = np.zeros(len(KGRID))
    for x in D.children:
        xi = gi[x]; tf, tm = D.rec[x]
        X = g[xi]
        Fm = g[mi]; Wm = g[wi]
        def opp(C):
            return ((X == 0) & (C == 2)) | ((X == 2) & (C == 0))
        kf = first_idx(opp(Fm)); km = first_idx(opp(Wm))            # per-parent exclusion index per candidate
        if cfg['mt']:
            mex = (mt[wi] != mt[xi]) & mt_ok[wi] & mt_ok[xi]; km = np.where(mex, 0, km)
        # markers-only per-link (A2b/B1): candidates = all persons of parent's sex except x
        for role, cands, kk, t in (('father', D.men, kf, tf), ('mother', D.women, km, tm)):
            sel = [j for j, c in enumerate(cands) if c != x]
            ti = cands.index(t)
            false = [j for j in sel if j != ti]
            kl = max(kk[j] for j in false); kin = float(np.mean([D.phi[gi[t], gi[cands[j]]] for j in false]))
            links.append(dict(child=x, role=role, k_link=int(min(kl, KMAX + 1)), k_true=int(min(kk[ti], KMAX + 1)), kin=kin))
        # S1
        U_f = [f for f in D.men if f != x]; U_m = [m for m in D.women if m != x]
        nU = len(U_f) * len(U_m); Ftot += math.log2(nU)
        lf, lm, info = D.life_sets(x, cfg['amin'], cfg['amax'], cfg['Dd'], cfg['father_rule'])
        P = [(f, m) for f in lf for m in lm]
        S1 += math.log2(nU) - math.log2(max(len(P), 1))
        if cfg['mode'] in ('on_yes', 'on_yp'):
            ok = D.mw_on(x, ('yes',) if cfg['mode'] == 'on_yes' else ('yes', 'partial'))
            if ok is not None: P = [p for p in P if p in ok]
        elif moff is not None:
            rows = moff.all_flagged_marriages(D.marr, None if cfg['mode'] == 'moff_all' else ('yes',))
            allp = [(f, m) for f in U_f for m in U_m]
            kept, _, _ = moff.marriage_off_candidates(x, D.year(x, 'birth_year'), rows, 1, allp)
            P = [p for p in P if p in kept]
        S2 += math.log2(nU) - math.log2(max(len(P), 1))
        fidx = {f: j for j, f in enumerate(D.men)}; midx = {m: j for j, m in enumerate(D.women)}
        pf = np.array([fidx[f] for f, m in P], int); pm = np.array([midx[m] for f, m in P], int)
        istrue = np.array([(f, m) == (tf, tm) for f, m in P], bool)
        if cfg['trio'] and len(P):
            Fg = Fm[pf]; Mg = Wm[pm]; ok3 = (Fg >= 0) & (Mg >= 0) & (X >= 0)
            inc = (((X == 0) & ((Fg == 2) | (Mg == 2))) | ((X == 2) & ((Fg == 0) | (Mg == 0))) |
                   ((X == 1) & (((Fg == 0) & (Mg == 0)) | ((Fg == 2) & (Mg == 2))))) & ok3
            kp = np.minimum(first_idx(inc), np.minimum(kf[pf], km[pf * 0 + pm]))
        else:
            kp = np.minimum(kf[pf], km[pm]) if len(P) else np.zeros(0, int)
        # outcomes on the grid
        for a, k in enumerate(KGRID):
            surv = kp > k
            ns = int(surv.sum()); tin = bool((surv & istrue).any())
            if ns == 0: out['EMPTY'][a] += 1
            elif ns == 1: out['UT' if tin else 'UBW'][a] += 1
            else: out['NU'][a] += 1
            out['conflict'][a] += int(kf[fidx[tf]] <= k) + int(km[midx[tm]] <= k)
            Sk[a] += math.log2(nU) - math.log2(max(ns, 1))
        # exact k_child (smallest k with UT)
        true_in = bool(istrue.any()); ktrue = int(kp[istrue][0]) if true_in else 0
        kfalse = int(kp[~istrue].max()) if (~istrue).any() else 0
        kc = kfalse if (true_in and kfalse < ktrue) else BIG
        if kfalse > KMAX: kc = BIG
        nww = int(sum(1 for (f, m) in P if f != tf and m != tm)); nhr = int(sum(1 for (f, m) in P if (f == tf) != (m == tm)))
        kin = float(np.mean([(D.phi[gi[tf], gi[f]] + D.phi[gi[tm], gi[m]]) / 2 for (f, m) in P if (f, m) != (tf, tm)])) if len(P) > 1 else float('nan')
        per_child.append(dict(child=x, n_pairs=len(P), true_in=true_in, n_ww=nww, n_hr=nhr, k_child=int(min(kc, KMAX + 1)),
                              kin=kin, F=float(D.F(x)), day_child=info['day_child'], n_day_pairs=info['n_day_pairs'],
                              n_fallback_pairs=info['n_fallback_pairs'], life_unconstrained=info['unconstrained']))
    ut = out['UT']
    k_tree = next((k for k, u in zip(KGRID, ut) if u == len(D.children)), None)
    kl = np.array([l['k_link'] for l in links])
    k95_link = next((k for k in range(KMAX + 1) if np.mean(kl <= k) >= 0.95), None)
    res = dict({k: v.tolist() for k, v in out.items()}, k_tree=k_tree, k95_link=k95_link, F_bits=Ftot, S1_bits=S1, S2_bits=S2,
               Sk_bits=Sk.tolist(), n_nonpat=int(nonpat.sum()),
               spearman_B1=spearman(kl, [l['kin'] for l in links]), per_child=per_child, links=links)
    return res


def configs():
    base = dict(nu=0.0, eps=0.0, decay=False, mt=False, mode='off', amin=13, amax=50, Dd=300, father_rule='day', trio=False)
    C = {'headline': dict(base), 'headline_trio': dict(base, trio=True), 'headline_mt': dict(base, mt=True),
         'year_rule': dict(base, father_rule='year'), 'year_rule_trio': dict(base, father_rule='year', trio=True),
         'on_yes': dict(base, mode='on_yes'), 'on_yp': dict(base, mode='on_yp'),
         'moff_all': dict(base, mode='moff_all'), 'moff_yes': dict(base, mode='moff_yes'),
         'moff_all_trio': dict(base, mode='moff_all', trio=True), 'decay': dict(base, decay=True), 'decay_mt': dict(base, decay=True, mt=True)}
    for nu in (0.01, 0.02): C[f'nu{nu}'] = dict(base, nu=nu)
    for e in (0.001, 0.01, 0.05): C[f'eps{e}'] = dict(base, eps=e)
    for D_ in (280, 320): C[f'D{D_}'] = dict(base, Dd=D_)
    for a in (12, 13, 14):
        for b in (45, 50, 55):
            if (a, b) != (13, 50): C[f'a{a}_{b}'] = dict(base, amin=a, amax=b)
    return C
