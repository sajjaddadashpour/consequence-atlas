"""v5 validation (LOCK §6). Run after LOCK ee62729, before the scored grid."""
import sys, json, itertools
import numpy as np
import engine as E
sys.path.insert(0, '/workspace/physics/pnp/truth-matrix-v4')
import loops as v4
import edge3 as v3

out = dict(V1=[], V2=[], V3_viol=0, V4=[], V5=[], kin={})
ok = True

def check_inst(inst, tag):
    global ok
    muts = E.observed_muts(inst)
    ex = E.exact(inst, muts)
    br = E.brute_count(inst, muts)
    truth_ok = br >= 1
    rec = dict(tag=tag, exact=ex['count'], brute=min(br, 2), brute_raw=br, truth_consistent=truth_ok)
    if ex['count'] != min(br, 2) or not truth_ok:
        ok = False; rec['FAIL'] = True
    if ex['count'] == 1:
        d = E.dstar(inst, ex['cnf'])
        rec['dstar_solved'] = d['solved']
        if d['removed_true']:
            out['V3_viol'] += 1; ok = False
    else:
        d = E.dstar(inst, ex['cnf'])
        if d['removed_true']:
            out['V3_viol'] += 1; ok = False
    return rec, ex

# V1 synthetic N=3 G=2 L=2 D=1
for rho in (1.0, 2.0):
    for q in (0.0, 0.25, 0.5):
        for seed in range(5):
            age, par, cand, living = E.synth_pedigree(3, 1, seed, G=2)
            inst = E.Inst(9, age, par, cand, 2, living)
            E.add_genomes(inst, rho, q, [seed, 3, 1])
            rec, ex = check_inst(inst, f'syn rho={rho} q={q} s={seed}')
            out['V1'].append(rec)
            if q == 0.0 and ex['count'] == 1:
                out['V4'].append(dict(tag='V1q0 ' + rec['tag'], solved=rec['dstar_solved']))
            g = E.moral_graph(inst)
            out['V5'].append(dict(tag=rec['tag'], minfill=E.minfill_tw(g), exact=E.exact_tw(g)))

# V1 hand DAG
def hand(rho, q, seed):
    age = [4, 4, 3, 3, 2, 1, 0]
    par = [None, None, None, (0, 1), (2, 3), (1, 4), (2, 5)]
    cand = [None if par[x] is None else sorted(v for v in range(7) if age[v] > age[x]) for x in range(7)]
    inst = E.Inst(7, age, par, cand, 2, [a == 0 for a in age])
    return E.add_genomes(inst, rho, q, [seed, 0, 0])
for q in (0.0, 0.5):
    for seed in range(5):
        rec, ex = check_inst(hand(1.0, q, seed), f'dag q={q} s={seed}')
        out['V1'].append(rec)
        if q == 0.0 and ex['count'] == 1:
            out['V4'].append(dict(tag='V1q0 ' + rec['tag'], solved=rec['dstar_solved']))

# V2 fidelity vs v4 encoder
for lam in (0.0, 1.0):
    for seed in range(5):
        i4 = v4.simulate(4, 4, 16, 1.0, lam, seed, q=0.25)
        b4 = v4.observed_muts(i4)
        r4 = v4.exact_B(i4, b4, count_cap=2)
        inst = E.from_generational(4, 4, 16, i4['parent'], i4['route'], i4['origins'], i4['missing'])
        m5 = E.observed_muts(inst)
        r5 = E.exact(inst, m5)
        d = E.dstar(inst, r5['cnf'])
        if d['removed_true']:
            out['V3_viol'] += 1; ok = False
        rec = dict(lam=lam, seed=seed, v4=min(r4['count'], 2), v5=r5['count'], n_muts_v4=len(b4), n_muts_v5=len(m5),
                   dstar_solved=d['solved'] if r5['count'] == 1 else None)
        if rec['v4'] != rec['v5'] or len(b4) != len(m5):
            ok = False; rec['FAIL'] = True
        out['V2'].append(rec)

# V4 v3-style easy cases
for N in (4, 6):
    for rho in (1.0, 2.0, 4.0):
        for seed in range(10):
            i3 = v3.simulate(N, 3, 8, rho, seed)
            inst = E.from_generational(N, 3, 8, i3['parent'], i3['route'], i3['origins'], None)
            m = E.observed_muts(inst)
            r = E.exact(inst, m)
            d = E.dstar(inst, r['cnf'])
            if d['removed_true']:
                out['V3_viol'] += 1; ok = False
            if r['count'] == 1:
                out['V4'].append(dict(tag=f'v3 N={N} rho={rho} s={seed}', solved=d['solved']))
v4fail = [r for r in out['V4'] if not r['solved']]
if v4fail: ok = False

# V5 random graphs
rng = np.random.default_rng(99)
for k in range(20):
    n = int(rng.integers(5, 13))
    g = {v: set() for v in range(n)}
    for a in range(n):
        for b in range(a + 1, n):
            if rng.random() < 0.35:
                g[a].add(b); g[b].add(a)
    out['V5'].append(dict(tag=f'rand{k} n={n}', minfill=E.minfill_tw(g), exact=E.exact_tw(g)))
v5bad = [r for r in out['V5'] if r['minfill'] < r['exact']]
if v5bad: ok = False

# kinship checks
def kin_case(pars, ages, x):
    n = len(ages)
    inst = E.Inst(n, ages, pars, [None] * n, 1, [False] * n)
    return E.F_of(inst, E.kinship(inst), x)
# full sibs 2,3 of founders 0,1 -> child 4
out['kin']['full_sib'] = kin_case([None, None, (0, 1), (0, 1), (2, 3)], [2, 2, 1, 1, 0], 4)
# first cousins: grandparents 0,1; kids 2,3; spouses 4,5 founders; 6=(2,4), 7=(3,5); child 8=(6,7)
out['kin']['first_cousin'] = kin_case([None, None, (0, 1), (0, 1), None, None, (2, 4), (3, 5), (6, 7)],
                                      [3, 3, 2, 2, 2, 2, 1, 1, 0], 8)
if abs(out['kin']['full_sib'] - 0.25) > 1e-12 or abs(out['kin']['first_cousin'] - 0.0625) > 1e-12:
    ok = False

out['PASS'] = ok
summ = dict(PASS=ok,
            V1=f"{sum(1 for r in out['V1'] if not r.get('FAIL'))}/{len(out['V1'])} match; unique={sum(1 for r in out['V1'] if r['exact']==1)}",
            V2=f"{sum(1 for r in out['V2'] if not r.get('FAIL'))}/{len(out['V2'])} match v4 encoder",
            V3_violations=out['V3_viol'],
            V4=f"D* solved {sum(r['solved'] for r in out['V4'])}/{len(out['V4'])} unique complete-record cases",
            V5=f"minfill>=exact on {len(out['V5'])-len(v5bad)}/{len(out['V5'])}; equal on {sum(1 for r in out['V5'] if r['minfill']==r['exact'])}",
            kin=out['kin'])
print(json.dumps(summ, indent=1))
json.dump(out, open('validation.json', 'w'), indent=1)
