"""Recompute the numbers behind a few links, from constants the cards or their sources give.
Usage: python tools/recheck_links.py [scalings|nuclear|witness ...]"""
import itertools, math, sys
from fractions import Fraction as F

ALPHA, ME_MP, HARTREE = 1/137.035999, 1/1836.15267, 219474.63  # the last in cm^-1

def scalings():
    # x.chemistry.alpha-beta-scalings: H2 against NIST's 4401.213 and 60.853 cm^-1, then (Z alpha)^2
    k = ME_MP**0.25
    vib, rot = k**2*HARTREE, k**4*HARTREE
    za = {n: round((z*ALPHA)**2, 5) for n, z in dict(H=1, C=6, Fe=26, Au=79, Hg=80, Sg=106).items()}
    return dict(kappa=round(k, 4), vibration=round(vib), ratio_vib=round(4401.213/vib, 2), rotation=round(rot, 1),
                ratio_rot=round(60.853/rot, 2), za2=za, hg_speed=round(80*ALPHA, 2),
                hg_gamma=round(1/math.sqrt(1-(80*ALPHA)**2), 3))

def nuclear():
    # x.cross.layers-physics-thermodynamic-coupling: atomic masses in u
    h, n, u = 1.00782503, 1.00866492, 931.494102
    b = lambda z, a, m: round((z*h+(a-z)*n-m)*u/a, 4)
    return dict(four_h_to_he=f'{(4*h-4.00260325)/(4*h):.3%}', Fe56=b(26, 56, 55.93493633),
                Fe58=b(26, 58, 57.93327443), Ni62=b(28, 62, 61.92834537))

def witness():
    # x.biology.two-witness-dual-reporter: exact covariance over a small finite model, Z in {1, 2, 4}, noise +-1
    def cov(gx, gy):
        pts = [(gx*z+a, gy*z+b, z) for z, a, b in itertools.product((1, 2, 4), (-1, 1), (-1, 1))]
        m = lambda f: F(sum(f(p) for p in pts), len(pts))
        return m(lambda p: p[0]*p[1])-m(lambda p: p[0])*m(lambda p: p[1]), m(lambda p: p[2]**2)-m(lambda p: p[2])**2
    return {f'gains {a} and {b}': 'Cov %s, Var(Z) %s' % cov(a, b) for a, b in ((1, 1), (2, 3))}

if __name__ == '__main__':
    for name in sys.argv[1:] or ['scalings', 'nuclear', 'witness']:
        print(name, globals()[name]())
