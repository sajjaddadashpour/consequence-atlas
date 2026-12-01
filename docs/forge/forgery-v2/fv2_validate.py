"""Validation (LOCK sec 6), run BEFORE the lock commit.  (A) synthetic toy archive with known answers (rules, generators,
genotypes, analytic rates, analysis end-to-end on synthetic rows); (B) bootstrap coverage on synthetic Bernoulli rows;
(C) real Habsburg archive: NON-RATE checks only (hashes, baseline 0 violations in every layer = the canon-law definition
sanity check on the true record, genotype equivalence, target / reach counts, impediment audit).  No forgery is scored
on real data here.  usage: python fv2_validate.py > validation_output.txt"""
import sys, os, json, gzip, hashlib, collections, tempfile
from fractions import Fraction as Fr
from itertools import product
import numpy as np
import v1link
from v1link import AR, FG, real
from archive import Arch
import rules2 as R, forge2 as F2, genos as G, run2 as RUN, fv2_analyze as AN

FAILS = []
def check(name, cond, info=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' | ' + str(info) if info != '' else '')); sys.stdout.flush()
    if not cond: FAILS.append(name)


# ======================= A. toy archive
print('== A. synthetic toy archive')
def toy():
    a = Arch(); P = {}
    def add(pid, sx, b, f=None, m=None, w=0):
        P[pid] = dict(sex=sx, b=b, f=f, m=m, w=w)
    for pid, sx, b in [('A', 'M', 1400), ('B', 'F', 1402), ('C', 'M', 1401), ('Dd', 'F', 1403), ('E', 'M', 1400),
                       ('Fw', 'F', 1404), ('X1', 'M', 1405), ('X2', 'F', 1406), ('Z1', 'M', 1398), ('Z2', 'F', 1399), ('N0', 'F', 1426)]:
        add(pid, sx, b)
    add('P1', 'M', 1425, 'A', 'B'); add('P2', 'F', 1428, 'A', 'B'); add('Q1', 'M', 1426, 'C', 'Dd'); add('Q2', 'F', 1429, 'C', 'Dd')
    add('R1', 'M', 1424, 'E', 'Fw'); add('R2', 'F', 1427, 'E', 'Fw'); add('Y1', 'F', 1430, 'X1', 'X2'); add('Y2', 'M', 1428, 'X1', 'X2')
    add('W1', 'M', 1422, 'Z1', 'Z2'); add('W2', 'F', 1425, 'Z1', 'Z2')
    add('S1', 'M', 1452, 'P1', 'Q2'); add('S2', 'F', 1455, 'P1', 'Q2'); add('T1', 'M', 1450, 'R1', 'P2'); add('T2', 'F', 1453, 'R1', 'P2')
    add('V1', 'M', 1451, 'Y2', 'R2'); add('V2', 'F', 1454, 'W1', 'N0'); add('V3', 'M', 1455, 'W1', 'N0')
    add('U1', 'M', 1478, 'S1', 'T2'); add('U2', 'F', 1480, 'Q1', 'S2'); add('U3', 'F', 1479, 'V1', 'V2'); add('U4', 'M', 1476, 'T1', 'W2')
    marr = [('A', 'B', 1420), ('C', 'Dd', 1421), ('E', 'Fw', 1419), ('X1', 'X2', 1425), ('Z1', 'Z2', 1418), ('P1', 'Q2', 1450),
            ('R1', 'P2', 1448), ('Y2', 'R2', 1449), ('W1', 'N0', 1451), ('S1', 'T2', 1475), ('Q1', 'S2', 1474), ('V1', 'V2', 1476)]   # T1 x W2 (child U4): recorded parents with NO marriage row -> IIb target
    a.sex = {p: v['sex'] for p, v in P.items()}
    a.binv = {p: (v['b'], v['b']) for p, v in P.items()}
    a.dwin = {p: (v['b'] + 60, v['b'] + 62) for p, v in P.items()}
    a.dayb = {p: None for p in P}; a.dayd = {p: None for p in P}
    a.links = sorted([(p, 'father', v['f']) for p, v in P.items() if v['f']] + [(p, 'mother', v['m']) for p, v in P.items() if v['m']])
    a.marr = [dict(id=f'TM{i}', h=h, w=w, s=s, e=s + 30) for i, (h, w, s) in enumerate(marr)]
    a.alive = set(P)
    rows = [dict(id='TM9', h='S1', w='T2', kind='term', val=(2, 2), layer='dispB', contested=False),
            dict(id='TM10', h='Q1', w='S2', kind='term', val=(1, 2), layer='dispB', contested=False),
            dict(id='TM11', h='V1', w='V2', kind='degree', val=3, layer='dispA', contested=False)]
    return a, rows, P

a, trows, TP = toy()
check('A1 toy truth: 0 violations in every layer', not R.all_violations(a, trows), R.all_violations(a, trows))
pm = R.parent_map(a)
check('A2 canonical degree: S1-T2 first cousins = 2 via A/B', R.degree_info(pm, 'S1', 'T2')[0][:3] == (2, 2, 2))
check('A3 canonical degree: Q1-S2 uncle-niece = 2 (1 step / 2 steps)', R.degree_info(pm, 'Q1', 'S2')[0][:3] == (2, 1, 2))
check('A4 V1-V2 unrelated in tree -> explicit 3rd degree row open-world, no violation', not R.disp_violations(a, [trows[2]]))
b = F2.apply2(a, [('set_parent', 'T2', 'mother', 'Y1')])
v = R.disp_violations(b, trows)
check('A5 WITNESS: swapping T2 mother to unrelated Y1 (complete slots) violates first-cousin row', 'dispB|WITNESS|TM9' in v, v)
adj = AR.adjacency(a)
rad = AR.scope_radius(adj, ('T2', 'P2', 'Y1'), v.get('dispB|WITNESS|TM9', ()))
check('A6 that scope reaches >= 2 steps (invisible to an r = 1 forger)', rad >= 2, rad)
check('A7 the swap breaks no base rule', not AR.violations(b))
b2 = F2.apply2(a, [('set_parent', 'T2', 'father', 'P1')])
v2 = R.disp_violations(b2, trows)
check('A8 CLOSE: making T2 a half-sister of S1 (degree 1 < 2) violates', 'dispB|CLOSE|TM9' in v2, v2)
b3 = F2.apply2(a, [('set_parent', 'S2', 'mother', 'Y1')])   # S2 no longer niece of Q1 via Q2; Y1 slots incomplete at depth 2?
v3 = R.disp_violations(b3, trows)
check('A9 open world: WITNESS needs complete slots (S2 grandparents via Y1 = X1, X2 present -> complete -> violates)', 'dispB|WITNESS|TM10' in v3, v3)
b4 = a.clone(); b4.links = [l for l in b4.links if not (l[0] == 'Y1')]
b4 = F2.apply2(b4, [('set_parent', 'S2', 'mother', 'Y1')])
check('A10 open world: same swap with Y1 parentless -> slots incomplete -> no violation', not R.disp_violations(b4, trows))
# explicit-degree row: make V1, V2 related at degree 2 (closer than stated 3) -> CLOSE
b5 = F2.apply2(a, [('set_parent', 'V2', 'father', 'Y2')])   # V2 child of Y2 -> V1 (child of Y2) half-sib: degree 1
check('A11 explicit degree CLOSE (half-siblings vs stated 3rd degree)', 'dispA|CLOSE|TM11' in R.disp_violations(b5, trows))
# chain rule
c = Arch(); c.sex = {'g': 'M', 'p': 'F', 'y': 'M'}; c.binv = {'g': (1400, 1400), 'p': None, 'y': (1440, 1440)}
c.dwin = {k: (1500, 1501) for k in c.sex}; c.dayb = {k: None for k in c.sex}; c.dayd = dict(c.dayb)
c.links = [('p', 'father', 'g'), ('y', 'mother', 'p')]; c.marr = []; c.alive = set(c.sex)
check('A12 chain: truth (1440 vs 1400, L=2) ok', not R.chain_violations(c))
c2 = c.clone(); c2.binv['y'] = (1425, 1425)
check('A13 chain: blank parent, grandchild 25 y after grandparent -> violated; base rules silent', bool(R.chain_violations(c2)) and not AR.violations(c2))
c3 = c.clone(); c3.binv['p'] = (1412, 1416); c3.binv['y'] = (1426, 1426)
check('A14 chain: parent interval width 4 (1412-1416), child 1426 passes L (14) but violates chain (26 < 28)',
      bool(R.chain_violations(c3)) and not AR.violations(c3))
ok_t = True
c4 = c.clone(); c4.binv['p'] = (1420, 1420)
for vv in range(1300, 1500):
    c4.binv['y'] = (vv, vv)
    if R.chain_violations(c4) and not any(k.startswith('L|') for k in AR.violations(c4)): ok_t = False
check('A15 DERIVED transitivity: with exact-year intermediates a chain violation implies a link violation (all 200 values)', ok_t)
# generators on toy
span = (1398, 1540)
gi_t = {p: i for i, p in enumerate(sorted(a.alive))}
gt = np.random.default_rng(5).integers(0, 3, size=(len(gi_t), 400)).astype(np.int8)  # placeholder genotypes (DNA columns unused for toy rules checks)
# make toy genotypes consistent with the toy record (Mendelian) for the register baseline
class TD: pass
def toy_D(P, extra_children=()):
    D = TD(); D.rec = {p: (v['f'], v['m']) for p, v in P.items() if v['f'] and v['m']}
    order = []; seen = set()
    def visit(x):
        if x in seen: return
        seen.add(x)
        for q in D.rec.get(x, ()): visit(q)
        order.append(x)
    for x in sorted(P): visit(x)
    D.order = order; D.gi = {x: i for i, x in enumerate(order)}; D.children = sorted(D.rec); return D
class TM: pass
def toy_M(D, seed, K=400):
    M = TM(); g = np.random.default_rng([7, seed]); n = len(D.order)
    M.found = g.integers(0, 2, size=(n, 2, K), dtype=np.int8); M.trans = g.integers(0, 2, size=(n, 2, K), dtype=np.int8); return M
Dt = toy_D(TP)
allrows = []
RUN.ROWS = trows                          # toy dispensation rows for the toy run only
RUN.ROWS_ALT = trows
for s in range(900, 912):
    Mt = toy_M(Dt, s); gtoy = G.Geno(Dt, Mt).geno()
    allrows += RUN.core(a, list(Dt.children), span, gtoy, Dt.gi, s, 'headline')
RUN.ROWS = R.load_disp(); RUN.ROWS_ALT = R.load_disp(RUN.ALT_ENC)
okr = [r for r in allrows if r['status'] == 'ok']
cnt = collections.Counter((r['stratum'], r['level']) for r in okr)
check('A16 toy run produced rows for every kind', all(any(k[0] == s for k in cnt) for s in F2.STRATA), dict(cnt))
vb = [r for r in okr if r['stratum'] == 'V' and r['level'] in (1, 2, 3) and r['c_base']]
check('A17 DERIVED: kind V careful (r>=1) never breaks a base rule', not vb, len(vb))
v1r = [r for r in okr if r['stratum'] == 'V' and r['level'] == 1]
dc = np.mean([r['c_dispC'] for r in v1r])
check('A18 toy: r = 1 kind-V fakes are caught by the long-reach dispensation layer at a rate > 0 (designed toy)', dc > 0, f'{dc:.3f} of {len(v1r)}')
vR = [r for r in okr if r['stratum'] == 'V' and r['level'] == 'R']
check('A19 toy: random kind V caught by DNA-register at K=128 (unrelated parent swap) > 0.9', np.mean([r['dna128_t1'] for r in vR]) > 0.9,
      np.mean([r['dna128_t1'] for r in vR]))
nul = [r for r in okr if r['stratum'] in ('I', 'IIa', 'IIb', 'IIIn') and r['c_dispC']]
check('A20 DERIVED: dispensation layer never fires for kinds I/IIa/IIb/IIIn', not nul, len(nul))
ctl = [r for r in allrows if r['level'] == 'CTRL' and (any(r[f'c_{l}'] for l in R.LAYERS) or r['dna128_t1'])]
check('A21 true-record control: 0 flags', not ctl)
# nested acceptance (common random numbers): tried counts non-decreasing in r
nest = True
byjob = collections.defaultdict(dict)
for r in allrows:
    if r['level'] != 'CTRL': byjob[(r['seed'], r['stratum'], r['job'])][r['level']] = r
for k, d in byjob.items():
    tr = [d[lv]['tried'] for lv in (0, 1, 2, 3) if lv in d and d[lv]['status'] == 'ok']
    if tr != sorted(tr): nest = False
check('A22 nested acceptance: proposals tried non-decreasing with r', nest)
# determinism
Mt = toy_M(Dt, 900); gtoy = G.Geno(Dt, Mt).geno(); RUN.ROWS = trows; RUN.ROWS_ALT = trows
r1 = RUN.core(a, list(Dt.children), span, gtoy, Dt.gi, 900, 'headline'); r2 = RUN.core(a, list(Dt.children), span, gtoy, Dt.gi, 900, 'headline')
RUN.ROWS = R.load_disp(); RUN.ROWS_ALT = R.load_disp(RUN.ALT_ENC)
check('A23 determinism (same seed -> identical rows)', json.dumps(r1, sort_keys=True) == json.dumps(r2, sort_keys=True))

# ---- genotype layer: analytic per-marker rates on a large outbred toy (many independent families)
print('\n-- genotype layer vs analytic outbred rates')
def enum_rates(rel):
    tot = Fr(0); tots = Fr(0)
    for a1, a2, b1, b2, m1, m2, u1, u2 in product((0, 1), repeat=8):
        for tf, tm, rf, rm, cx, cm in product((0, 1), repeat=6):
            T = ((a1, a2)[tf], (b1, b2)[tm]); Rr = ((a1, a2)[rf], (b1, b2)[rm]) if rel == 'brother' else (u1, u2)
            gx = T[cx] + (m1, m2)[cm]; gr = sum(Rr); gm = m1 + m2; w = Fr(1, 2 ** 14)
            lo = (gr == 2) + (gm == 2); hi = (gr >= 1) + (gm >= 1)
            tot += w * (not (lo <= gx <= hi)); tots += w * ((gx == 0 and gr == 2) or (gx == 2 and gr == 0))
    return tot, tots
eu, esu = enum_rates('unrelated'); eb, esb = enum_rates('brother')
check('A24 DERIVED exact outbred per-marker exclusion (p = 1/2): trio unrelated 3/16, trio full brother 3/32, single 1/8 and 1/16',
      (eu, eb, esu, esb) == (Fr(3, 16), Fr(3, 32), Fr(1, 8), Fr(1, 16)), (eu, eb, esu, esb))
P2 = {}
for i in range(300):
    for p, sx in ((f'gf{i}', 'M'), (f'gm{i}', 'F'), (f'm{i}', 'F'), (f'h{i}', 'M'), (f'n{i}', 'F')): P2[p] = dict(f=None, m=None)
    P2[f'f{i}'] = dict(f=f'gf{i}', m=f'gm{i}'); P2[f'x{i}'] = dict(f=f'f{i}', m=f'm{i}'); P2[f'y{i}'] = dict(f=f'h{i}', m=f'n{i}')
D2 = toy_D(P2); M2 = toy_M(D2, 1); G2 = G.Geno(D2, M2); hap = G2.haps()
rng = np.random.default_rng(3)
res = collections.defaultdict(list)
for i in range(300):
    for who, fa, mo in ((f'x{i}', f'f{i}', f'm{i}'), (f'y{i}', f'h{i}', f'n{i}')):   # in-tree father / founder father
        for arm in ('unrelated', 'brother'):
            src = G.unrelated_source(400, rng) if arm == 'unrelated' else G.brother_source(G2, hap, fa, rng)
            g = G2.geno({who: src}); gx, gf, gm = g[D2.gi[who]], g[D2.gi[fa]], g[D2.gi[mo]]
            res[(arm, 'founder' if who[0] == 'y' else 'intree')].append((G.trio_incons(gx, gf, gm).mean(), G.single_incons(gx, gf).mean()))
for k, vals in sorted(res.items()):
    tr = np.mean([x[0] for x in vals]); sg = np.mean([x[1] for x in vals])
    et, es = (3 / 16, 1 / 8) if k[0] == 'unrelated' else (3 / 32, 1 / 16)
    check(f'A25 simulated per-marker rate {k}: trio {tr:.4f} (exact {et:.4f}), single {sg:.4f} (exact {es:.4f})',
          abs(tr - et) < 0.005 and abs(sg - es) < 0.005)
g0 = G2.geno(); ok0 = all(not G.trio_incons(g0[D2.gi[c]], g0[D2.gi[D2.rec[c][0]]], g0[D2.gi[D2.rec[c][1]]]).any() for c in D2.children)
check('A26 error-free true record: no trio inconsistency anywhere', ok0)

# ---- dna_core end-to-end on a 46-trio toy (honest arm vs analytic, kind IV arms)
print('\n-- dna_core on a toy with 46 independent child trios (outbred)')
P3 = {}
for i in range(46):
    for p in (f'f{i}', f'm{i}'): P3[p] = dict(f=None, m=None)
    P3[f'x{i}'] = dict(f=f'f{i}', m=f'm{i}')
D3 = toy_D(P3); a3 = Arch(); a3.sex = {p: ('M' if p[0] == 'f' else 'F') for p in P3}; a3.alive = set(P3)
a3.links = sorted([(c, 'father', v['f']) for c, v in P3.items() if v['f']] + [(c, 'mother', v['m']) for c, v in P3.items() if v['m']])
drows = []
for s in range(900, 940):
    drows += RUN.dna_core(D3, toy_M(D3, s), a3, s)
hon = [r for r in drows if r['stratum'] == 'honest']
th = 1 - (1 - 0.01 * (1 - (13 / 16) ** 128)) ** 46
emp = np.mean([r['dna128_t1'] for r in hon])
check(f'A27 honest arm on toy: share of trees with >= 1 discrepancy at K=128 {emp:.3f} vs outbred theory {th:.3f} (2000 trees, |diff| < 0.04)', abs(emp - th) < 0.04)
for K in (16, 20, 32):
    u = np.mean([r[f'dna{K}_t1'] for r in drows if r['stratum'] == 'IV-unrelated']); bb = np.mean([r[f'dna{K}_t1'] for r in drows if r['stratum'] == 'IV-brother'])
    check(f'A28 kind IV toy K={K}: unrelated {u:.3f} (theory {1 - (13 / 16) ** K:.3f}), brother {bb:.3f} (theory {1 - (29 / 32) ** K:.3f})',
          abs(u - (1 - (13 / 16) ** K)) < 0.04 and abs(bb - (1 - (29 / 32) ** K)) < 0.04)
e1 = np.mean([r['frac_child16_t1'] for r in drows if r['stratum'] == 'eps0.01']); e5 = np.mean([r['frac_child16_t1'] for r in drows if r['stratum'] == 'eps0.05'])
check(f'A29 genotyping error produces true false alarms per child that rise with eps (toy, K=16): eps 0.01 {e1:.3f}, eps 0.05 {e5:.3f}', 0 < e1 < e5 <= 1)
check('A30 kind IV flags only the target trio', not any(r['others_flagged'] for r in drows if r['stratum'].startswith('IV')))
# ---- analysis end-to-end on the synthetic rows
tmp = tempfile.mkdtemp()
with gzip.open(os.path.join(tmp, 'syn.jsonl.gz'), 'wt') as fo:
    fo.write(json.dumps(dict(seed=0, task='headline', rows=allrows)) + '\n'); fo.write(json.dumps(dict(seed=0, task='dna', rows=drows)) + '\n')
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf): AN.main(os.path.join(tmp, 'syn.jsonl.gz'), tmp + '/')
vj = json.load(open(tmp + '/verdicts.json'))
check('A31 analysis runs end-to-end on synthetic rows and returns F6-F9 verdicts', all(k in vj for k in ('F6', 'F7', 'F8', 'F9')), {k: (vj[k] if isinstance(vj[k], str) else vj[k].get('verdict')) for k in ('F6', 'F7', 'F8', 'F9')})

# ======================= B. bootstrap coverage
print('\n== B. bootstrap coverage on synthetic Bernoulli rows (true p = 0.3)')
cov = 0
for rep in range(20):
    g = np.random.default_rng([55, rep]); rws = []
    for t in range(40):
        pt = np.clip(0.3 + g.normal(0, 0.1), 0, 1)
        rws += [dict(stratum='V', target=f't{t}', seed=k, status='ok', x=int(g.random() < pt)) for k in range(20)]
    p, ci = AN.boot([rws], [lambda r: r['x']], lambda x: x)
    cov += ci[0] <= 0.3 <= ci[1]
check('B1 95% cluster-bootstrap coverage >= 17/20', cov >= 17, f'{cov}/20')
check('B2 floor logic', AN.testable([dict(status='ok', target=f't{i % 8}') for i in range(30)]) and not AN.testable([dict(status='ok', target=f't{i % 7}') for i in range(40)]))

# ======================= C. real archive, non-rate checks
print('\n== C. real Habsburg archive: non-rate checks (no forgery scored)')
FROZ = {'dispensations_supplement.csv': 'f3740c8eb1d0697bc4b7fe6d41799091f3161604fd239d1f2735665a90052f87',
        'dispensations_supplement_notes.md': 'a3d78d048cb803e30bcb6c32387e715a8e239776d7fedba2af31adf94add0ffb',
        'births_supplement.csv': '1d0bddecc0a84af9af238539a7d0aba33b1dd527292b0cdbff247c545ae7f96c',
        'births_supplement_notes.md': 'abfca742638183551ff367e0b99fe637cb0b8aca4b72175f1f3f1542938d1433',
        'life_days.csv': '88509b91122e91a366f76dfe409b6544986f570c44c75fdc9f4ea68f85e9ad32',
        'check_constraints.py': 'f8126b2c8d8cd3bf69738cf02d80173de5afbf1a01fe97ff22220e4c1686ad37',
        'marriages.csv': '371bb268947b19148b7fe1c633b99f5aa4c8e361bbed4d7a3d97e03af2e9a31c',
        'pedigree.csv': 'ce7d794b4cfe42e7d6dc3f6e65e8a158e7aba2a640e73e15c0ca0c4f0b5e66b3',
        'parent_links.csv': 'e587ba5ede678531c502cbac22ad37e786cc2f82eedfff088e519f698b8df86c'}
for fn, h in FROZ.items():
    check(f'C1 sha256 {fn}', hashlib.sha256(open(R.HD + fn, 'rb').read()).hexdigest() == h)
for dens in ('headline', 'nosupp', 'recdecay'):
    D = real.data(dens); ar = real.build_arch(D, real.lost_for(dens, D, 900))
    check(f'C2 true record: 0 violations in every layer (base, dispA, dispB, chain) [{dens}, seed 900]', not R.all_violations(ar, RUN.ROWS))
    check(f'C3 true record: 0 violations with the ALT m019 coding [{dens}]', not R.disp_violations(ar, RUN.ROWS_ALT))
Dh = real.data('headline'); ah = real.build_arch(Dh); pmh = R.parent_map(ah)
M = real.H.Markers(Dh, 900)
check('C4 v2 genotype layer identical to archive-depth Markers.genotypes(nu=0) [seed 900]', np.array_equal(G.Geno(Dh, M).geno(), M.genotypes(0.0)[0]))
cnt0, _ = G.register_check(ah, Dh.gi, M.genotypes(0.0)[0])
check('C5 true record + error-free markers: 0 DNA-register inconsistencies at K=128', G.flag(cnt0, 128) == 0)
print('-- C6 dispensation rows on the TRUE pedigree (definition sanity check; disclosed in LOCK):')
for r in RUN.ROWS:
    best, A, B = R.degree_info(pmh, r['h'], r['w'])
    ah_, bw_ = (r['val'], r['val']) if r['kind'] == 'degree' else r['val']
    print(f"   {r['id']:<46} {r['layer']} stated {r['val']} | tree degree {best[:3] if best else None} via {best[3] if best else '-'} | "
          f"witness slots complete h/w {R.slots_complete(pmh, r['h'], ah_)}/{R.slots_complete(pmh, r['w'], bw_)}")
print('-- C7 impediment audit (descriptive, true record): tree canonical degree of every in-tree marriage vs Historian status')
import csv
for r in csv.DictReader(open(R.HD + R.DISP_FILE, encoding='utf-8')):
    best = R.degree_info(pmh, r['husband_id'], r['wife_id'])[0]
    flag = '  <-- tree implies <= 4th degree, no dispensation or kinship found' if (best and best[0] <= 4 and r['status'] == 'not_applicable_no_known_kinship') else ''
    print(f"   {r['marriage_id']:<46} tree degree {best[0] if best else '-':<2} status {r['status']:<32} precision {r['degree_precision']}{flag}")
tg = F2.targets_all(ah, Dh.children)
check('C8 target counts (headline)', True, {k: len(v) for k, v in tg.items()})
reach = set()
for r in RUN.ROWS:
    dmax = r['val'] if r['kind'] == 'degree' else max(r['val'])
    for sp in (r['h'], r['w']):
        for q, ds in R.anc_depths(pmh, sp, dmax - 1).items(): reach.add(q)
vt = [t for t in tg['V'] if t['x'] in reach]
check('C9 structural reach: kind-V targets whose child is a dispensation spouse or an ancestor within (degree-1) steps of one', True,
      f"{len(vt)} of {len(tg['V'])} targets ({len({t['x'] for t in vt})} children)")
inert = [r['id'] for r in RUN.ROWS if r['h'] not in Dh.children and r['w'] not in Dh.children and
         not any(q in Dh.children for sp in (r['h'], r['w']) for q in R.anc_depths(pmh, sp, 4))]
check('C10 rows no kind-V swap can touch (neither spouse nor any ancestor has two recorded parents)', True, inert)
nec = 0
for t in tg['I']:
    y = t['y']; rel = list(pmh.get(y, {}).values()) + [c for (c, role, p) in ah.links if p == y]
    if any(ah.binv.get(q) is None or ah.binv[q][1] > ah.binv[q][0] for q in rel): nec += 1
check('C11 F8 necessary condition (structural): kind-I targets with a blank or interval-valued parent or child', True, f"{nec} of {len(tg['I'])}")
print('\nALL PASS' if not FAILS else f'\nFAILURES: {FAILS}')
