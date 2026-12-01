"""forgery-v1 inference + catch channels.  Inference = archive-depth v2 pipeline (S1 time-order rule N=14, per-parent
opposite-homozygote marker exclusion, pair = product of surviving fathers x mothers; no marriage channel, MW off as v2).
Marker access = genotypes are physical (simulated on the recorded tree, as v1/v2 H.Markers) and never edited by a forgery."""
import numpy as np
import archive as AR

KS = (0, 51, 128, 400)       # marker budgets: 0 = records only; 128 = HEADLINE (upper IQR of v2 k_tree 100 [80,128])
K_HEAD = 128
T_COPY = (260, 521, 1042)    # copy half-lives (years); 521 = headline (v2 written half-life, ASSUMED)
T_HEAD = 521


def make_ex(D, M):
    """per child x: (kf: {man: k}, km: {woman: k}) = number of markers needed to exclude that candidate (BIG = never)."""
    g, mt, mt_ok, nonpat = M.observed(0.0, 0.0, False)
    gi = D.gi; mi = np.array([gi[v] for v in D.men]); wi = np.array([gi[v] for v in D.women])
    EX = {}
    for x in D.children:
        X = g[gi[x]]
        opp = lambda C: ((X == 0) & (C == 2)) | ((X == 2) & (C == 0))
        kf = _first(opp(g[mi])); km = _first(opp(g[wi]))
        EX[x] = ({f: int(k) for f, k in zip(D.men, kf)}, {m: int(k) for m, k in zip(D.women, km)})
    return EX


def _first(mask):
    any_ = mask.any(-1); return np.where(any_, mask.argmax(-1) + 1, 10 ** 9)


def outcomes(a, children, truth, EX):
    """{child: {K: 'T'|'W'|'N'|'E'}}  (T unique true pair, W unique wrong pair, N non-unique, E empty)."""
    out = {}
    for x in children:
        if x not in a.alive: continue
        lf, lm = AR.s1_sets(a, x); kf, km = EX[x]; tf, tm = truth[x]; r = {}
        for K in KS:
            F = [f for f in lf if kf[f] > K]; Mo = [m for m in lm if km[m] > K]; ns = len(F) * len(Mo)
            r[K] = 'E' if ns == 0 else ('N' if ns > 1 else ('T' if (F[0] == tf and Mo[0] == tm) else 'W'))
        out[x] = r
    return out


def flags_from(base, forged):
    """in-archive marker/empty flags and silent-corruption flags per K."""
    f = {}
    for K in KS:
        f[f'empty{K}'] = int(any(r[K] == 'E' and base.get(x, {}).get(K) != 'E' for x, r in forged.items()))
        f[f'sc_any{K}'] = int(any(base.get(x, {}).get(K) == 'T' and r[K] in 'WN' for x, r in forged.items()))
        f[f'sc_wrong{K}'] = int(any(base.get(x, {}).get(K) == 'T' and r[K] == 'W' for x, r in forged.items()))
        f[f'n_lost{K}'] = sum(1 for x, r in forged.items() if base.get(x, {}).get(K) == 'T' and r[K] != 'T')
    return f


def copy_flags(stratum, T, adj, cs):
    """independent copy: person bundle q survives with u_q < p_q(T).  cs = (surv, pmap) from copy_survival.
    kind I: bundle(y) survives; kind II: bundle of husband or wife survives; kind III: bundle of z or of any
    graph neighbour of z (links, marriage rows) survives (any of them still mentions z).  Also returns the ANALYTIC
    catch probability 1 - prod(1 - p_q) over the same bundles (expected value of the flag)."""
    surv, pmap = cs; out = {}
    for Th in surv:
        if stratum in ('I', 'IIa', 'IIb'): ids = set(T)
        else: ids = set(T) | set(adj.get(T[0], ()))
        out[f'copy{Th}'] = int(any(surv[Th].get(q, False) for q in ids))
        pr = 1.0
        for q in ids: pr *= 1 - pmap[Th].get(q, 0.0)
        out[f'pcopy{Th}'] = round(1 - pr, 6)
    return out


def copy_survival(persons, birth_mid, u):
    """u: array aligned with persons (independent of the primary-decay stream). returns ({T: {person: bool}}, {T: {person: p}})."""
    surv, pmap = {}, {}
    for Th in T_COPY:
        pmap[Th] = {p: 2 ** (-(2026 - birth_mid.get(p, 1500)) / Th) for p in persons}
        surv[Th] = {p: bool(u[i] < pmap[Th][p]) for i, p in enumerate(persons)}
    return surv, pmap
