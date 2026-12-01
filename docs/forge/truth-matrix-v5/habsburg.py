"""Arm H loader (LOCK A1). Historian's parent_links.csv used as-is."""
import csv
from collections import defaultdict
import engine as E

SRC = '/workspace/historian/habsburg-pedigree/parent_links.csv'
ROOT = 'charles_ii_spain'


def load(drop_medium=False, all72=False):
    rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
    rows = [r for r in rows if r['source'].strip() and r['confidence'].strip()]
    if drop_medium:
        rows = [r for r in rows if r['confidence'] != 'medium']
    par = defaultdict(dict)
    for r in rows:
        par[r['child_id']][r['parent_role']] = r['parent_id']
    if all72:
        S = sorted({r['child_id'] for r in rows} | {r['parent_id'] for r in rows})
    else:
        S = set(); st = [ROOT]
        while st:
            v = st.pop()
            if v in S: continue
            S.add(v); st += list(par.get(v, {}).values())
        S = sorted(S)
    kids = defaultdict(list)
    for c in S:
        for p in par.get(c, {}).values():
            kids[p].append(c)
    memo = {}
    def age(v):
        if v not in memo:
            ks = [k for k in kids[v] if k in set(S)]
            memo[v] = 0 if not ks else 1 + max(age(k) for k in ks)
        return memo[v]
    ids = list(S); ages = [age(v) for v in ids]
    anon = []
    for c in S:
        d = par.get(c, {})
        if len(d) == 1:
            ids.append('anon_' + c); ages.append(age(c) + 1); anon.append('anon_' + c)
    idx = {v: k for k, v in enumerate(ids)}
    n = len(ids)
    p = [None] * n
    for c in S:
        d = par.get(c, {})
        if len(d) == 2:
            p[idx[c]] = (idx[d['father']], idx[d['mother']])
        elif len(d) == 1:
            p[idx[c]] = (idx[list(d.values())[0]], idx['anon_' + c])
    cand = [None if p[x] is None else sorted(v for v in range(n) if ages[v] > ages[x]) for x in range(n)]
    living = [ids[v] == ROOT for v in range(n)]
    info = dict(ids=ids, anon=[idx[a] for a in anon], n_links_used=sum(len(par.get(c, {})) for c in S),
                n_real=len(S), n_anon=len(anon))
    return n, ages, p, cand, living, info


def make_H(rho, q, seed, drop_medium=False):
    n, ages, p, cand, living, info = load(drop_medium)
    inst = E.Inst(n, ages, p, cand, E.L_SEG, living)
    E.add_genomes(inst, rho, q, [seed, 0, 0])
    for a in info['anon']:
        inst.missing[a] = [True] * inst.L
    return inst, info


if __name__ == '__main__':
    for dm in (False, True):
        n, ages, p, cand, living, info = load(dm)
        inst = E.Inst(n, ages, p, cand, E.L_SEG, living)
        phi = E.kinship(inst)
        r = info['ids'].index(ROOT)
        st = E.structure(inst)
        print('drop_medium' if dm else 'H (all links)', dict(n=n, real=info['n_real'], anon=info['n_anon'],
              links_used=info['n_links_used'], F_charles=round(E.F_of(inst, phi, r), 6), tw=st['tw'],
              cycle_rank=st['cycle_rank'], max_age=max(ages), children=len(inst.children),
              mean_cand=sum(len(c) for c in cand if c) / len(inst.children)))
    n, ages, p, cand, living, info = load(False, all72=True)
    inst = E.Inst(n, ages, p, cand, E.L_SEG, living)
    print('all 72 persons (reference): tw =', E.structure(inst)['tw'], 'n =', n)
