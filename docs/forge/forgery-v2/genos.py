"""forgery-v2 genotype layer (LOCK sec 3-4).  Re-implements archive-depth v1 Markers.genotypes (nu = 0) using the SAME
per-seed arrays (found, trans) so the baseline genotypes are identical (validated), and adds overrides:
  override {child: paternal source haplotypes (2, KMAX)}: the child's paternal allele is drawn (with the child's own
  transmission bits trans[i,0]) from that source instead of the recorded father  -> misattributed paternity.
Descendants of an overridden child inherit from its new genotype (all genotypes are recomputed in pedigree order).
DNA-vs-register check (the detector): for every recorded child with both recorded parents (alive), a trio is
inconsistent at marker k iff g_x not in [lo, hi], lo = [g_f = 2] + [g_m = 2], hi = [g_f >= 1] + [g_m >= 1] (exact
Mendelian consistency for biallelic genotypes 0/1/2); a child with one recorded parent: opposite homozygotes.
n_incons(child, K) = number of inconsistent markers among the first K.  Flag at tolerance t: n_incons >= t (t = 1 headline)."""
import numpy as np

KS = (16, 20, 32, 51, 128)
K_MAX_USED = 128


class Geno:
    def __init__(self, D, M):
        self.D = D; self.M = M; self.n = len(D.order); self.K = M.found.shape[2]
        self.ar = np.arange(self.K)

    def haps(self, override=None):
        D, M = self.D, self.M; override = override or {}
        hap = np.zeros((self.n, 2, self.K), np.int8)
        for i, v in enumerate(D.order):
            pr = D.rec.get(v)
            if pr is None: hap[i] = M.found[i]; continue
            f, m = D.gi[pr[0]], D.gi[pr[1]]
            fh = override[v] if v in override else hap[f]
            hap[i, 0] = fh[M.trans[i, 0], self.ar]
            hap[i, 1] = hap[m][M.trans[i, 1], self.ar]
        return hap

    def geno(self, override=None):
        return self.haps(override).sum(1).astype(np.int8)


def with_errors(g, eps, rng):
    """genotyping error: each (person, marker) wrong with prob eps, shifted by 1 or 2 mod 3 (as v1 Markers.observed)."""
    if eps <= 0: return g
    g = g.astype(np.int16).copy(); e = rng.random(g.shape) < eps; off = rng.integers(1, 3, size=g.shape)
    g[e] = (g[e] + off[e]) % 3
    return g


def trio_incons(gx, gf, gm):
    lo = (gf == 2).astype(np.int8) + (gm == 2); hi = (gf >= 1).astype(np.int8) + (gm >= 1)
    return (gx < lo) | (gx > hi)


def single_incons(gx, gp):
    return ((gx == 0) & (gp == 2)) | ((gx == 2) & (gp == 0))


def register_check(a, gi, g, Kmax=K_MAX_USED, children=None):
    """{child: cumulative inconsistency counts array length Kmax} for the RECORDED links of archive a (alive only).
    Also returns father-only single-parent counts for both-parent children (descriptive)."""
    pr = {}
    for (c, role, p) in a.links:
        if c in a.alive and p in a.alive: pr.setdefault(c, {})[role] = p
    out = {}; sing = {}
    for c, d in pr.items():
        if children is not None and c not in children: continue
        gx = g[gi[c], :Kmax]
        if len(d) == 2:
            bad = trio_incons(gx, g[gi[d['father']], :Kmax], g[gi[d['mother']], :Kmax])
            sing[c] = np.cumsum(single_incons(gx, g[gi[d['father']], :Kmax]))
        else:
            bad = single_incons(gx, g[gi[list(d.values())[0]], :Kmax])
        out[c] = np.cumsum(bad)
    return out, sing


def flag(counts, K, t=1):
    return int(any(v[K - 1] >= t for v in counts.values()))


def brother_source(G, hap, f, rng):
    """haplotypes (2, K) of a simulated full brother of man f.  If f has recorded parents (in D.rec, incl. anon founders):
    fresh Mendelian draws from their haplotypes.  If f is a founder: each of the brother's two alleles equals f's allele
    from that parent with prob 1/2, else a fresh founder allele (exact under the founder model, allele freq 1/2)."""
    D = G.D; K = G.K; ar = G.ar
    pr = D.rec.get(f)
    if pr is not None:
        ff, fm = D.gi[pr[0]], D.gi[pr[1]]
        t = rng.integers(0, 2, size=(2, K))
        return np.stack([hap[ff][t[0], ar], hap[fm][t[1], ar]]).astype(np.int8)
    fi = D.gi[f]; coin = rng.integers(0, 2, size=(2, K)); fresh = rng.integers(0, 2, size=(2, K))
    return np.where(coin == 1, hap[fi], fresh).astype(np.int8)


def unrelated_source(K, rng):
    return rng.integers(0, 2, size=(2, K)).astype(np.int8)
