import numpy as np, json, time, sys
from scipy.spatial import ConvexHull, Delaunay, cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import minimum_spanning_tree
from scipy.spatial.distance import pdist, squareform
from scipy import integrate, stats

def hull2_perim(P):
    return ConvexHull(P).area  # 2D: area attr = perimeter

def hull3_V1(P):
    h = ConvexHull(P)
    eq = h.equations[:, :3]; sp = h.simplices; nb = h.neighbors
    tot = 0.0
    for i in range(len(sp)):
        for j in range(3):
            k = nb[i, j]
            if k > i:
                e = [sp[i, m] for m in range(3) if m != j]
                L = np.linalg.norm(P[e[0]] - P[e[1]])
                c = np.clip(eq[i] @ eq[k], -1, 1)
                tot += L * np.arccos(c)
    return tot / (2 * np.pi)

def V1(P):
    P = np.asarray(P, float)
    C = P - P.mean(0)
    s = np.linalg.svd(C, compute_uv=False)
    tol = 1e-10 * max(s[0], 1e-300) if s.size else 0
    r = int((s > tol).sum()) if s[0] > 1e-14 else 0
    if r == 0: return 0.0
    # coordinates in span
    U, S, Vt = np.linalg.svd(C, full_matrices=False)
    Q = C @ Vt[:r].T
    if r == 1:
        return float(Q.max() - Q.min())
    if r == 2:
        return hull2_perim(Q) / 2
    if r == 3:
        return hull3_V1(Q)
    raise ValueError

def V1_mc(P, ndir=2_000_000, seed=0, chunk=200_000):
    P = np.asarray(P, float)
    d = P.shape[1]
    h = ConvexHull(P); V = P[h.vertices]
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(ndir // chunk):
        g = rng.standard_normal((chunk, d))
        vals.append((g @ V.T).max(1))
    v = np.concatenate(vals)
    return np.sqrt(2*np.pi)*v.mean(), np.sqrt(2*np.pi)*v.std(ddof=1)/np.sqrt(len(v))

def mst_dense(P):
    return minimum_spanning_tree(squareform(pdist(P))).sum()

def mst_del(P):
    tri = Delaunay(P)
    s = tri.simplices
    ed = set()
    for a in range(s.shape[1]):
        for b in range(a+1, s.shape[1]):
            u = np.minimum(s[:, a], s[:, b]); v = np.maximum(s[:, a], s[:, b])
            ed.update(zip(u.tolist(), v.tolist()))
    ed = np.array(list(ed))
    w = np.linalg.norm(P[ed[:, 0]] - P[ed[:, 1]], axis=1)
    n = len(P)
    G = coo_matrix((w, (ed[:, 0], ed[:, 1])), shape=(n, n)).tocsr()
    return minimum_spanning_tree(G).sum()

def star_cost(P):
    c = P.mean(0)
    i = np.argmin(np.linalg.norm(P - c, axis=1))
    return np.linalg.norm(P - P[i], axis=1).sum()

out = {}
log = open('run.log', 'w')
def pr(*a):
    s = ' '.join(str(x) for x in a); print(s); log.write(s + '\n'); log.flush()

# ---------------- sanity checks of the V1 code
cube = np.array([[i, j, k] for i in (0,1) for j in (0,1) for k in (0,1)], float)
sq = cube[:4, :2]
out['sanity'] = {'V1_unit_cube_exact': V1(cube), 'V1_unit_square_exact': V1(sq),
                 'V1_3_4_5_triangle': V1(np.array([[0,0],[3,0],[0,4]])),
                 'V1_regular_tetra_unit_edge_exact_edgeformula': V1(np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])/(2*np.sqrt(2))),
                 'V1_two_points_dist5_in3D': V1(np.array([[0,0,0],[3,4,0]]))}
pr('sanity', out['sanity'])

# ---------------- T1
Ns = [3, 10, 30, 100, 300, 1000, 3000, 10000]
T1 = {}
kill = False
t0 = time.time()
for d in (2, 3):
    T1[d] = {}
    for iN, N in enumerate(Ns):
        Ws, Ms, Ss = [], [], []
        for s in range(20):
            rng = np.random.default_rng(1000*iN + s + (0 if d == 2 else 500000))
            P = rng.random((N, d))
            W = V1(P)
            M = mst_dense(P) if N <= 1000 else mst_del(P)
            if N == 1000 and s < 3:
                md = mst_del(P)
                assert abs(md - M) < 1e-9, (md, M)
            St = star_cost(P)
            if W > M + 1e-9:
                kill = True
                pr('KILL: W>MST', d, N, s, W, M)
            Ws.append(W); Ms.append(M); Ss.append(St)
        Ws, Ms, Ss = map(np.array, (Ws, Ms, Ss))
        T1[d][N] = dict(W_mean=Ws.mean(), W_se=Ws.std(ddof=1)/np.sqrt(20), MST_mean=Ms.mean(), star_mean=Ss.mean(),
                        ratio_W_MST=(Ws/Ms).mean(), ratio_se=(Ws/Ms).std(ddof=1)/np.sqrt(20),
                        ratio_W_star=(Ws/Ss).mean(), max_W_over_MST=(Ws/Ms).max())
        pr('T1 d', d, 'N', N, {k: round(v, 5) for k, v in T1[d][N].items()}, 't', round(time.time()-t0))
out['T1'] = {str(d): {str(N): v for N, v in T1[d].items()} for d in T1}
out['T1_kill_triggered'] = kill

# 3D cross-check: exact vs MC
xc = []
for i, (N, dd) in enumerate([(30, 3), (300, 3), (3000, 3), (50, 3), (500, 3)]):
    rng = np.random.default_rng(777 + i)
    P = rng.random((N, 3))
    ex = V1(P); mc, se = V1_mc(P, 2_000_000, seed=i)
    xc.append(dict(N=N, exact=ex, mc=mc, mc_se=se, z=(mc-ex)/se))
    pr('xcheck 3D', xc[-1])
# also on mirrored sphere set
rng = np.random.default_rng(31337)
X = rng.standard_normal((20, 3)); X /= np.linalg.norm(X, axis=1)[:, None]
P = np.vstack([X, -X]); ex = V1(P); mc, se = V1_mc(P, 2_000_000, seed=9)
xc.append(dict(N='mirror40', exact=ex, mc=mc, mc_se=se, z=(mc-ex)/se)); pr('xcheck', xc[-1])
out['T1_xcheck_exact_vs_MC'] = xc

# P1b, P1c
P1 = {}
for d in (2, 3):
    m = T1[d][10000]['W_mean']
    P1[f'P1b_d{d}'] = dict(mean_W_N10000=m, rel_dev=m/d - 1, passed=abs(m/d - 1) <= 0.02)
    Nfit = [100, 300, 1000, 3000, 10000]
    y = np.log([T1[d][N]['ratio_W_MST'] for N in Nfit]); x = np.log(Nfit)
    r = stats.linregress(x, y)
    tgt = -(d-1)/d
    P1[f'P1c_d{d}'] = dict(slope=r.slope, slope_se=r.stderr, target=tgt, passed=abs(r.slope - tgt) <= 0.1)
    # also MST scaling exponent
    y2 = np.log([T1[d][N]['MST_mean'] for N in Nfit]); r2 = stats.linregress(x, y2)
    P1[f'MST_exponent_d{d}'] = dict(slope=r2.slope, expected=(d-1)/d)
    # deficit scaling d - W
    y3 = np.log([d - T1[d][N]['W_mean'] for N in Nfit]); r3 = stats.linregress(x, y3)
    P1[f'deficit_exponent_d{d}'] = dict(slope=r3.slope)
P1['P1a_all_samples_W_le_MST'] = not kill
out['T1_predictions'] = P1
for k, v in P1.items(): pr(k, v)

# ---------------- T2
def Emax(m):
    f = lambda x: m * x * stats.norm.pdf(x) * stats.norm.cdf(x)**(m-1)
    v, err = integrate.quad(f, -12, 12, epsabs=1e-14, epsrel=1e-14, limit=500)
    return v, err
def Emax2(m):  # different split of the integral for tolerance check
    f = lambda x: m * x * stats.norm.pdf(x) * stats.norm.cdf(x)**(m-1)
    tot = 0
    for a, b in [(-14,-4),(-4,-1),(-1,0),(0,1),(1,4),(4,14)]:
        tot += integrate.quad(f, a, b, epsabs=1e-15, epsrel=1e-15, limit=500)[0]
    return tot
T2 = {}
Wn = {0: 0.0}
for n in range(1, 16):
    e, err = Emax(n+1); e2 = Emax2(n+1)
    Wn[n] = np.sqrt(np.pi) * e
    T2[n] = dict(W=Wn[n], quad_err=err, W_alt_quad=np.sqrt(np.pi)*e2, quad_diff=abs(Wn[n]-np.sqrt(np.pi)*e2))
def simplex_coords(n):
    E = np.eye(n+1)/np.sqrt(2)
    C = E - E.mean(0)
    U, S, Vt = np.linalg.svd(C, full_matrices=False)
    return C @ Vt[:n].T
mc = {}
for n in range(1, 6):
    Pn = simplex_coords(n)
    el = pdist(Pn); assert np.allclose(el, 1.0)
    rng = np.random.default_rng(4242 + n)
    g = rng.standard_normal((4_000_000, n))
    v = (g @ Pn.T).max(1)
    m = np.sqrt(2*np.pi)*v.mean(); se = np.sqrt(2*np.pi)*v.std(ddof=1)/np.sqrt(len(v))
    mc[n] = dict(mc=m, se=se, exact=Wn[n], z=(m-Wn[n])/se)
    # and exact polyhedral V1 for n=2,3 via hull code
    if n == 2: mc[n]['hull_V1'] = V1(Pn)
    if n == 3: mc[n]['hull_V1'] = V1(Pn)
    pr('T2 MC', n, mc[n])
out['T2_mc_check'] = mc
n_ = np.arange(1, 16)
W = np.array([Wn[n] for n in n_])
Rstar = W / n_; Rall = W / (n_*(n_+1)/2)
M = np.array([Wn[n]-Wn[n-1] for n in n_])
Wfull = np.array([Wn[n] for n in range(0, 16)])
D2W = Wfull[2:] - 2*Wfull[1:-1] + Wfull[:-2]   # n=1..14
D2star = Rstar[2:] - 2*Rstar[1:-1] + Rstar[:-2]  # n=2..14
D2all = Rall[2:] - 2*Rall[1:-1] + Rall[:-2]
D2M = M[2:] - 2*M[1:-1] + M[:-2]
crit = dict(W_increasing=bool(np.all(np.diff(W) > 0)), M_decreasing=bool(np.all(np.diff(M) < 0)),
            D2W_single_sign=bool(np.all(D2W < 0) or np.all(D2W > 0)), D2W_sign='neg' if np.all(D2W<0) else 'mixed/pos',
            Rstar_decreasing=bool(np.all(np.diff(Rstar) < 0)), Rall_decreasing=bool(np.all(np.diff(Rall) < 0)),
            D2star_single_sign=bool(np.all(D2star > 0) or np.all(D2star < 0)), D2star_sign='pos' if np.all(D2star>0) else ('neg' if np.all(D2star<0) else 'mixed'),
            D2all_single_sign=bool(np.all(D2all > 0) or np.all(D2all < 0)), D2all_sign='pos' if np.all(D2all>0) else ('neg' if np.all(D2all<0) else 'mixed'))
crit['dead_end_for_dimension_selection'] = all(crit[k] for k in ['W_increasing','M_decreasing','D2W_single_sign','Rstar_decreasing','Rall_decreasing','D2star_single_sign','D2all_single_sign'])
out['T2'] = dict(table={str(n): dict(W=float(W[i]), R_star=float(Rstar[i]), R_all=float(Rall[i]), R_mst=float(Rstar[i]), M=float(M[i]),
                                      D2W=(float(D2W[i]) if i <= 13 else None)) for i, n in enumerate(n_)},
                 numerics={str(k): v for k, v in T2.items()}, D2star={str(i+2): float(D2star[i]) for i in range(13)}, D2all={str(i+2): float(D2all[i]) for i in range(13)},
                 D2M={str(i+2): float(D2M[i]) for i in range(13)}, criteria=crit,
                 exact_checks=dict(W1=Wn[1], W2=Wn[2]))
pr('T2 W', W.tolist()); pr('T2 criteria', crit)
pr('T2 maxquad err', max(v['quad_err'] for v in T2.values()), 'max alt diff', max(v['quad_diff'] for v in T2.values()))
# ratio of W_n to asymptotic sqrt(pi)*sqrt(2 ln(n+1)) just for context
# ---------------- T3
ball = np.sqrt(2*np.pi) * np.mean(np.linalg.norm(np.random.default_rng(1).standard_normal((4_000_000, 3)), axis=1))
out['T3_ball_V1'] = dict(analytic=float(np.sqrt(2*np.pi)*2*np.sqrt(2/np.pi)), mc_check=float(ball))
pr('T3 ball', out['T3_ball_V1'])
ks = [1, 2, 4, 8, 16, 64, 256]
T3 = {}
for ik, k in enumerate(ks):
    a, c = [], []
    for s in range(20):
        rng = np.random.default_rng(3000*ik + s + 900000)
        X = rng.standard_normal((k, 3)); X /= np.linalg.norm(X, axis=1)[:, None]
        a.append(V1(np.vstack([X, -X])))
        Y = rng.standard_normal((2*k, 3)); Y /= np.linalg.norm(Y, axis=1)[:, None]
        c.append(V1(Y))
    a, c = np.array(a), np.array(c)
    sea, sec = a.std(ddof=1)/np.sqrt(20), c.std(ddof=1)/np.sqrt(20)
    diff = a.mean() - c.mean(); sed = np.sqrt(sea**2 + sec**2)
    T3[k] = dict(a_mean=a.mean(), a_se=sea, b_sumwires=2.0*k, c_mean=c.mean(), c_se=sec, diff=diff, diff_se=sed,
                 z=(diff/sed if sed > 0 else None), a_over_b=a.mean()/(2*k))
    pr('T3 k', k, {kk: (round(v, 5) if isinstance(v, float) else v) for kk, v in T3[k].items()})
out['T3'] = {str(k): v for k, v in T3.items()}
t3 = dict(a_within3pct_at_512=abs(T3[256]['a_mean']/4-1) <= 0.03, c_within3pct_at_512=abs(T3[256]['c_mean']/4-1) <= 0.03,
          a_increasing=all(T3[ks[i+1]]['a_mean'] > T3[ks[i]]['a_mean'] for i in range(len(ks)-1)),
          c_increasing=all(T3[ks[i+1]]['c_mean'] > T3[ks[i]]['c_mean'] for i in range(len(ks)-1)),
          diff_within_3SE={str(k): bool(abs(T3[k]['diff']) <= 3*T3[k]['diff_se']) for k in (8, 16, 64, 256)})
out['T3_predictions'] = t3
pr('T3 preds', t3)
# deficit scaling
for lab, key in (('a', 'a_mean'), ('c', 'c_mean')):
    x = np.log([2*k for k in (8, 16, 64, 256)]); y = np.log([4 - T3[k][key] for k in (8, 16, 64, 256)])
    out[f'T3_deficit_exponent_{lab}'] = stats.linregress(x, y).slope
    pr('T3 deficit slope', lab, out[f'T3_deficit_exponent_{lab}'])

def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)): return o.item()
    if isinstance(o, np.bool_): return bool(o)
    return o
json.dump(clean(out), open('results.json', 'w'), indent=1)

# ---------------- plots
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
for d, col in ((2, 'C0'), (3, 'C1')):
    Nn = np.array(Ns)
    ax[0].errorbar(Nn, [T1[d][N]['W_mean'] for N in Ns], [T1[d][N]['W_se'] for N in Ns], fmt='o-', color=col, label=f'W d={d}')
    ax[0].axhline(d, color=col, ls=':')
    ax[1].loglog(Nn, [T1[d][N]['MST_mean'] for N in Ns], 'o-', color=col, label=f'MST d={d}')
    ax[1].loglog(Nn, [T1[d][N]['W_mean'] for N in Ns], 's--', color=col, label=f'W d={d}')
    ax[2].loglog(Nn, [T1[d][N]['ratio_W_MST'] for N in Ns], 'o-', color=col, label=f'W/MST d={d}')
    Nf = np.array([100, 10000]); y0 = T1[d][100]['ratio_W_MST']
    ax[2].loglog(Nf, y0*(Nf/100.)**(-(d-1)/d), ':', color=col, label=f'N^-{(d-1)/d:.2f}')
ax[0].set_xscale('log'); ax[0].set_title('T1: W vs N (dotted: V1 of unit cube)'); ax[0].legend(); ax[0].set_xlabel('N')
ax[1].set_title('T1: MST and W'); ax[1].legend(); ax[2].set_title('T1: W/MST'); ax[2].legend()
plt.tight_layout(); plt.savefig('T1.png', dpi=120); plt.close()
fig, ax = plt.subplots(1, 4, figsize=(18, 4.2))
ax[0].plot(n_, W, 'o-'); ax[0].set_title('T2: W_n'); ax[0].set_xlabel('n')
ax[1].plot(n_, Rstar, 'o-', label='R_star=R_mst'); ax[1].plot(n_, Rall, 's-', label='R_all'); ax[1].set_yscale('log'); ax[1].legend(); ax[1].set_title('ratios')
ax[2].plot(n_, M, 'o-'); ax[2].set_title('marginal cost M(n)=W_n-W_{n-1}')
ax[3].plot(range(1, 15), D2W, 'o-', label='D2 W'); ax[3].plot(range(2, 15), D2star, 's-', label='D2 R_star'); ax[3].plot(range(2, 15), D2all, '^-', label='D2 R_all')
ax[3].axvline(3, color='k', ls=':'); ax[3].axhline(0, color='gray'); ax[3].legend(); ax[3].set_title('second differences (dotted: n=3)'); ax[3].set_yscale('symlog', linthresh=1e-4)
plt.tight_layout(); plt.savefig('T2.png', dpi=120); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].errorbar(ks, [T3[k]['a_mean'] for k in ks], [T3[k]['a_se'] for k in ks], fmt='o-', label='(a) mirrored')
ax[0].errorbar(ks, [T3[k]['c_mean'] for k in ks], [T3[k]['c_se'] for k in ks], fmt='s--', label='(c) random 2k')
ax[0].axhline(4, color='k', ls=':'); ax[0].set_xscale('log'); ax[0].set_title('T3: W vs k'); ax[0].legend(); ax[0].set_xlabel('k pairs')
ax[1].errorbar(ks, [T3[k]['diff'] for k in ks], [T3[k]['diff_se'] for k in ks], fmt='o-'); ax[1].axhline(0, color='gray'); ax[1].set_xscale('log'); ax[1].set_title('T3: mirrored - random (±SE)')
plt.tight_layout(); plt.savefig('T3.png', dpi=120); plt.close()
pr('done')
