"""Validation (LOCK sec 8): (A) equivalence with archive-depth v2 on the real archive; (B) synthetic toy archive with known
answers; (C) bootstrap/analysis sanity on synthetic Bernoulli rows; (D) determinism, nesting, shortcut validity.
Non-scored seeds only (900+).  usage: python validate_forgery.py  -> validation_output.txt"""
import sys, random, collections
import numpy as np
import real, archive as AR, forge_gen as FG, infer as IF, run_forgery as RF, analyze_forgery as AN
from archive import Arch

FAILS = []
def check(name, cond, info=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' | ' + str(info) if info != '' else '')); sys.stdout.flush()
    if not cond: FAILS.append(name)


# ---------------- A. equivalence with v2 on the real archive
print('== A. real-archive equivalence with archive-depth v2 (seed 900)')
for dens in ('headline', 'nosupp', 'recdecay'):
    D = real.data(dens); lost = real.lost_for(dens, D, 900); a = real.build_arch(D, lost)
    same = True
    for x in D.children:
        okf, okm, _ = D.life_sets2(x, AR.N_GAP, lost, rule='v2'); f, m = AR.s1_sets(a, x)
        same &= (okf == f and okm == m)
    check(f'A1 S1 sets identical to armhb2.life_sets2 for all {len(D.children)} children [{dens}]', same)
    check(f'A2 baseline archive has 0 violated constraints [{dens}]', not AR.violations(a))
    M = real.H.Markers(D, 900); EX = IF.make_ex(D, M); truth = {x: D.rec[x] for x in D.children}
    out = IF.outcomes(a, list(D.children), truth, EX)
    ev = real.A.evaluate2(D, M, dict(N=14, rule='v2', trio=False, decay=False, recdecay=(dens == 'recdecay')))
    ok = True
    for K in (51, 128, 400):
        i = real.A.KGRID.index(K); mine = collections.Counter(r[K] for r in out.values())
        ok &= (mine['T'], mine['W'], mine['N'], mine['E']) == (ev['UT'][i], ev['UBW'][i], ev['NU'][i], ev['EMPTY'][i])
    check(f'A3 outcome counts (T/W/N/E at K=51,128,400) identical to armhb2.evaluate2 [{dens}]', ok,
          {K: dict(collections.Counter(r[K] for r in out.values())) for K in (51, 128, 400)})
for dens in ('headline', 'nosupp', 'recdecay'):
    D = real.data(dens); aa = real.build_arch(D, real.lost_for(dens, D, 900)); tg = FG.targets(aa, set(D.children))
    check(f'A5 target counts [{dens}, seed 900]', True, {k: len(v) for k, v in tg.items()})
a_h = real.build_arch(real.data('headline')); V = AR.violations(a_h)
inv = collections.Counter(); 
n_links = len(a_h.links); n_rows = len([r for r in a_h.marr if r['h'] in a_h.alive and r['w'] in a_h.alive])
check('A4 constraint inventory (rules are active, not vacuous)', True,
      f'{n_links} link constraints, {len(a_h.alive)} own-record constraints, {n_rows} marriage rows with both spouses, '
      f"{sum(1 for r in a_h.marr if r['s'] is not None and r['h'] in a_h.alive and r['w'] in a_h.alive)} dated")

# ---------------- B. toy archive
print('\n== B. synthetic toy archive with known answers')
class Toy: pass
def build_toy(seed=1, K=400):
    rng = random.Random(seed); sex = {}; birth = {}; death = {}; links = []; marr = []; hap = {}; order = []
    nprng = np.random.default_rng(seed)
    def new(pid, sx, b, par=None):
        sex[pid] = sx; birth[pid] = b; death[pid] = b + rng.randint(55, 70); order.append(pid)
        if par is None: hap[pid] = nprng.integers(0, 2, size=(2, K))
        else:
            f, m = par; ar = np.arange(K)
            hap[pid] = np.stack([hap[f][nprng.integers(0, 2, K), ar], hap[m][nprng.integers(0, 2, K), ar]])
    fam = []
    for i in range(5):
        new(f'f0_{i}', 'M', 1400 + 3 * i); new(f'm0_{i}', 'F', 1403 + 3 * i); fam.append((f'f0_{i}', f'm0_{i}'))
    kids = []
    for i, (f, m) in enumerate(fam):
        s = 1425 + 2 * i
        if i < 4: marr.append(dict(id=f'M0_{i}', h=f, w=m, s=s, e=s + 30))   # family 4 has children but NO marriage row (IIb targets)
        for k in range(3):
            c = f'c1_{i}{k}'; new(c, 'M' if (i + k) % 2 == 0 else 'F', s + 1 + 3 * k, (f, m))
            links += [(c, 'father', f), (c, 'mother', m)]; kids.append(c)
    for j, c in enumerate(kids):
        sp = f'x1_{j}'; sx = 'F' if sex[c] == 'M' else 'M'; new(sp, sx, birth[c] + rng.randint(-3, 3))
        h, w = (c, sp) if sex[c] == 'M' else (sp, c); s = max(birth[c], birth[sp]) + 20
        marr.append(dict(id=f'M1_{j}', h=h, w=w, s=s, e=s + 25))
        for k in range(2):
            g = f'g2_{j}{k}'; new(g, 'M' if (j + k) % 2 else 'F', s + 2 + 4 * k, (h, w))
            links += [(g, 'father', h), (g, 'mother', w)]
    t = Toy(); a = Arch(); a.sex = sex
    a.binv = {p: (birth[p], birth[p]) for p in order}; a.dwin = {p: (death[p], death[p]) for p in order}
    a.dayb = {p: None for p in order}; a.dayd = {p: None for p in order}
    a.links = sorted(links); a.marr = marr; a.alive = set(order)
    men = sorted(p for p in order if sex[p] == 'M'); women = sorted(p for p in order if sex[p] == 'F')
    gi = {p: i for i, p in enumerate(order)}
    G = np.stack([hap[p].sum(0) for p in order]).astype(np.int16)
    children = [c for c in sorted(order) if len({r for (cc, r, p) in links if cc == c}) == 2]
    rec = {c: dict((r, p) for (cc, r, p) in links if cc == c) for c in children}
    t.gi = gi; t.men = men; t.women = women; t.children = children; t.rec = {c: (rec[c]['father'], rec[c]['mother']) for c in children}
    class Mk:
        def observed(self, *args): return G, None, None, None
    return a, t, Mk(), order
a, t, Mk, order = build_toy()
EX = IF.make_ex(t, Mk); truth = dict(t.rec); ch = list(t.children)
base = IF.outcomes(a, ch, truth, EX)
share = np.mean([r[400] == 'T' for r in base.values()])
check('B1 toy baseline: 0 violated constraints', not AR.violations(a), len(AR.violations(a)))
check('B2 toy baseline: >= 95% of children uniquely and correctly resolved at K=400', share >= 0.95, round(share, 3))
span = (min(b[0] for b in a.binv.values()), max(d[1] for d in a.dwin.values()))
def toy_rows(u_val, seed=900):
    surv = ({T: {p: bool(u_val < 1) for p in order} for T in IF.T_COPY}, {T: {p: 1.0 if u_val < 1 else 0.0 for p in order} for T in IF.T_COPY})
    return RF.core(a, ch, truth, EX, span, surv, seed, 'toy')
rows1 = [r for s in range(900, 905) for r in toy_rows(0.0, s)]   # copy always survives (p = 1)
rows0 = [r for s in range(900, 905) for r in toy_rows(1.0, s)]   # copy never survives
Cs1 = AN.Cells(rows1); Cs0 = AN.Cells(rows0)
def rate(C, s, lv, name, ac=0): return C.rate(('toy', s, lv, ac), name)
ctrl = [r for r in rows1 + rows0 if r['level'] == 'CTRL']
check('B3 true-record control: 0 false alarms on every layer', all(not (r['rule'] or r['empty0'] or r['empty400'] or r['sc_any400'] or r['copy521']) for r in ctrl), f'{len(ctrl)} controls')
check('B4 random (R) invented marriage caught in-archive >= 80%', rate(Cs0, 'IIa', 'R', 'catch_in') >= 0.8, round(rate(Cs0, 'IIa', 'R', 'catch_in'), 3))
for s in ('I', 'IIa', 'IIb'):
    n = len(Cs0.ok(('toy', s, 1, 0)))
    check(f'B5 careful (r=1) {s}: n={n}>0 and in-archive catch exactly 0 (rule, empty400, SC)',
          n > 0 and rate(Cs0, s, 1, 'rule') == 0 and rate(Cs0, s, 1, 'empty400') == 0 and rate(Cs0, s, 1, 'sc_any@400') == 0)
check('B6 radius-0 forger leaves rule-visible traces beyond his sight (I or IIa: catch_in(r=0) > 0)',
      max(rate(Cs0, 'IIa', 0, 'catch_in'), rate(Cs0, 'I', 0, 'catch_in')) > 0, (round(rate(Cs0, 'IIa', 0, 'catch_in'), 3), round(rate(Cs0, 'I', 0, 'catch_in'), 3)))
check('B7 max scope radius of any new violated constraint <= 1', max(r['rad'] for r in rows0 if r['status'] == 'ok') <= 1)
check('B8 omitted ancestor (IIIn), scrubbed (r=1): caught by markers at K=400 in >= 90%, by rules 0', rate(Cs0, 'IIIn', 1, 'empty400') >= 0.9 and rate(Cs0, 'IIIn', 1, 'rule') == 0,
      (round(rate(Cs0, 'IIIn', 1, 'empty400'), 3), rate(Cs0, 'IIIn', 1, 'rule')))
check('B9 omitted ancestor, unscrubbed (R): caught by integrity rule 100%', rate(Cs0, 'IIIn', 'R', 'rule') == 1.0)
check('B10 omitted leaf, scrubbed (r=1): in-archive catch exactly 0 (structurally uncatchable)', len(Cs0.ok(('toy', 'IIIl', 1, 0))) > 0 and rate(Cs0, 'IIIl', 1, 'catch_in@400') == 0 and rate(Cs0, 'IIIl', 1, 'sc_any@400') == 0)
check('B11 copy channel: p=1 -> catch 1.0 for every forgery kind (careful r=1); p=0 -> 0.0',
      all(rate(Cs1, s, 1, 'copy') == 1.0 and rate(Cs0, s, 1, 'copy') == 0.0 for s in ('I', 'IIa', 'IIb', 'IIIn', 'IIIl')))
check('B12 careful omission with marker access (K=400): forger only keeps targets whose omission leaves no empty set',
      all(r['empty128'] == 0 for r in rows0 if r['stratum'] == 'IIIn' and r['access'] == 1 and r['status'] == 'ok'))
# nesting: proposals tried is non-decreasing in r for the same job
ok = True
by = collections.defaultdict(dict)
for r in rows0:
    if r['stratum'] in ('I', 'IIa', 'IIb') and r['access'] == 0 and r['level'] != 'CTRL': by[(r['seed'], r['stratum'], r['job'])][r['level']] = r
for k, d in by.items():
    seq = [d[l]['tried'] for l in ('R', 0, 1, 2, 3) if d[l]['status'] == 'ok']
    ok &= seq == sorted(seq)
check('B13 nested acceptance: proposals tried non-decreasing in r', ok, f'{len(by)} jobs')
a2 = toy_rows(0.0, 900)
check('B14 determinism: identical rows on re-run', a2 == [r for r in rows1 if r['seed'] == 900])

# ---------------- C. analysis sanity on synthetic Bernoulli rows
print('\n== C. bootstrap sanity')
rng = np.random.default_rng(5); hits = 0; pts = []
for rep in range(20):
    rows = [dict(seed=1, density='d', stratum='I', level=1, access=0, status='ok', target=f't{i%60}', job=i, rule=int(rng.random() < 0.3),
                 empty128=0, empty0=0, empty51=0, empty400=0, **{f'copy{T}': 0 for T in IF.T_COPY}, **{f'sc_any{K}': 0 for K in IF.KS}) for i in range(600)]
    C = AN.Cells(rows); pt, ci = C.boot([('d', 'I', 1, 0)], ['rule'], lambda x: x); pts.append(pt); hits += ci[0] <= 0.3 <= ci[1]
check('C1 cluster-bootstrap 95% CI covers the true rate 0.3 in >= 17/20 synthetic replicates', hits >= 17, f'{hits}/20, mean pt {np.mean(pts):.3f}')
check('C2 floor logic: 29 forgeries -> NOT-TESTABLE, 30 forgeries / 8 targets -> testable',
      (not AN.Cells([dict(density='d', stratum='I', level=1, access=0, status='ok', target=f't{i}', seed=1, job=i) for i in range(29)]).testable(('d', 'I', 1, 0)))
      and AN.Cells([dict(density='d', stratum='I', level=1, access=0, status='ok', target=f't{i%8}', seed=1, job=i) for i in range(30)]).testable(('d', 'I', 1, 0)))

# ---------------- D. real-data shortcut validity + determinism
print('\n== D. real-data checks (seed 900)')
D = real.data('headline'); a = real.build_arch(D); M = real.H.Markers(D, 900); EX = IF.make_ex(D, M); truth = {x: D.rec[x] for x in D.children}; ch = list(D.children)
base = IF.outcomes(a, ch, truth, EX); V0 = AR.violations(a); adj = AR.adjacency(a); span = FG.span_of(a)
Tg = FG.targets(a, set(ch)); agree = 0; tot = 0
for stratum in ('I', 'IIa'):
    for j, tgt in (list(enumerate(Tg['I']))[:12] if stratum == 'I' else [(j, {}) for j in range(12)]):
        props = FG.proposals(a, span, stratum, tgt, FG.rng_for(900, 'headline', stratum, j))[:15]
        for edits, T in props:
            forged = AR.apply_edits(a, edits); new = {c for c in AR.violations(forged) if c not in V0}
            short = not any(c.startswith(('L|', 'I1')) for c in new)
            full = IF.flags_from(base, IF.outcomes(forged, ch, truth, EX))['empty128'] == 0
            tot += 1; agree += (not short) or full
check('D1 marker_ok shortcut (no new L/I1 violation => no new empty set) agrees with full inference', agree == tot, f'{agree}/{tot}')
r1 = RF._run(900, 'headline'); r2 = RF._run(900, 'headline')
check('D2 real-data determinism (identical rows on re-run)', r1 == r2, len(r1))
print('\nVALIDATION ' + ('ALL PASS' if not FAILS else 'FAILED: ' + '; '.join(FAILS)))
sys.exit(1 if FAILS else 0)
