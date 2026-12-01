"""archive-depth v2 Arm K-open (LOCK v2 §4). Reuses v1 armk.py (World, snp_first_excl) unchanged (hash-checked in
armhb2 import). Open arm: at every depth 1..24 each person is independently an immigrant founder with prob m
(RNG [20261127, 2, seed, 8]); an immigrant's genome is drawn fresh (RNG [20261127, 2, seed, 9]) instead of being
inherited. The mating draws (stream 0) are identical to the closed arm, so the two arms share the pedigree shape and
differ only in whether immigrants carry new, unrelated genomes. Immigrants are candidates but never scored children."""
import numpy as np
import armhb2  # noqa: F401  (hash checks of v1 modules)
import armk as K

G, NM, NG, KMAX, BIG = K.G, K.NM, K.NG, K.KMAX, K.BIG
pid = K.pid
K_A1A = 51


class OpenWorld(K.World):
    def __init__(self, seed, m, kmax=KMAX):
        super().__init__(seed, kmax)
        self.m = m
        r8 = K.rng(seed, 8)
        u = r8.random(self.n)
        self.imm = (u < m) & (self.depth >= 1) & (self.depth <= G - 1)

    def genotypes(self, nu):
        if nu in self._geno: return self._geno[nu]
        assert nu == 0.0
        bf = self.bio_father(nu)
        r1 = K.rng(self.seed, 1); r9 = K.rng(self.seed, 9)
        n, Kk = self.n, self.K
        A = np.zeros((n, 2, Kk), np.int8); hap = np.zeros(n)
        top = np.arange(pid(G, 0), pid(G, 0) + NG)
        A[top] = (r1.random((NG, 2, Kk)) < 0.5); hap[top] = r1.random(NG)
        fresh = (r9.random((n, 2, Kk)) < 0.5).astype(np.int8); fhap = r9.random(n)
        for d in range(G - 1, -1, -1):
            xs = np.arange(pid(d, 0), pid(d, 0) + NG)
            pick_f = r1.integers(0, 2, (NG, Kk)); pick_m = r1.integers(0, 2, (NG, Kk))
            Fa = A[bf[xs]]; Mo = A[self.mo[xs]]
            A[xs, 0] = np.take_along_axis(Fa, pick_f[:, None, :], 1)[:, 0]
            A[xs, 1] = np.take_along_axis(Mo, pick_m[:, None, :], 1)[:, 0]
            hap[xs] = hap[self.mo[xs]]
            im = xs[self.imm[xs]]
            A[im] = fresh[im]; hap[im] = fhap[im]
        geno = A.sum(1).astype(np.int8)
        self._geno[nu] = (geno, hap, bf); return self._geno[nu]


def kinship_by_depth(W, imm):
    """Mean kinship phi(true father, false father candidates) over scored (native) children, per depth (DERIVED from
    the pedigree, recursive within generations)."""
    Phi = {G: 0.5 * np.eye(NG)}
    for d in range(G - 1, -1, -1):
        xs = np.arange(pid(d, 0), pid(d, 0) + NG)
        P = Phi[d + 1]; f = W.sf[xs] - pid(d + 1, 0); mo = W.mo[xs] - pid(d + 1, 0)
        M = 0.25 * (P[f][:, f] + P[f][:, mo] + P[mo][:, f] + P[mo][:, mo])
        np.fill_diagonal(M, 0.5 * (1 + P[f, mo]))
        ii = imm[xs]
        M[ii, :] = 0; M[:, ii] = 0; M[ii, ii] = 0.5
        Phi[d] = M
    out = []
    for d in range(G):
        xs = np.arange(pid(d, 0), pid(d, 0) + NG); nat = ~imm[xs]
        P = Phi[d + 1]; f = W.sf[xs] - pid(d + 1, 0)
        vals = [(P[f[i], :NM].sum() - P[f[i], f[i]]) / (NM - 1) for i in np.nonzero(nat)[0]]
        out.append(float(np.mean(vals)))
    return out


def a1a(W, imm):
    """Per depth: UT share of native children at k = 51 (s = 1, no other channel, eps = nu = 0), link k95, kinship."""
    fall = K.snp_first_excl(W, 0.0, 'none', 0.0)
    kin = kinship_by_depth(W, imm)
    rows = []
    for d in range(G):
        xs = np.arange(pid(d, 0), pid(d, 0) + NG); nat = ~imm[xs]
        kl, ut = [], np.ones(NG, bool)
        for slot in (0, 1):
            f = fall[(d, slot)]
            cs0 = pid(d + 1, 0) if slot == 0 else pid(d + 1, NM)
            t = (W.sf[xs] if slot == 0 else W.mo[xs]) - cs0
            fm = f.copy(); fm[np.arange(NG), t] = -1
            assert (f[np.arange(NG), t][nat] == BIG).all()   # soundness (native children): true parent never excluded at eps = 0, s = 1
            kmax_false = fm.max(1) + 1                  # markers needed to exclude every false candidate
            ut &= kmax_false <= K_A1A
            kl.append(kmax_false[nat])
        kl = np.concatenate(kl)
        k95 = next((k for k in range(KMAX + 2) if np.mean(kl <= k) >= 0.95), None)
        rows.append(dict(d=d, n_nat=int(nat.sum()), UT51=float(ut[nat].mean()), k95=k95, kin=kin[d]))
    return rows


def run_seed(seed, ms=(0.0, 0.2, 0.05)):
    res = {}
    for m in ms:
        W = OpenWorld(seed, m) if m > 0 else K.World(seed)
        imm = W.imm if m > 0 else np.zeros(W.n, bool)
        res[str(m)] = a1a(W, imm)
    return res
