"""alpha-knob atom scan. sfX2C1e vs NR UHF (and optional PBE0) on Ag/Au, scanning c = 1/alpha (a.u.)."""
import sys, json, numpy as np
from pyscf import gto, scf, dft, lib
from pyscf.dft import numint, gen_grid
BASIS = sys.argv[1] if len(sys.argv)>1 else 'dyall-v3z'
METHOD = sys.argv[2] if len(sys.argv)>2 else 'HF'
EV = 27.211386245988
C0 = 137.035999084

def build(el):
    return gto.M(atom=f'{el} 0 0 0', basis=BASIS, spin=1, verbose=0, symmetry=False)

def mkmf(mol, rel):
    mf = scf.UHF(mol) if METHOD=='HF' else dft.UKS(mol, xc='PBE0')
    if rel: mf = mf.x2c1e()     # scalar X2C (sfX2C1e)
    mf.conv_tol = 1e-9; mf.max_cycle = 300
    return mf

def mean_r(mol, c):
    g = gen_grid.Grids(mol); g.level = 5; g.build()
    ao = numint.eval_ao(mol, g.coords)
    phi = ao @ c
    r = np.linalg.norm(g.coords, axis=1)
    return float(np.sum(g.weights*phi**2*r)), float(np.sum(g.weights*phi**2))

def classify(mol, C, occ):
    """return indices of occupied orbitals by dominant angular momentum"""
    S = mol.intor('int1e_ovlp'); l = np.array([mol.bas_angular(mol.bas_atom(0) * 0 + i) for i in range(mol.nbas)])
    ao_l = np.concatenate([[mol.bas_angular(i)]*(2*mol.bas_angular(i)+1)*mol.bas_nctr(i) for i in range(mol.nbas)])
    SC = S @ C
    pop = {L: np.einsum('ui,ui->i', C[ao_l==L], SC[ao_l==L]) for L in range(5)}
    lab = np.array([max(range(5), key=lambda L: pop[L][i]) for i in range(C.shape[1])])
    return lab

def ground(el, c, rel):
    lib.param.LIGHT_SPEED = c
    mol = build(el); mf = mkmf(mol, rel); e = mf.kernel()
    assert mf.converged, f'{el} c={c} not converged'
    Ca, ea, occa = mf.mo_coeff[0], mf.mo_energy[0], mf.mo_occ[0]
    na = int(occa.sum()); lab = classify(mol, Ca, occa)
    occ_idx = np.arange(na)
    s_idx = [i for i in occ_idx if lab[i]==0]; d_idx = [i for i in occ_idx if lab[i]==2]
    vs = s_idx[-1]                          # valence (unpaired) ns, alpha spin
    dval = d_idx[-5:]                       # (n-1)d shell, alpha
    # sanity: occupied alpha HOMO should be the s orbital
    homo_is_s = (vs == na-1)
    rs, nrm = mean_r(mol, Ca[:, vs])
    return dict(E=e, eps_s=float(ea[vs]), eps_d=float(np.mean(ea[dval])), eps_d_spread=float(np.ptp(ea[dval])),
                r_s=rs, norm=nrm, homo_is_s=bool(homo_is_s), mf=mf, lab=lab)

def excited_d9s2(el, c, rel, g):
    """d9 s2 (2D) via MOM: move one beta electron from top (n-1)d into the ns beta orbital."""
    lib.param.LIGHT_SPEED = c
    mf0 = g['mf']; mol = mf0.mol
    Cb, eb, occb = mf0.mo_coeff[1], mf0.mo_energy[1], mf0.mo_occ[1].copy()
    labb = classify(mol, Cb, occb)
    nb = int(occb.sum())
    d_occ = [i for i in range(nb) if labb[i]==2][-1]
    s_virt = [i for i in range(nb, len(occb)) if labb[i]==0][0]
    occb[d_occ] = 0; occb[s_virt] = 1
    occ = np.array([mf0.mo_occ[0], occb])
    mf = mkmf(mol, rel)
    mf = scf.addons.mom_occ(mf, mf0.mo_coeff, occ)
    dm = mf.make_rdm1(mf0.mo_coeff, occ)
    e = mf.kernel(dm)
    conv = mf.converged
    # verify character: beta occupied s count and d count
    lb = classify(mol, mf.mo_coeff[1], mf.mo_occ[1])
    ob = mf.mo_occ[1] > 0.5
    return dict(E=e, conv=bool(conv), n_beta_d=int(np.sum(lb[ob]==2)), n_beta_s=int(np.sum(lb[ob]==0)))

def run(el, c, rel):
    g = ground(el, c, rel)
    x = excited_d9s2(el, c, rel, g)
    out = {k: v for k, v in g.items() if k not in ('mf', 'lab')}
    out.update(E_d9s2=x['E'], ex_conv=x['conv'], ex_nbeta_d=x['n_beta_d'], ex_nbeta_s=x['n_beta_s'],
               dE_sd_eV=(x['E']-g['E'])*EV, gap_orb_eV=(g['eps_s']-g['eps_d'])*EV)
    out.update(el=el, c=c, rel=rel, basis=BASIS, method=METHOD)
    print(json.dumps(out), flush=True)
    return out

if __name__ == '__main__':
    jobs = [('Au', 1e6, False), ('Au', C0, True), ('Ag', 1e6, False)]
    jobs += [('Ag', c, True) for c in [C0, 120, 110, 100, 90, C0*47/79, 75, 70, 65, 60]]
    if len(sys.argv) > 3: jobs = jobs[:int(sys.argv[3])]
    res = [run(*j) for j in jobs]
    json.dump(res, open(f'results_{BASIS}_{METHOD}.json', 'w'), indent=1)
