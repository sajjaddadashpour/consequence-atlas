"""archive-depth v2 Arm HB (LOCK v2 §3). Reuses v1 armhb.py (Data, Markers, first_idx, spearman, k0_pairs),
imported unchanged from /workspace/physics/archive-depth-v1 and hash-checked. New: time-order candidate rule from
sourced births (births.py), gap N sweep, per-link size-matched baseline, full-sibling row, record-decay row,
cost-of-gaps counts. Ground truth = recorded tree; the tree is read ONLY for scoring and labelled diagnostics."""
import sys, math, hashlib
import numpy as np
V1 = '/workspace/physics/archive-depth-v1/'
V1_HASH = {'armhb.py': '6c3e79fa608c855a5a87bd28166c3df58a24243273383ad22f53380787a21d9d',
           'armk.py': '27ee4806b728ed90cc42309541e818fae415f7ad8315e4629820362604f9453f',
           'decay.py': '2622f7b843cd2e39a8f58783ab766bc43f100b557f2055653f21076981d3ca23'}
for fn, h in V1_HASH.items():
    assert hashlib.sha256(open(V1 + fn, 'rb').read()).hexdigest() == h, fn
sys.path.insert(0, V1)
import armhb as H
import births as B

KMAX = H.KMAX; KGRID = H.KGRID; BIG = H.BIG
E_TRIO = H.E_TRIO; E_PP = H.E_PP; E_SINGLE = 0.125
T_W = 521.0   # ASSUMED written-record half-life for the record-decay row (Chemist's DNA-matched value)


class Data2(H.Data):
    def __init__(self, **bmode):
        super().__init__()
        self.B = B.Births(**bmode)
        self.binv = {p: self.B.interval(p) for p in self.ids}
        # full siblings (same recorded father AND mother); diagnostic only, reads the tree
        self.sibs = {p: [q for q in self.ids if q != p and len(self.par.get(q, {})) == 2 and len(self.par.get(p, {})) == 2
                         and self.par[q] == self.par[p]] for p in self.ids}

    def year(self, pid, field):
        if field == 'birth_year':          # used by marker decay (v1 Markers.observed): interval midpoint
            iv = self.binv.get(pid)
            return None if iv is None else int(round((iv[0] + iv[1]) / 2))
        return super().year(pid, field)

    def life_sets2(self, x, N, lost=frozenset(), amax=50, D=300, rule='v2'):
        """S1 for child x. rule 'v2': R4 (father alive at conception, day rule A3(g); mother alive, age <= amax)
        + time-order gap N for BOTH sexes (mother a_min = N). rule 'v1': v1 life_sets (a_min 13, frozen births only).
        lost: persons whose birth record is lost (record-decay row): their birth is treated as blank."""
        if rule == 'v1':
            return self.life_sets(x, 13, amax, D, 'day')
        biv = lambda p: None if p in lost else self.binv.get(p)
        cb = biv(x)
        fs = [f for f in self.men if f != x]; ms = [m for m in self.women if m != x]
        info = dict(day_child=False, n_day_pairs=0, n_fallback_pairs=0)
        if cb is None: return fs, ms, dict(info, unconstrained=True)
        cday = None if x in lost else self.dayinfo(x, 'birth'); info['day_child'] = cday is not None
        okf = []
        for f in fs:
            excl = None
            if cday is not None:
                fd = self.dayinfo(f, 'death')
                if fd is not None and fd[1] == cday[1] and fd[1]:
                    info['n_day_pairs'] += 1; excl = (cday[0] - fd[0]).days > D
            if excl is None:
                info['n_fallback_pairs'] += 1
                w = self.ywin(f, 'death_year'); excl = w is not None and w[1] <= cb[0] - 2
            if not excl and B.gap_excluded(cb, biv(f), N): excl = True
            if not excl: okf.append(f)
        okm = []
        for m in ms:
            md = self.ywin(m, 'death_year'); mb = biv(m); ex = False
            if md is not None and md[1] < cb[0]: ex = True
            if mb is not None and (cb[0] - mb[1] - 1 > amax): ex = True
            if B.gap_excluded(cb, mb, N): ex = True
            if not ex: okm.append(m)
        return okf, okm, dict(info, unconstrained=False)


def lost_births(D, seed):
    """Record-decay row (LOCK v2 §3.5, Chemist): each sourced birth survives with p = 2^-((2026-b)/521), b = interval
    midpoint; RNG [20261127, 3, seed, 6] (stream unused in v1). Only surviving years enter the gap rule."""
    u = np.random.default_rng([20261127, 3, seed, 6]).random(len(D.ids))
    lost = set()
    for p, uu in zip(D.ids, u):
        iv = D.binv.get(p)
        if iv is not None and uu >= 2 ** (-(2026 - (iv[0] + iv[1]) / 2) / T_W): lost.add(p)
    return frozenset(lost)


def evaluate2(D, M, cfg):
    g, mt, mt_ok, nonpat = M.observed(0.0, 0.0, cfg['decay'])
    gi = D.gi
    mi = np.array([gi[v] for v in D.men]); wi = np.array([gi[v] for v in D.women])
    lost = lost_births(D, M.seed) if cfg['recdecay'] else frozenset()
    out = dict(UT=np.zeros(len(KGRID), int), UBW=np.zeros(len(KGRID), int), NU=np.zeros(len(KGRID), int),
               EMPTY=np.zeros(len(KGRID), int))
    per_child, links = [], []
    fidx = {f: j for j, f in enumerate(D.men)}; midx = {m: j for j, m in enumerate(D.women)}
    for x in D.children:
        xi = gi[x]; tf, tm = D.rec[x]; X = g[xi]
        opp = lambda C: ((X == 0) & (C == 2)) | ((X == 2) & (C == 0))
        OF = opp(g[mi]); OM = opp(g[wi])
        kf = H.first_idx(OF); km = H.first_idx(OM)
        lf, lm, info = D.life_sets2(x, cfg['N'], lost, rule=cfg['rule'])
        # ---- per-link (markers only, candidates = S1-allowed persons of the parent's sex)
        for role, allowed, kk, OO, idx, t in (('father', lf, kf, OF, fidx, tf), ('mother', lm, km, OM, midx, tm)):
            false = [c for c in allowed if c != t]
            ks = [int(kk[idx[c]]) for c in false]
            k_link = max(ks) if ks else 0
            last = [c for c, k in zip(false, ks) if k == k_link] if ks else []
            sib = [c for c in false if c in D.sibs.get(t, [])]
            links.append(dict(child=x, role=role, n_false=len(false), true_cut=t not in allowed,
                              k_link=int(min(k_link, KMAX + 1)),
                              k0=H.k0_pairs(len(false), 0, (E_SINGLE, 0)) if false else 0,
                              kin=float(np.mean([D.phi[gi[t], gi[c]] for c in false])) if false else float('nan'),
                              n_blank_false=sum(1 for c in false if (c in lost or D.binv.get(c) is None)),
                              child_blank=info['unconstrained'],
                              gap_limited=bool(info['unconstrained'] or any((c in lost or D.binv.get(c) is None) for c in last)),
                              n_sib=len(sib), k_sib=int(min(max([int(kk[idx[c]]) for c in sib]), KMAX + 1)) if sib else None,
                              sib_rate=float(np.mean([OO[idx[c]].mean() for c in sib])) if sib else None,
                              unrel_rate=float(np.mean([OO[idx[c]].mean() for c in false if D.phi[gi[t], gi[c]] == 0]))
                              if any(D.phi[gi[t], gi[c]] == 0 for c in false) else None,
                              last_is_sib=bool(sib and any(c in sib for c in last))))
        # ---- pair stage
        P = [(f, m) for f in lf for m in lm]
        pf = np.array([fidx[f] for f, m in P], int); pm = np.array([midx[m] for f, m in P], int)
        istrue = np.array([(f, m) == (tf, tm) for f, m in P], bool)
        if cfg['trio'] and len(P):
            Fg = g[mi][pf]; Mg = g[wi][pm]
            inc = (((X == 0) & ((Fg == 2) | (Mg == 2))) | ((X == 2) & ((Fg == 0) | (Mg == 0))) |
                   ((X == 1) & (((Fg == 0) & (Mg == 0)) | ((Fg == 2) & (Mg == 2)))))
            kp = np.minimum(H.first_idx(inc), np.minimum(kf[pf], km[pm]))
        else:
            kp = np.minimum(kf[pf], km[pm]) if len(P) else np.zeros(0, int)
        for a, k in enumerate(KGRID):
            surv = kp > k; ns = int(surv.sum()); tin = bool((surv & istrue).any())
            if ns == 0: out['EMPTY'][a] += 1
            elif ns == 1: out['UT' if tin else 'UBW'][a] += 1
            else: out['NU'][a] += 1
        true_in = bool(istrue.any()); ktrue = int(kp[istrue][0]) if true_in else 0
        kfalse = int(kp[~istrue].max()) if (~istrue).any() else 0
        kc = kfalse if (true_in and kfalse < ktrue) else BIG
        if kfalse > KMAX: kc = BIG
        nww = sum(1 for (f, m) in P if f != tf and m != tm); nhr = sum(1 for (f, m) in P if (f == tf) != (m == tm))
        kin = float(np.mean([(D.phi[gi[tf], gi[f]] + D.phi[gi[tm], gi[m]]) / 2 for (f, m) in P if (f, m) != (tf, tm)])) if len(P) > 1 else float('nan')
        per_child.append(dict(child=x, n_pairs=len(P), true_in=true_in, n_ww=nww, n_hr=nhr, k_child=int(min(kc, KMAX + 1)),
                              kin=kin, F=float(D.F(x)), unconstrained=info['unconstrained']))
    ut = out['UT']
    k_tree = next((k for k, u in zip(KGRID, ut) if u == len(D.children)), None)
    kl = np.array([l['k_link'] for l in links])
    k95_link = next((k for k in range(KMAX + 2) if np.mean(kl <= k) >= 0.95), None)
    return dict({k: v.tolist() for k, v in out.items()}, k_tree=k_tree, k95_link=k95_link, n_lost=len(lost),
                per_child=per_child, links=links)


NS = (0, 12, 13, 14, 16); N_HEAD = 14


def configs():
    """(birth mode, cfg). All: MW = off (no marriage channel), nu = eps = 0, s = 1 unless decay."""
    base = dict(N=N_HEAD, rule='v2', trio=False, decay=False, recdecay=False)
    C = {}
    for N in NS:
        C[f'N{N}'] = ({}, dict(base, N=N)); C[f'N{N}_trio'] = ({}, dict(base, N=N, trio=True))
    NS1 = dict(supp=False, ranges=False)   # v1 rule reads frozen births only (exactly v1 S1)
    C['v1rule'] = (NS1, dict(base, rule='v1')); C['v1rule_trio'] = (NS1, dict(base, rule='v1', trio=True))
    C['nosupp'] = (dict(supp=False, ranges=False), dict(base)); C['nosupp_trio'] = (dict(supp=False, ranges=False), dict(base, trio=True))
    C['ranges_blank'] = (dict(ranges=False), dict(base)); C['ranges_blank_trio'] = (dict(ranges=False), dict(base, trio=True))
    C['alt_contested'] = (dict(contested='alt'), dict(base)); C['alt_contested_trio'] = (dict(contested='alt'), dict(base, trio=True))
    C['unc_blank'] = (dict(unc='blank'), dict(base)); C['unc_blank_trio'] = (dict(unc='blank'), dict(base, trio=True))
    C['unc_widen'] = (dict(unc='widen'), dict(base)); C['unc_widen_trio'] = (dict(unc='widen'), dict(base, trio=True))
    C['recdecay'] = ({}, dict(base, recdecay=True)); C['recdecay_trio'] = ({}, dict(base, recdecay=True, trio=True))
    C['decay'] = ({}, dict(base, decay=True)); C['decay_recdecay'] = ({}, dict(base, decay=True, recdecay=True))
    return C
