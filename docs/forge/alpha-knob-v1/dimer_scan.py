"""Optional (c): M2 bond length, RKS-PBE0, sfX2C1e vs NR, dyall-v2z (uncontracted). Quadratic fit around minimum."""
import sys, json, numpy as np
from pyscf import gto, dft, lib
C0 = 137.035999084; ANG = 0.529177210903
def E(el, R, c, rel):
    lib.param.LIGHT_SPEED = c
    mol = gto.M(atom=f'{el} 0 0 0; {el} 0 0 {R}', basis='dyall-v2z', verbose=0, unit='Angstrom')
    mf = dft.RKS(mol, xc='PBE0')
    if rel: mf = mf.x2c1e()
    mf.conv_tol = 1e-9; mf.max_cycle = 200
    e = mf.kernel(); assert mf.converged; return e
def re(el, c, rel, R0):
    Rs = R0 + np.array([-0.08, -0.04, 0.0, 0.04, 0.08]); Es = [E(el, R, c, rel) for R in Rs]
    p = np.polyfit(Rs, Es, 2); r = -p[1]/(2*p[0])
    out = dict(el=el, c=c, rel=rel, Rs=Rs.tolist(), Es=Es, Re=float(r), in_window=bool(Rs[0] < r < Rs[-1]))
    print(json.dumps(out), flush=True); return out
jobs = [('Au', 1e6, False, 2.70), ('Au', C0, True, 2.52), ('Ag', 1e6, False, 2.58), ('Ag', C0, True, 2.54), ('Ag', C0*47/79, True, 2.50)]
res = [re(*j) for j in jobs]
json.dump(res, open('results_dimer_PBE0_v2z.json', 'w'), indent=1)
