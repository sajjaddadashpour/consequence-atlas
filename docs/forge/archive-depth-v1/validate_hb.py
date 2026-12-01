"""Arm HB validation (LOCK §8 V7 + V3/V4 on HB), seeds >= 100 only."""
import json, csv, time
import numpy as np
import armhb as H
R = []
def rep(name, ok, det): R.append(dict(name=name, ok=bool(ok), detail=det)); print(('PASS ' if ok else 'FAIL ') + name + ': ' + json.dumps(det, default=str)[:400], flush=True)
D = H.Data()
rep('hashes frozen (incl. life_days.csv, married_off script)', H.check_hashes(), H.FROZEN)
F = D.F('charles_ii_spain'); rep('V7a F(Charles II) = 0.236597 +- 1e-4', abs(F - 0.236597) <= 1e-4, round(F, 6))
rows = {r['child_id']: r for r in csv.DictReader(open(H.HD + 'constraints_diagnostic.csv'))}
bad = [(x, D.compat(x), (rows[x]['n_life'], rows[x]['n_marriage'], rows[x]['n_both'])) for x in D.children
       if D.compat(x) != (int(rows[x]['n_life']), int(rows[x]['n_marriage']), int(rows[x]['n_both']))]
rep('V7b compat mode reproduces n_life/n_marriage/n_both for 46 children', not bad and len(D.children) == 46, dict(mismatches=bad))
moff = H.load_married_off(); Dm = H.Data()
mr = {r['child_id']: r for r in csv.DictReader(open(H.HD + 'constraints_married_off.csv'))}
# married-off import reproduces his n_marriage (all rows)
bad2 = []
for x in D.children:
    U = [(f, m) for f in D.men if f != x for m in D.women if m != x]
    kept, _, _ = moff.marriage_off_candidates(x, D.year(x, 'birth_year'), moff.all_flagged_marriages(D.marr, None), 1, U)
    if len(kept) != int(mr[x]['n_marriage']): bad2.append((x, len(kept), mr[x]['n_marriage']))
rep('V7c imported married-off rule reproduces his n_marriage', not bad2, bad2)
viol = []; mono = []; mwon = []; t0 = time.time()
for seed in (100, 101, 102):
    M = H.Markers(D, seed)
    for name, cfg in H.configs().items():
        if cfg['nu'] or cfg['eps']: continue
        r = H.evaluate(D, M, cfg)
        if cfg['mode'].startswith('on'):  # MW = on is the ASSUMED closed-world switch: true-pair cuts are its known cost, reported, not a bug
            mwon.append((seed, name, sorted(c['child'] for c in r['per_child'] if not c['true_in']))); continue
        if any(r['UBW']) or any(r['EMPTY']) or any(r['conflict']): viol.append((seed, name, 'UBW/EMPTY/conflict'))
        if any(not c['true_in'] for c in r['per_child']): viol.append((seed, name, 'true pair cut by records', [c['child'] for c in r['per_child'] if not c['true_in']]))
        if cfg['mode'] in ('off', 'moff_all', 'moff_yes') and any(np.diff(r['UT']) < 0): mono.append((seed, name))
rep('V4-HB soundness at eps=nu=0, monotone modes (MW off, married-off) (no UBW/EMPTY/conflict, true pair never cut)', not viol, viol)
rep('MW=on (descriptive) true pairs cut by the closed-world switch', True, mwon[:2])
rep('V3-HB monotone UT in nested k (monotone modes)', not mono, mono)
rep('HB timing per seed (all configs), s', True, round((time.time() - t0) / 3, 1))
json.dump(R, open('validation_HB.json', 'w'), indent=1)
