"""archive-depth v1 analysis (LOCK §5-§6, A2, A3). Per-seed medians [IQR] (numpy linear percentiles, R9)."""
import json, math, sys
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr
import decay as DC
OUT = []; IQR_BAD = []
def pr(*a):
    s = ' '.join(str(x) for x in a); OUT.append(s); print(s)
def mi(vals, name=''):
    v = np.asarray([x for x in vals if x is not None and not (isinstance(x, float) and math.isnan(x))], float)
    if len(v) == 0: return None
    q1, md, q3 = np.percentile(v, [25, 50, 75])
    if not (q1 - 1e-12 <= md <= q3 + 1e-12): IQR_BAD.append(name)
    return (float(md), float(q1), float(q3), len(v))
def f(m, d=3):
    if m is None: return 'n/a'
    fm = lambda x: ('%.*f' % (d, x)) if abs(x) < 1e6 else '%g' % x
    return f'{fm(m[0])} [{fm(m[1])}, {fm(m[2])}] (n={m[3]})'
V = {}

# ================= Arm K =================
K = [json.loads(l) for l in open('results_K.jsonl')]
Kerr = [r['seed'] for r in K if 'error' in r]; K = sorted([r for r in K if 'error' not in r], key=lambda r: r['seed'])
pr(f'# Arm K: seeds {[r["seed"] for r in K]} (errors {Kerr}); capped configs: {[(r["seed"], r["capped"]) for r in K if r["capped"]]}')
# benchmark code check
kb = mi([r['k_bench'] for r in K], 'k_bench'); k24 = mi([r['configs']['A1a_live'][24]['k95'] for r in K], 'k95_d24')
V['bench'] = dict(k_bench=kb, k95_d24=k24, ok=abs(k24[0] - kb[0]) <= 5)
pr(f'Code check (DERIVED benchmark): median k_bench {f(kb,1)}; depth-24 live k95 {f(k24,1)}; |diff| = {abs(k24[0]-kb[0]):.1f} -> {"PASS" if V["bench"]["ok"] else "FAIL"} (tolerance ±5)')
# A1a
d24 = mi([r['configs']['A1a_live'][24]['k51']['UT'] for r in K], 'A1a_d24')
rows = []; worst = 0
for d in range(25):
    m = mi([r['configs']['A1a_live'][d]['k51']['UT'] for r in K], f'A1a_{d}'); rows.append((d, m)); worst = max(worst, abs(m[0] - d24[0]))
V['A1a'] = dict(d24=d24, maxdiff=worst, verdict='KILLED' if worst > 0.05 else 'SURVIVED')
pr(f'\n## A1a (live archive, k=51 nuclear SNPs, no decay): child UT share by depth, per-seed median [IQR]')
pr('| depth | UT(k=51) | live k95 |'); pr('|---|---|---|')
for d, m in rows: pr(f'| {d} | {f(m)} | {f(mi([r["configs"]["A1a_live"][d]["k95"] for r in K], "k95live"+str(d)),1)} |')
pr(f'max |median(g) - median(24)| = {worst:.3f} -> A1a {V["A1a"]["verdict"]}')
# A1b
def a1b(cfgname, ref):
    sl, r2, npts = [], [], []
    for r in K:
        pts = [(row['d'], math.log2(row['k95'])) for row in r['configs'][cfgname] if row['k95'] is not None and row['k95'] > 0]
        npts.append(len(pts))
        if len(pts) < 6: sl.append(None); r2.append(None); continue
        x = np.array([p[0] for p in pts], float); y = np.array([p[1] for p in pts])
        b, a = np.polyfit(x, y, 1); yh = a + b * x; R2 = 1 - ((y - yh) ** 2).sum() / ((y - y.mean()) ** 2).sum()
        sl.append(b); r2.append(R2)
    ms, mr = mi(sl, cfgname + 'slope'), mi(r2, cfgname + 'R2')
    if ms is None: return dict(verdict='NOT-TESTABLE', npts=npts)
    kill = not (0.5 * ref <= ms[0] <= 2 * ref) or mr[0] < 0.90
    return dict(slope=ms, R2=mr, npts=mi(npts, 'npts'), ref=ref, verdict='KILLED' if kill else 'SURVIVED')
V['A1b'] = a1b('A1b_nuc', 0.192); V['A1b_521'] = a1b('A1b_mt521', 0.096)
pr('\n## A1b (decaying archive, nuclear 260.5 y): OLS of log2 k95(g) on g, per seed')
pr('| depth | k95 nuclear decay (median [IQR]) | k95 at 521 y |'); pr('|---|---|---|')
for d in range(25):
    pr(f'| {d} | {f(mi([r["configs"]["A1b_nuc"][d]["k95"] for r in K], "x"),1)} | {f(mi([r["configs"]["A1b_mt521"][d]["k95"] for r in K], "x"),1)} |')
pr(f'260.5 y: slope {f(V["A1b"].get("slope"))} vs DERIVED 0.192 band [0.096, 0.384]; R² {f(V["A1b"].get("R2"))}; points {f(V["A1b"].get("npts"),1)} -> A1b {V["A1b"]["verdict"]}')
pr(f'521 y sensitivity: slope {f(V["A1b_521"].get("slope"))} vs 0.096; R² {f(V["A1b_521"].get("R2"))} -> {V["A1b_521"]["verdict"]} (descriptive)')
# P5
def pooled(cfg, key, k='k51'):
    return [float(np.mean([row[k][key] for row in r['configs'][cfg]])) for r in K]
u0 = mi(pooled('P5_eps0.0', 'UBW'), 'P5e0'); u5 = mi(pooled('P5_eps0.05', 'UBW'), 'P5e5')
anyubw0 = max(pooled('P5_eps0.0', 'UBW'))
V['P5'] = dict(ubw_eps0=u0, ubw_eps005=u5, any_eps0=anyubw0, verdict='KILLED' if (u5[0] <= u0[0] or anyubw0 > 0) else 'SURVIVED')
pr('\n## P5 (Arm K, DNA-only nuclear, k = 51, pooled depths 0-24): UBW share')
for e in ('0.0', '0.001', '0.01', '0.05'):
    pr(f'eps={e}: UBW {f(mi(pooled("P5_eps"+e, "UBW"), "p5"), 4)}; UT {f(mi(pooled("P5_eps"+e, "UT"), "p5"), 4)}; EMPTY {f(mi(pooled("P5_eps"+e, "EMPTY"), "p5"), 4)}')
pr(f'max UBW at eps=0 over seeds = {anyubw0} -> P5 {V["P5"]["verdict"]}')
# K descriptive
pr('\n## Arm K configurations, child outcome shares at k = 51 (per-seed medians), depths 0 / 8 / 16 / 24 and pooled')
pr('| config | UT d0 | UT d8 | UT d16 | UT d24 | pooled UT | pooled UBW | pooled EMPTY | conflicts/seed (pooled) |'); pr('|---|---|---|---|---|---|---|---|---|')
for c in K[0]['configs']:
    if 'k51' not in K[0]['configs'][c][0]: 
        pr(f'| {c} | ' + ' | '.join(f(mi([r['configs'][c][d]['k0']['UT'] for r in K], 'x'), 3) for d in (0, 8, 16, 24)) + ' | (no SNPs) | | | |'); continue
    pr(f'| {c} | ' + ' | '.join(f(mi([r['configs'][c][d]['k51']['UT'] for r in K], 'x'), 3).split(' (')[0] for d in (0, 8, 16, 24)) +
       f' | {f(mi(pooled(c, "UT"), "x"), 3).split(" (")[0]} | {f(mi(pooled(c, "UBW"), "x"), 4).split(" (")[0]} | {f(mi(pooled(c, "EMPTY"), "x"), 4).split(" (")[0]} | '
       f'{f(mi([sum(row["n_conflict"] for row in r["configs"][c]) for r in K], "x"), 1).split(" (")[0]} |')
# ================= Arm C / P4 =================
c14 = mi([r['armC']['c14_w100'][21] for r in K], 'c14'); w2k = mi([r['armC']['written2000'][21] for r in K], 'w2k')
kill4 = c14[0] >= 0.81 or (w2k[0] > 0.10 and c14[0] >= 0.5 * w2k[0])
V['P4'] = dict(c14=c14, w2000=w2k, verdict='KILLED' if kill4 else 'SURVIVED')
pr('\n## Arm C / P4 (candidates: both bands g+1, g+2; 86 per slot)')
for k in ('c14_w50', 'c14_w100', 'c14_w200', 'written2000'):
    pr(f'{k}: UT at g = 0 / 10 / 21 / 23: ' + ' / '.join(f(mi([r["armC"][k][d] for r in K], "c"), 3) for d in (0, 10, 21, 23)))
pr(f'P4: C14 (w = 100) UT at g = 21 {f(c14)}; written-2000 {f(w2k)} -> P4 {V["P4"]["verdict"]}')

# ================= Arm HB =================
import armhb as AH
HB = [json.loads(l) for l in open('results_HB.jsonl')]
HBerr = [r['seed'] for r in HB if 'error' in r]; HB = sorted([r for r in HB if 'error' not in r], key=lambda r: r['seed'])
pr(f'\n# Arm HB: seeds {[r["seed"] for r in HB]} (errors {HBerr}); capped {[(r["seed"], r["capped"]) for r in HB if r["capped"]]}')
INF = AH.KMAX + 1
def kt(r, c): v = r['configs'][c]['k_tree']; return INF if v is None else v
h0 = HB[0]['configs']['headline']
npairs = [c['n_pairs'] for c in h0['per_child']]
pr(f'Headline candidate pairs after S1 (life windows, day-level father rule): median {np.median(npairs):g}, min {min(npairs)}, max {max(npairs)} '
   f'(Historian life-window diagnostic: 252); Charles II {[c["n_pairs"] for c in h0["per_child"] if c["child"]=="charles_ii_spain"][0]}')
dc = sum(c['day_child'] for c in h0['per_child']); ndp = sum(c['n_day_pairs'] for c in h0['per_child']); nfb = sum(c['n_fallback_pairs'] for c in h0['per_child'])
pr(f'Calendar/day rule (A3(g)): children with a day-level "ok" birth {dc}/46 (the other {46-dc} fall back entirely); (child, candidate father) pairs tested at day level {ndp}, fallback {nfb}')
yr = HB[0]['configs']['year_rule']; diffP = sum(a['n_pairs'] != b['n_pairs'] for a, b in zip(h0['per_child'], yr['per_child']))
pr(f'Children whose S1 set differs between day rule and 1-year rule: {diffP}')
pr(f'Fano floor F = {h0["F_bits"]:.1f} bits (46 children, DERIVED); S1 separation {h0["S1_bits"]:.1f} bits')
A2a = mi([kt(r, 'headline') for r in HB], 'A2a'); A2b = mi([INF if r['configs']['headline']['k95_link'] is None else r['configs']['headline']['k95_link'] for r in HB], 'A2b')
spB1 = mi([r['configs']['headline']['spearman_B1'] for r in HB], 'B1sp')
V['A2a'] = dict(k_tree=A2a, verdict='KILLED' if A2a[0] > 200 else 'SURVIVED')
V['A2b'] = dict(k95=A2b, verdict='KILLED' if A2b[0] <= 51 else 'SURVIVED')
V['B1'] = dict(k95=A2b, spearman=spB1, verdict='KILLED' if (A2b[0] < 62 or spB1[0] <= 0) else 'SURVIVED')
pr('\n## A2a / A2b / B1 (headline: yes-only, MW = off = no marriage channel, life windows + SNPs, s = 1, nu = eps = 0)')
pr(f'A2a k_tree (grid; >400 coded 401): {f(A2a,1)} -> A2a {V["A2a"]["verdict"]}; b* raw genotype bits = k_tree x 72 x log2 3 = {A2a[0]*72*math.log2(3):.0f}')
pr(f'A2b markers-only per-link k95 (92 links): {f(A2b,1)} vs 51 -> A2b {V["A2b"]["verdict"]}')
pr(f'B1 (CONFOUNDED BY CANDIDATE-SET SIZE): k95 {f(A2b,1)} vs bar 62; Spearman(k_link, mean kinship true parent-false candidates) {f(spB1)} -> B1 {V["B1"]["verdict"]}')
# B1'
def b1p(cfg, rates):
    kids = [c['child'] for c in HB[0]['configs'][cfg]['per_child']]
    kc = np.array([[c['k_child'] for c in r['configs'][cfg]['per_child']] for r in HB], float)  # seeds x kids
    base = HB[0]['configs'][cfg]['per_child']
    k0 = np.array([AH.k0_pairs(c['n_ww'], c['n_hr'], rates) for c in base], float)
    kin = np.array([c['kin'] for c in base], float)
    k95 = np.percentile(kc, 95, axis=0); exc = k95 - k0
    ok = ~np.isnan(kin)
    sps = [spearmanr((kc[s] - k0)[ok], kin[ok]).correlation for s in range(len(HB))]
    me = mi(exc, cfg + 'exc'); ms = mi(sps, cfg + 'sp')
    return dict(excess=me, spearman=ms, k0=mi(k0, 'k0'), k95=mi(k95, 'k95c'), n_capped=int((kc > AH.KMAX).sum()),
                sp_F=float(spearmanr(exc[ok], np.array([c['F'] for c in base])[ok]).correlation),
                verdict='KILLED' if (me[0] <= 0 or ms[0] <= 0) else 'SURVIVED', table=list(zip(kids, k0.tolist(), k95.tolist(), exc.tolist(), kin.tolist())))
V["B1'"] = b1p('headline_trio', AH.E_TRIO); V["B1'_pp"] = b1p('headline', AH.E_PP); V["B1'_moff"] = b1p('moff_all_trio', AH.E_TRIO)
for key, lab in (("B1'", 'trio rule, rates 0.28125/0.1875 (scored)'), ("B1'_pp", 'per-parent rule, rates 0.21875/0.125 (sensitivity)'), ("B1'_moff", "married-off sensitivity row, trio (post-lock, descriptive)")):
    b = V[key]
    pr(f"B1' [{lab}]: k0 per child {f(b['k0'],1)}; k95 per child {f(b['k95'],1)}; excess (median over children) {f(b['excess'],1)}; "
       f"per-seed Spearman(k_child - k0, kin) {f(b['spearman'])}; Spearman(excess, child F) {b['sp_F']:.3f}; k_child > 400 cells {b['n_capped']} -> {b['verdict']}")
pr("\nB1' per child (trio, scored): child | n_pairs | k0 | k95 | excess | kin")
for (kid, k0v, k95v, ex, kn), c in zip(V["B1'"]['table'], HB[0]['configs']['headline_trio']['per_child']):
    pr(f'  {kid} | {c["n_pairs"]} | {k0v:.0f} | {k95v:.1f} | {ex:.1f} | {kn:.4f}')
# sensitivity table
pr('\n## Arm HB configurations (per-seed medians [IQR]); k_tree >400 coded 401')
pr('| config | k_tree | k95 per link | UT@51 | UT@400 | UBW@400 | EMPTY@400 | conflicts@400 | S2 bits |'); pr('|---|---|---|---|---|---|---|---|---|')
ix51 = AH.KGRID.index(51); ix400 = AH.KGRID.index(400)
for c in HB[0]['configs']:
    g = lambda key, i: mi([r['configs'][c][key][i] for r in HB], c + key)
    pr(f'| {c} | {f(mi([kt(r, c) for r in HB], c),1).split(" (")[0]} | {f(mi([INF if r["configs"][c]["k95_link"] is None else r["configs"][c]["k95_link"] for r in HB], c),1).split(" (")[0]} | '
       f'{f(g("UT", ix51),1).split(" (")[0]} | {f(g("UT", ix400),1).split(" (")[0]} | {f(g("UBW", ix400),1).split(" (")[0]} | {f(g("EMPTY", ix400),1).split(" (")[0]} | '
       f'{f(g("conflict", ix400),1).split(" (")[0]} | {HB[0]["configs"][c]["S2_bits"]:.1f} |')
dk = mi([kt(r, 'on_yes') - kt(r, 'on_yp') for r in HB], 'dk')
pr(f'Delta k_tree (yes-only - yes+partial, MW = on) {f(dk,1)}; R3 bits gap at S2 = {HB[0]["configs"]["on_yp"]["S2_bits"] - HB[0]["configs"]["on_yes"]["S2_bits"]:.1f} bits')
pr(f'Married-off sensitivity (post-lock, A3(h)): k_tree {f(mi([kt(r,"moff_all") for r in HB],"m"),1)} vs headline {f(A2a,1)}; median pairs {np.median([c["n_pairs"] for c in HB[0]["configs"]["moff_all"]["per_child"]]):g}')

json.dump(V, open('verdicts.json', 'w'), indent=1, default=str)
pr('\nIQR check: ' + ('ALL medians inside IQR' if not IQR_BAD else f'VIOLATIONS {IQR_BAD}'))
open('analysis_output.md', 'w').write('\n'.join(OUT) + '\n')
