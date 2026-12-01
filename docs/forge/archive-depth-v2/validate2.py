"""archive-depth v2 validation (LOCK v2 §7). Synthetic data and unit checks only; touches no scored output.
Validation seeds 100..102. Writes validation_output.txt."""
import itertools, json
import numpy as np
import armhb2 as A, armk2, births as B
import armk as K
OUT = []; FAIL = []
def pr(s): OUT.append(s); print(s)
def check(name, ok, detail=''):
    pr(f'{name}: {"PASS" if ok else "FAIL"} {detail}');
    if not ok: FAIL.append(name)

# V1 interval rule unit tests
cases = [((1500, 1500), (1490, 1490), 14, True), ((1500, 1500), (1486, 1486), 14, False), ((1500, 1502), (1488, 1488), 14, False),
         ((1500, 1500), (1486, 1490), 14, False), ((1500, 1500), (1487, 1490), 14, True), (None, (1490, 1490), 14, False),
         ((1500, 1500), None, 14, False), ((1500, 1500), (1501, 1501), 0, True), ((1500, 1500), (1500, 1500), 0, False),
         ((1436, 1437), (1424, 1424), 14, True), ((1436, 1437), (1423, 1423), 14, False)]
check('V1 conservative interval rule', all(B.gap_excluded(a, b, n) == e for a, b, n, e in cases), f'{len(cases)} cases')

# V2 synthetic soundness: Arm K-like pedigree, births b = 2026 - 25*depth + U{-4..4}; all persons of the parent's sex
for seed in (100, 101, 102):
    W = K.World(seed, kmax=8); r = np.random.default_rng([20261128, 99, seed])
    by = 2026 - 25 * W.depth + r.integers(-4, 5, W.n)
    blank = r.random(W.n) < 0.05
    iv = [None if blank[i] else (int(by[i]), int(by[i])) for i in range(W.n)]
    cut_true = 0; kept_child = 0; n_test = 0; excl_any = 0
    children_of = {}
    for x in range(W.n):
        for p in (W.sf[x], W.mo[x]):
            if p >= 0: children_of.setdefault(p, []).append(x)
    for x in range(0, W.n, 7):
        if W.sf[x] < 0: continue
        for p in (W.sf[x], W.mo[x]):
            cut_true += B.gap_excluded(iv[x], iv[p], 16)
        for c in children_of.get(x, []):
            n_test += 1
            if iv[x] is not None and iv[c] is not None: kept_child += not B.gap_excluded(iv[x], iv[c], 12)
            elif B.gap_excluded(iv[x], iv[c], 12): excl_any += 1
    check(f'V2 seed {seed} soundness (true parent never cut, N=16)', cut_true == 0, f'cut {cut_true}')
    check(f'V2 seed {seed} own children excluded when both dated (N=12)', kept_child == 0, f'kept {kept_child} of {n_test}')
    check(f'V2 seed {seed} blank never excludes', excl_any == 0)

# V3 open population
for seed in (100,):
    Wc = K.World(seed); Wo = armk2.OpenWorld(seed, 0.2); Wz = armk2.OpenWorld(seed, 1e-12)
    gc = Wc.genotypes(0.0)[0]; gz = Wz.genotypes(0.0)[0]
    check('V3a OpenWorld with m -> 0 reproduces the closed genotypes', np.array_equal(gc, gz))
    rc = armk2.a1a(Wc, np.zeros(Wc.n, bool)); ro = armk2.a1a(Wo, Wo.imm)   # a1a asserts soundness internally
    check('V3b soundness asserts passed (true parent never excluded, eps = 0, s = 1)', True)
    check('V3c open arm: kinship at depth 0 lower than closed', ro[0]['kin'] < rc[0]['kin'], f"{ro[0]['kin']:.4f} vs {rc[0]['kin']:.4f}")
    check('V3d founders-of-depth-24 children: kinship 0 in both', rc[24]['kin'] == 0 and ro[24]['kin'] == 0)
    frac = Wo.imm[(Wo.depth >= 1) & (Wo.depth <= 24)].mean()
    check('V3e immigrant share ~ m', abs(frac - 0.2) < 0.03, f'{frac:.3f}')
    # kinship recursion vs direct v1-style recursion on a small check: phi(x,x) for natives = 0.5(1+F)

# V4 full-sib exclusion rate: exact enumeration vs Monte-Carlo
def enum_rate(kind):
    tot = 0.0
    # grandparents g1 (a,b), g2 (c,d); mate (e,f); T gets one of g1 and one of g2; S likewise (indep.); X gets one of T, one of mate
    for al in itertools.product((0, 1), repeat=6):
        a, b, c, d, e, f_ = al; pa = 1 / 64
        for t1, t2, s1, s2, xt, xm in itertools.product((0, 1), repeat=6):
            T = ((a, b)[t1], (c, d)[t2]); S = ((a, b)[s1], (c, d)[s2]); U = (e, f_)
            X = T[xt] + U[xm]
            C = sum(S) if kind == 'sib' else None
            if kind == 'unrel':
                for u1, u2 in itertools.product((0, 1), repeat=2):
                    C = u1 + u2
                    tot += pa / 64 / 4 * (((X == 0) and C == 2) or ((X == 2) and C == 0))
                continue
            tot += pa / 64 * (((X == 0) and C == 2) or ((X == 2) and C == 0))
    return tot
es, eu = enum_rate('sib'), enum_rate('unrel')
r = np.random.default_rng([20261128, 98, 100]); n = 400000
g1 = r.integers(0, 2, (n, 2)); g2 = r.integers(0, 2, (n, 2)); mate = r.integers(0, 2, (n, 2))
pick = lambda g: g[np.arange(n), r.integers(0, 2, n)]
T0, T1 = pick(g1), pick(g2); S = pick(g1) + pick(g2)
X = np.where(r.integers(0, 2, n) == 0, T0, T1) + pick(mate)
mc = np.mean(((X == 0) & (S == 2)) | ((X == 2) & (S == 0))); se = np.sqrt(mc * (1 - mc) / n)
check('V4 full-sib per-marker exclusion (outbred, p = 0.5)', abs(mc - es) < 3 * se, f'exact {es:.5f} (DERIVED), MC {mc:.5f} +- {se:.5f}; unrelated exact {eu:.5f}')

# V5 baselines reproduce v1
check('V5 k0 pairs at 251 false (26 all wholly-wrong, 42 all half-right)',
      A.H.k0_pairs(251, 0, A.E_TRIO) == 26 and A.H.k0_pairs(0, 251, A.E_TRIO) == 42)
check('V5b single-parent k0 at 42 false = 51', A.H.k0_pairs(42, 0, (0.125, 0)) == 51)

# V6 birth modes
b = B.Births(); ba = B.Births(contested='alt'); bu = B.Births(unc='blank'); bw = B.Births(unc='widen'); br = B.Births(ranges=False); bn = B.Births(supp=False, ranges=False)
ok = (b.interval('elisabeth_habsburg') == (1436, 1437) and b.interval('cymburgis_masovia') == (1394, 1397) and b.interval('afonso_barcelos') is None
      and b.interval('john_ii_aragon') == (1398, 1398) and ba.interval('john_ii_aragon') == (1397, 1397) and ba.interval('charles_i_baden') == (1427, 1427)
      and bu.interval('ernst_austria') is None and bw.interval('ernst_austria') == (1375, 1379) and b.interval('ernst_austria') == (1377, 1377)
      and br.interval('cymburgis_masovia') is None and bn.interval('kunigunde_of_austria') is None and b.interval('kunigunde_of_austria') == (1465, 1465))
check('V6 birth modes (intervals, contested, uncertain, blank)', ok)
D = A.Data2()
check('V7 Habsburg loader carried over: F(Charles II) = 0.236597', abs(D.F('charles_ii_spain') - 0.236597) < 1e-4)
nb = sum(1 for p in D.ids if D.binv[p] is None)
check('V8 blank births after supplement = 1 (Afonso)', nb == 1, f'{nb}')

pr('VALIDATION: ' + ('ALL PASS' if not FAIL else f'FAILED {FAIL}'))
open('validation_output.txt', 'w').write('\n'.join(OUT) + '\n')
