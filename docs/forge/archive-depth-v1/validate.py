"""archive-depth v1 validation (LOCK §8). Validation uses seeds >= 100 (never scored seeds) except V6, which
re-runs v5's own instances. Usage: python3 validate.py [V1 V2 ...]"""
import sys, json, math, importlib.util, time
import numpy as np
import decay as DC
import armk as K

out = {}
def rep(name, ok, detail):
    out[name] = dict(ok=bool(ok), detail=detail)
    print(('PASS ' if ok else 'FAIL ') + name + ': ' + json.dumps(detail, default=str)[:600], flush=True)

def chem():
    spec = importlib.util.spec_from_file_location('dch', '/workspace/chemist/archive-depth/decay_channels.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def V1():
    c = chem(); worst = 0.0; n = 0
    for g in np.arange(0, 60.01, 0.5):
        t = g * DC.T
        for th in (260.5, 521.0, 100.0, 500.0, 2000.0):
            worst = max(worst, abs(c.dna_survival(g, th) - DC.s1(t, th))); n += 1
            for tau in (100.0, 500.0, 5000.0, math.inf):
                worst = max(worst, abs(c.written_survival(g, th, tau) - DC.copy_surv(t, th, tau))); n += 1
                worst = max(worst, abs(c.written_group_survival(g, (th, th), tau) - (1 - DC.p_lost_shared(t, (th, th), tau)))); n += 1
        for k in (1, 16, 51):
            for e in (0, 0.001, 0.01, 0.05):
                worst = max(worst, abs(c.p_true_excluded_all_or_nothing(c.dna_survival(g), k, e) - DC.p_true_excl_aon(DC.s1(t, 521), k, e))); n += 1
        q1 = c.q_independent([c.dna_survival(g), c.written_survival(g, 521, 500), c.oral_survival(g, 75)])
        q2 = DC.q_eff(g, dna=521, written=(521, (500.0,)), oral=75)
        worst = max(worst, abs(q1 - q2)); n += 1
    rep('V1 decay functions == decay_channels.py', worst <= 1e-9, dict(points=n, max_abs_diff=worst))

def V2():
    rows = [(nm, v, e, tol, abs(v - e) <= tol + 1e-12) for nm, v, e, tol in DC.derived_checks()]
    rep('V2 DERIVED code checks (crossings, P3 order, P5 probabilities)', all(r[4] for r in rows),
        [dict(check=r[0], value=round(r[1], 4), expected=r[2], ok=r[4]) for r in rows])

def V3V4():
    """V3 monotonicity: adding channels never grows any surviving set nor un-pins a child.
    V4 soundness: eps=nu=om=0 -> no UBW, no EMPTY (true pair never excluded)."""
    W = K.World(100, kmax=1024); fc = {}
    chain = [dict(snp='nuc', mt=None, w=None, oral=None, eps=0., nu=0., om=0.),
             dict(snp='nuc', mt=20, w=None, oral=None, eps=0., nu=0., om=0.),
             dict(snp='nuc', mt=20, w=(500., 500., 1), oral=None, eps=0., nu=0., om=0.),
             dict(snp='nuc', mt=20, w=(500., 500., 1), oral=75., eps=0., nu=0., om=0.)]
    dbg = []
    for c in chain:
        d = []; K.evaluate(W, c, fc, debug=d); dbg.append(d)
    viol = 0; unpin = 0
    for a, b in zip(dbg, dbg[1:]):
        for ra, rb in zip(a, b):
            viol += int((rb[2] > ra[2]).sum() + (rb[3] > ra[3]).sum())
            pa = (ra[2] == 1) & (ra[3] == 1); pb = (rb[2] == 1) & (rb[3] == 1)
            unpin += int((pa & ~pb).sum())
    rep('V3 monotonicity (Arm K channel chain)', viol == 0 and unpin == 0, dict(set_growth=viol, unpinned=unpin))
    bad = 0; checked = 0
    for name, c in K.configs().items():
        if c['eps'] == 0 and c['nu'] == 0 and c['om'] == 0:
            r = K.evaluate(W, c, fc)
            for row in r:
                for k in [kk for kk in row if isinstance(row[kk], dict)]:
                    checked += 1; bad += int(row[k]['UBW'] > 0 or row[k]['EMPTY'] > 0)
    rep('V4 soundness (eps=nu=om=0: no UBW, no EMPTY)', bad == 0, dict(rows_checked=checked, violations=bad))

def V5():
    """per-SNP exclusion of unrelated candidates (depth-24 children vs founders), no decay.
    V5 as locked (vs mean 2p^2q^2 from founder p-hat) is reported; V5-exact (Amendment A2) compares with the
    exact Mendelian expectation given the realised parental and candidate genotypes and is the pass rule."""
    zs = []; zx = []; det = []
    for seed in range(100, 105):
        W = K.World(seed, kmax=1024)
        geno, hap, bf = W.genotypes(0.0)
        d = 24
        xs = np.arange(K.pid(d, 0), K.pid(d, 0) + K.NG)
        fa = geno[K.pid(25, 0):K.pid(25, 0) + K.NG]
        p = (fa.sum(0) / (2 * K.NG)); e_j = 2 * p**2 * (1 - p)**2
        for slot, rc in ((0, range(K.NM)), (1, range(K.NM, K.NG))):
            cs = np.array([K.pid(d + 1, j) for j in rc])
            truth = bf[xs] if slot == 0 else W.mo[xs]
            X = geno[xs]; C = geno[cs]
            opp = ((X == 0)[:, None, :] & (C == 2)[None]) | ((X == 2)[:, None, :] & (C == 0)[None])
            mask = cs[None, :] != truth[:, None]
            rate_j = opp[mask].mean(0)
            diff = rate_j - e_j
            z = diff.mean() / (diff.std(ddof=1) / math.sqrt(len(diff)))
            tf = geno[bf[xs]] / 2.0; tm = geno[W.mo[xs]] / 2.0
            E = (1 - tf)[:, None, :] * (1 - tm)[:, None, :] * (C == 2)[None] + (tf * tm)[:, None, :] * (C == 0)[None]
            dm = (opp.astype(float) - E)[mask].mean(0)
            z2 = dm.mean() / (dm.std(ddof=1) / math.sqrt(len(dm)))
            zs.append(z); zx.append(z2)
            det.append(dict(seed=seed, slot=slot, sim=round(float(rate_j.mean()), 5), hwe_2p2q2=round(float(e_j.mean()), 5),
                            z_locked=round(float(z), 2), exact=round(float(E[mask].mean()), 5), z_exact=round(float(z2), 2)))
    rep('V5 (as locked) per-SNP exclusion within 3 SE of mean 2p^2q^2', all(abs(z) <= 3 for z in zs), det)
    rep('V5-exact (Amendment A2) per-SNP exclusion within 3 SE of exact Mendelian expectation', all(abs(z) <= 3 for z in zx), [dict(seed=r['seed'], slot=r['slot'], z_exact=r['z_exact']) for r in det])

def V6():
    sys.path.insert(0, '/workspace/physics/pnp/truth-matrix-v5')
    import engine as E
    v5 = {}
    for l in open('/workspace/physics/pnp/truth-matrix-v5/results_synth.jsonl'):
        r = json.loads(l)
        if r.get('N') == 8 and r.get('D') == 1 and r.get('rho') == 1.0 and r.get('q') in (0.1, 0.25) and r.get('seed') in range(5):
            v5[(r['q'], r['seed'])] = r
    mism = []
    for (q, seed), r in sorted(v5.items()):
        inst = E.make_synth(8, 1, 1.0, q, seed); muts = E.observed_muts(inst); ex = E.exact(inst, muts)
        rec = dict(count=ex['count'], n_muts=len(muts))
        if ex['count'] == 1 and not ex['capped']:
            rec['dstar_solved'] = E.dstar(inst, ex['cnf'])['solved']
        for k, v in rec.items():
            if r.get(k) != v: mism.append(dict(q=q, seed=seed, field=k, v5=r.get(k), now=v))
    rep('V6 v5 engine identity (N=8,D=1,rho=1,q in {.1,.25}, seeds 0..4)', len(v5) == 10 and not mism, dict(n=len(v5), mismatches=mism))

def V8():
    rng = np.random.default_rng(424242); R = 200000; det = []; ok = True
    for ns in (1, 2):
        for g in (4, 10, 20):
            t = g * DC.T; th, tau = 500.0, 500.0
            lost = np.ones(R, bool)
            for i in range(ns):
                site_ok = tau * rng.standard_exponential(R) > t
                lost &= ~(site_ok & (rng.random(R) < DC.s1(t, th)))
            mc = lost.mean(); an = DC.p_lost_copies(t, th, (tau,) * ns); se = math.sqrt(an * (1 - an) / R)
            ok &= abs(mc - an) <= 3 * se
            det.append(dict(n_sites=ns, g=g, mc=round(float(mc), 5), analytic=round(an, 5), se=round(se, 5)))
    rep('V8 copies model MC vs analytic P_lost', ok, det)

if __name__ == '__main__':
    which = sys.argv[1:] or ['V1', 'V2', 'V3V4', 'V5', 'V6', 'V8']
    t0 = time.time()
    for w in which: globals()[w]()
    out['_meta'] = dict(when=time.strftime('%Y-%m-%d %H:%M:%S %Z'), seconds=round(time.time() - t0, 1), which=which)
    json.dump(out, open('validation_KD.json', 'w'), indent=1, default=str)
