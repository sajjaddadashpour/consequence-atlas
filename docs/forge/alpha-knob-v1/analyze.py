import json, sys, numpy as np
C0 = 137.035999084; CP = C0*47/79
def load(f): return json.load(open(f))
def table(f):
    R = load(f); nd_ok = {'Ag': (9, 5), 'Au': (14, 6)}
    nr = {r['el']: r for r in R if not r['rel']}
    rows = []
    for r in R:
        n = nr[r['el']]
        ok = r['homo_is_s'] and (r['ex_nbeta_d'], r['ex_nbeta_s']) == nd_ok[r['el']]
        rows.append(dict(el=r['el'], c=r['c'], ainv=r['c'] if r['rel'] else float('inf'),
            rr=r['r_s']/n['r_s'], er=r['eps_s']/n['eps_s'], dgap=r['gap_orb_eV']-n['gap_orb_eV'],
            dsd=r['dE_sd_eV']-n['dE_sd_eV'], gap=r['gap_orb_eV'], sd=r['dE_sd_eV'], ok=ok))
    return rows
def report(f):
    rows = table(f); out = [f'### {f}', '', '| atom | 1/alpha (=c) | <r>ns rel/NR | eps_ns rel/NR | orb gap eps(ns)-eps(d) eV | Δgap vs NR eV | E(d9s2)-E(d10s1) eV | Δ(s→d) vs NR eV | state check |', '|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        cs = 'NR (c=1e6)' if not np.isfinite(r['ainv']) else f"{r['c']:.3f}"
        out.append(f"| {r['el']} | {cs} | {r['rr']:.4f} | {r['er']:.4f} | {r['gap']:.3f} | {r['dgap']:+.3f} | {r['sd']:.3f} | {r['dsd']:+.3f} | {'ok' if r['ok'] else 'STATE FLIPPED – excluded'} |")
    au = [r for r in rows if r['el']=='Au' and np.isfinite(r['ainv'])][0]
    ag = sorted([r for r in rows if r['el']=='Ag' and np.isfinite(r['ainv']) and r['ok']], key=lambda r: -r['c'])
    out += ['', '| observable (relativistic effect) | Au @ real α | Ag @ c\'=81.53 | Ag/Au | within ±20%? | c_match (Ag=Au) | α_match/α | P1 ±20% window on c |', '|---|---|---|---|---|---|---|---|']
    for key, name, f_ in [('rr', '<r> contraction 1-ratio', lambda v: 1-v), ('er', 'eps_ns stabilization ratio-1', lambda v: v-1), ('dgap', 'Δ orbital s-d gap (eV)', lambda v: v), ('dsd', 'Δ s→d excitation (eV)', lambda v: v)]:
        A = f_(au[key]); cs = np.array([r['c'] for r in ag]); vs = np.array([f_(r[key]) for r in ag])
        p = [r for r in ag if abs(r['c']-CP) < 1e-6]
        if not p: continue
        G = f_(p[0][key]); ratio = G/A
        # interpolate c where Ag value equals Au (monotone in c), in 1/c^2
        x = 1/cs**2; o = np.argsort(vs)
        cm = None
        if vs.min() <= A <= vs.max(): cm = 1/np.sqrt(np.interp(A, vs[o], x[o]))
        def cat(t):
            return 1/np.sqrt(np.interp(t, vs[o], x[o])) if vs.min() <= t <= vs.max() else float('nan')
        lo, hi = cat(0.8*A), cat(1.2*A)
        out.append(f"| {name} | {A:.4f} | {G:.4f} | {ratio:.3f} | {'PASS' if abs(ratio-1)<=0.2 else 'FAIL'} | {cm if cm is None else round(cm,2)} | {('%.3f'%(C0/cm)) if cm else '-'} | c∈[{min(lo,hi):.1f},{max(lo,hi):.1f}] |")
    return '\n'.join(out)
print('\n\n'.join(report(f) for f in sys.argv[1:]))
