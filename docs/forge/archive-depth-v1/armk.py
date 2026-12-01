"""archive-depth v1 Arm K (synthetic depth sweep) and Arm C (14C-only), LOCK §3, §4.2, §6."""
import math
import numpy as np
import decay as DC

INF = math.inf
G = 25            # founders at depth 25; children at depths 0..24
NM = NF = 43
NG = NM + NF
KMAX = 4096
ARM_K = 2
BIG = 10 ** 9
KFIX = (32, 51, 64)


def rng(seed, stream, arm=ARM_K):
    return np.random.default_rng([20261127, arm, seed, stream])


def pid(d, i):
    return d * NG + i


class World:
    """One seed: pedigree, genotypes, all random draws (generated once, before any solving)."""
    def __init__(self, seed, kmax=KMAX):
        self.seed = seed; self.K = kmax
        n = NG * (G + 1); self.n = n
        self.depth = np.repeat(np.arange(G + 1), NG)
        r0 = rng(seed, 0)
        sf = np.full(n, -1); mo = np.full(n, -1)
        for d in range(G - 1, -1, -1):
            for i in range(NG):
                x = pid(d, i)
                sf[x] = pid(d + 1, int(r0.integers(0, NM)))
                mo[x] = pid(d + 1, NM + int(r0.integers(0, NF)))
        r5 = rng(seed, 5)
        u_np = r5.random(n); alt = r5.integers(0, NM - 1, n)
        self.sf, self.mo, self.u_np, self.alt = sf, mo, u_np, alt
        # genotypes depend on the biological tree, hence on nu; cache per nu
        self._geno = {}
        r2 = rng(seed, 2)
        self.u_surv = r2.random((n, kmax), dtype=np.float32)
        self.u_mt_surv = r2.random(n)
        r3 = rng(seed, 3)
        self.e_site = r3.standard_exponential(3)          # site catastrophe: E_i = tau * e_i
        self.u_copy = r3.random((n, 2, 3))                # (child, slot, copy) gradual decay draw
        self.u_oral = r3.random((n, 2))
        r4 = rng(seed, 4)
        self.u_err = r4.random((n, kmax), dtype=np.float32)
        self.err_off = r4.integers(1, 3, (n, kmax)).astype(np.int8)
        r6 = rng(seed, 6)
        self.u_om = r6.random((n, 2))
        r7 = rng(seed, 7)
        self.b_jit = r7.normal(0, 5, n); self.c14_u = r7.uniform(-1, 1, n)

    def bio_father(self, nu):
        bf = self.sf.copy()
        for x in np.nonzero((self.sf >= 0) & (self.u_np < nu))[0]:
            d1 = self.depth[x] + 1
            others = [pid(d1, j) for j in range(NM) if pid(d1, j) != self.sf[x]]
            bf[x] = others[int(self.alt[x])]
        return bf

    def genotypes(self, nu):
        if nu in self._geno:
            return self._geno[nu]
        bf = self.bio_father(nu)
        r1 = rng(self.seed, 1)
        n, K = self.n, self.K
        A = np.zeros((n, 2, K), np.int8)
        hap = np.zeros(n, np.float64)
        top = np.arange(pid(G, 0), pid(G, 0) + NG)
        A[top] = (r1.random((NG, 2, K)) < 0.5)
        hap[top] = r1.random(NG)
        for d in range(G - 1, -1, -1):
            xs = np.arange(pid(d, 0), pid(d, 0) + NG)
            pick_f = r1.integers(0, 2, (NG, K)); pick_m = r1.integers(0, 2, (NG, K))
            Fa = A[bf[xs]]; Mo = A[self.mo[xs]]
            A[xs, 0] = np.take_along_axis(Fa, pick_f[:, None, :], 1)[:, 0]
            A[xs, 1] = np.take_along_axis(Mo, pick_m[:, None, :], 1)[:, 0]
            hap[xs] = hap[self.mo[xs]]
        geno = A.sum(1).astype(np.int8)
        self._geno[nu] = (geno, hap, bf)
        return self._geno[nu]


def snp_first_excl(W, nu, snp, eps):
    """f[d][slot] -> array (86 children, 43 candidates) of first excluding marker index (BIG if none).
    snp in {'nuc','mt521','none'}; per-marker survival, both genotypes must survive (R1)."""
    geno, hap, bf = W.genotypes(nu)
    if eps > 0:
        called = np.where(W.u_err < eps, (geno + W.err_off) % 3, geno).astype(np.int8)
    else:
        called = geno
    th = {'nuc': DC.TH_NUC, 'mt521': DC.TH_MT, 'none': INF}[snp]
    out = {}
    for d in range(G):
        xs = np.arange(pid(d, 0), pid(d, 0) + NG)
        sx = DC.s1(d * DC.T, th); sc = DC.s1((d + 1) * DC.T, th)
        Xa = W.u_surv[xs] < sx
        X = called[xs]
        for slot, rng_c in ((0, range(0, NM)), (1, range(NM, NG))):
            cs = np.array([pid(d + 1, j) for j in rng_c])
            C = called[cs]; Ca = W.u_surv[cs] < sc
            f = np.full((NG, len(cs)), BIG, np.int64)
            for a in range(0, NG, 22):   # chunk children to bound memory
                Xc, Xac = X[a:a + 22], Xa[a:a + 22]
                opp = (((Xc == 0)[:, None, :] & (C == 2)[None]) | ((Xc == 2)[:, None, :] & (C == 0)[None]))
                opp &= Xac[:, None, :] & Ca[None]
                anyx = opp.any(2)
                fi = opp.argmax(2)
                f[a:a + 22] = np.where(anyx, fi, BIG)
            out[(d, slot)] = f
    return out


def written_survives(W, d, th, tau, nsites):
    """per (child, slot) at depth d: record survives iff any copy survives (site catastrophe shared)."""
    t = d * DC.T
    xs = np.arange(pid(d, 0), pid(d, 0) + NG)
    surv = np.zeros((NG, 2), bool)
    for i in range(nsites):
        site_ok = True if tau == INF else (tau * W.e_site[i] > t)
        if not site_ok:
            continue
        surv |= W.u_copy[xs, :, i] < DC.s1(t, th)
    return surv


def evaluate(W, cfg, fcache, debug=None):
    """cfg keys: snp (None/'nuc'/'mt521'/'none'), mt (None/H), w (None/(th,tau,nsites)), oral (None/th),
    eps, nu, om. Returns per-depth metrics."""
    nu, eps, om = cfg['nu'], cfg['eps'], cfg['om']
    geno, hap, bf = W.genotypes(nu)
    f_all = None
    if cfg['snp'] is not None:
        key = (nu, cfg['snp'], eps)
        if key not in fcache:
            fcache[key] = snp_first_excl(W, nu, cfg['snp'], eps)
        f_all = fcache[key]
    res = []
    for d in range(G):
        xs = np.arange(pid(d, 0), pid(d, 0) + NG)
        t = d * DC.T
        wsurv = written_survives(W, d, *cfg['w']) if cfg['w'] is not None else np.zeros((NG, 2), bool)
        osurv = (W.u_oral[xs] < DC.s1(t, cfg['oral'])) if cfg['oral'] is not None else np.zeros((NG, 2), bool)
        rec = np.logical_or(wsurv, osurv)
        link = {}
        for slot in (0, 1):
            cs = np.array([pid(d + 1, j) for j in (range(NM) if slot == 0 else range(NM, NG))])
            truth = (bf[xs] if slot == 0 else W.mo[xs])
            social = (W.sf[xs] if slot == 0 else W.mo[xs])
            tidx = truth - cs[0]; sidx = social - cs[0]
            excl = np.zeros((NG, len(cs)), bool)
            # record channel: excludes every candidate except the recorded social parent
            r = rec[:, slot]
            excl[r] = True
            excl[r, sidx[r]] = False
            if cfg['mt'] is not None and slot == 1:
                H = cfg['mt']
                hx = np.floor(hap[xs] * H); hc = np.floor(hap[cs] * H)
                ax = W.u_mt_surv[xs] < DC.s1(t, DC.TH_MT); ac = W.u_mt_surv[cs] < DC.s1(t + DC.T, DC.TH_MT)
                excl |= ax[:, None] & ac[None] & (hx[:, None] != hc[None])
            removed = W.u_om[xs, slot] < om
            excl[np.arange(NG)[removed], tidx[removed]] = True   # closed-world violation: not a candidate
            f = f_all[(d, slot)] if f_all is not None else np.full((NG, len(cs)), BIG, np.int64)
            ncand = len(cs) - removed.astype(int)
            link[slot] = dict(excl=excl, f=f, tidx=tidx, removed=removed, ncand=ncand, rec=r,
                              conflict=r & (sidx != tidx))
        # k-profile of link UT
        kmax = W.K
        diff = np.zeros(kmax + 2, np.int64)
        allut = np.zeros(kmax + 2, np.int64)
        lo_l, hi_l = [], []
        for slot in (0, 1):
            L = link[slot]; f, excl, tidx = L['f'], L['excl'], L['tidx']
            ft = f[np.arange(NG), tidx]
            tok = ~excl[np.arange(NG), tidx]
            fm = np.where(excl, -1, f).astype(np.int64)
            fm[np.arange(NG), tidx] = -1
            falsemax = fm.max(1)                     # -1 if all false already excluded by other channels
            lo = falsemax + 1                         # UT for lo <= k <= hi
            hi = np.where(tok, np.minimum(ft, kmax), -1)
            lo_l.append(lo); hi_l.append(hi)
        lo = np.concatenate(lo_l); hi = np.concatenate(hi_l)
        ok = (hi >= lo) & (lo <= kmax)
        for a, b in zip(lo[ok], hi[ok]):
            diff[a] += 1; diff[b + 1] -= 1
        ut_k = np.cumsum(diff)[:kmax + 1] / len(lo)
        k95 = next((k for k in range(kmax + 1) if ut_k[k] >= 0.95), None)
        bstar = next((k for k in range(kmax + 1) if ut_k[k] >= 1.0), None)
        F = float(sum(np.log2(link[s]['ncand']).sum() for s in (0, 1)))
        row = dict(d=d, k95=k95, bstar=bstar, F=F, n_rec=int(sum(link[s]['rec'].sum() for s in (0, 1))),
                   n_conflict=int(sum(link[s]['conflict'].sum() for s in (0, 1))))
        ks = KFIX if cfg['snp'] is not None else (0,)
        for k in ks:
            outc = []
            S = 0.0
            for slot in (0, 1):
                L = link[slot]
                surv = (~L['excl']) & (L['f'] >= k)
                cnt = surv.sum(1)
                tin = surv[np.arange(NG), L['tidx']]
                S += float((np.log2(L['ncand']) - np.log2(np.maximum(cnt, 1))).sum())
                outc.append((cnt, tin))
            (c0, t0), (c1, t1) = outc
            if debug is not None:
                debug.append((d, k, c0.copy(), c1.copy(), t0.copy(), t1.copy()))
            empty = (c0 == 0) | (c1 == 0)
            uniq = (c0 == 1) & (c1 == 1)
            ut = uniq & t0 & t1
            ubw = uniq & ~(t0 & t1)
            nu_ = ~empty & ~uniq
            link_ut = float((((c0 == 1) & t0).sum() + ((c1 == 1) & t1).sum()) / (2 * NG))
            row[f'k{k}'] = dict(UT=float(ut.mean()), UBW=float(ubw.mean()), NU=float(nu_.mean()),
                                EMPTY=float(empty.mean()), link_UT=link_ut, S=S)
        res.append(row)
    return res


def default_cfg(**kw):
    c = dict(snp='nuc', mt=20, w=(500.0, INF, 1), oral=None, eps=0.0, nu=0.0, om=0.0)
    c.update(kw); return c


def configs():
    C = {'default': default_cfg()}
    C['snp_mt521'] = default_cfg(snp='mt521'); C['snp_none'] = default_cfg(snp='none')
    C['mt_off'] = default_cfg(mt=None); C['mt_H5'] = default_cfg(mt=5)
    C['w_off'] = default_cfg(w=None)
    for th in (100.0, 200.0, 1000.0, 2000.0): C[f'w_th{int(th)}'] = default_cfg(w=(th, INF, 1))
    for tau in (100.0, 250.0, 500.0, 1000.0, 2000.0, 5000.0): C[f'w_tau{int(tau)}'] = default_cfg(w=(500.0, tau, 1))
    for ns in (2, 3): C[f'w_tau500_sites{ns}'] = default_cfg(w=(500.0, 500.0, ns))
    for th in (50.0, 75.0, 100.0, 150.0): C[f'oral{int(th)}'] = default_cfg(oral=th)
    for e in (0.001, 0.01, 0.05): C[f'eps{e}'] = default_cfg(eps=e)
    for n in (0.01, 0.02): C[f'nu{n}'] = default_cfg(nu=n)
    C['om0.05'] = default_cfg(om=0.05)
    base = dict(mt=None, w=None, oral=None, eps=0.0, nu=0.0, om=0.0)
    C['A1a_live'] = dict(base, snp='none')
    C['A1b_nuc'] = dict(base, snp='nuc')
    C['A1b_mt521'] = dict(base, snp='mt521')
    for e in (0.0, 0.001, 0.01, 0.05): C[f'P5_eps{e}'] = dict(base, snp='nuc', eps=e)
    for n in (0.0, 0.01, 0.02): C[f'DNAW521_nu{n}'] = default_cfg(w=(521.0, INF, 1), nu=n)
    C['live_written_check'] = dict(base, snp=None, w=(INF, INF, 1))
    return C


# ---------------- Arm C ----------------
def arm_c(W, w_half, mode):
    """mode 'c14' (14C windows only) or 'written2000' (written t1/2 2000, tau inf, 1 site). Candidates: both
    bands g+1, g+2 of the parent's sex. Returns per-depth child UT share (depths 0..23)."""
    by = -25.0 * W.depth + W.b_jit
    m = by + W.c14_u * w_half
    out = []
    for d in range(G - 1):
        xs = np.arange(pid(d, 0), pid(d, 0) + NG)
        okc = np.ones(NG, bool)
        for slot in (0, 1):
            rng_c = range(NM) if slot == 0 else range(NM, NG)
            cs = np.array([pid(d + 1, j) for j in rng_c] + [pid(d + 2, j) for j in rng_c])
            truth = W.sf[xs] if slot == 0 else W.mo[xs]
            excl = np.zeros((NG, len(cs)), bool)
            if mode == 'c14':
                amin, amax = (13.0, 70.0) if slot == 0 else (13.0, 50.0)
                lo = (m[xs] - w_half)[:, None] - (m[cs] + w_half)[None]
                hi = (m[xs] + w_half)[:, None] - (m[cs] - w_half)[None]
                excl = (hi < amin) | (lo > amax)
            else:
                s = W.u_copy[xs, slot, 0] < DC.s1(d * DC.T, 2000.0)
                excl[s] = True
                tpos = np.array([list(cs).index(t) for t in truth])
                excl[s, tpos[s]] = False
            tpos = np.array([list(cs).index(t) for t in truth])
            surv = ~excl
            okc &= (surv.sum(1) == 1) & surv[np.arange(NG), tpos]
        out.append(float(okc.mean()))
    return out
