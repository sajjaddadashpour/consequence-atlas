"""Recompute the numbers behind a few links, from constants the cards or their sources give.
Usage: python tools/recheck_links.py [scalings|nuclear|witness|tradeoff|marks|copies|persister|flavor|weakcharge|diffusion ...]"""
import itertools, math, random, sys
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

def tradeoff(n=16, v=1/3):
    # x.mathematics.two-witness-variance-heat-tradeoff: the card's formula, at the rates in docs/prr5/evidence/witness.csv
    var = lambda b, c, f=1: (1+v/n)*(2*v*v+v*(f/b+f/c)+f*f/(b*c))
    grid = [i/100 for i in range(1, 450)]
    return dict(uneven_over_even=round(var(.5, 4)/var(2.25, 2.25), 2), bursts_19=round(var(.5, 4, 19)/var(.5, 4)),
                best_b_of_4_5=min(grid, key=lambda b: var(b, 4.5-b)),
                split={f'{r}:1': round(var(4.5*r/(r+1), 4.5/(r+1))/var(2.25, 2.25), 2) for r in (2, 4, 8, 19)},
                bursts_19_by_rate={t: round(var(t/2, t/2, 19)/var(t/2, t/2)) for t in (1, 4, 10)})

def marks():
    # x.mathematics.single-mark-reversibility-and-det-noise: the three statements, in exact fractions
    P = [[F(1, 2), F(1, 3), F(1, 6), F(0)], [F(1, 5), F(1, 5), F(1, 5), F(2, 5)], [F(0), F(1, 4), F(1, 4), F(1, 2)], [F(3, 4), F(0), F(1, 8), F(1, 8)]]
    # stationary law by the matrix-tree formula
    def tree(r):
        out = F(0)
        for t in itertools.product(range(4), repeat=4):
            if t[r] != r or any(t[i] == i for i in range(4) if i != r): continue
            ok = True
            for i in range(4):
                j, k = i, 0
                while j != r and k < 5: j, k = t[j], k+1
                ok &= j == r
            if ok: out += math.prod((P[i][t[i]] for i in range(4) if i != r), start=F(1))
        return out
    w = [tree(r) for r in range(4)]; pi = [x/sum(w) for x in w]
    def film(bits):
        a = [pi[i] if (i == 0) == bool(bits[0]) else F(0) for i in range(4)]
        for b in bits[1:]: a = [sum(a[i]*P[i][j] for i in range(4)) if (j == 0) == bool(b) else F(0) for j in range(4)]
        return sum(a)
    films = all(film(b) == film(b[::-1]) for b in itertools.product((0, 1), repeat=7))
    C = [[F(9, 10), F(1, 20), F(1, 20)], [F(1, 10), F(7, 10), F(1, 5)], [F(1, 4), F(1, 8), F(5, 8)]]
    det = sum(C[0][i]*(C[1][(i+1) % 3]*C[2][(i+2) % 3]-C[1][(i+2) % 3]*C[2][(i+1) % 3]) for i in range(3))
    path = [0, 1, 2, 0, 1, 0, 1, 2, 2, 0, 2, 0, 1, 2, 0]   # closed walk
    sgn = lambda i, j: {1: 1, 2: -1}.get((j-i) % 3, 0)
    W = sum(sgn(a, b) for a, b in zip(path, path[1:]))
    R = sum(C[a][i]*C[b][j]*sgn(i, j) for a, b in zip(path, path[1:]) for i in range(3) for j in range(3))
    # uniform independent frames; second indicator read one frame late, so the reverse term needs two states at once
    shift = sum(F(1, 27)*((x[0] == 0 and x[2] == 1)-(x[1] == 1 and x[1] == 0)) for x in itertools.product(range(3), repeat=3))
    return dict(films_reversible=films, reported_equals_det_times_original=R == det*W, shifted_noise=str(shift))

def copies():
    # x.philosophy.independent-witnesses: Bayes factor of "both say yes"; each witness is right 4 times in 5
    p = F(4, 5); q = 1-p
    return dict(one=str(p/q), independent=str(p*p/(q*q)), copy=str(p/q),
                never_wrong_together='infinite: P(both yes | false) = 0')

def persister(cv2=4.0, delay=0.2, n=400000):
    # x.biology.unimodal-persister-counterexample: how often a clock beats a copy started `delay` of the mean later,
    # at one score mean^2/var = 1/cv2; k-step channels, 90% with mean 1 and 10% with mean x
    def slow(k):
        a, b = 1.0, 1e4
        for _ in range(100):
            x = (a+b)/2
            a, b = (x, b) if (1+1/k)*(.9+.1*x*x)/(.9+.1*x)**2-1 < cv2 else (a, x)
        return a
    def right(draw, mean):
        r = random.Random(1)
        return round(sum(draw(r) < draw(r)+delay*mean for _ in range(n))/n, 2)
    def mix(k):
        x = slow(k)
        return right(lambda r: r.gammavariate(k, (x if r.random() < .1 else 1)/k), .9+.1*x)
    s = math.sqrt(math.log(1+cv2))
    return dict(mix_10_step=mix(10), mix_1_step=mix(1), lognormal=right(lambda r: r.lognormvariate(-s*s/2, s), 1),
                gamma=right(lambda r: r.gammavariate(1/cv2, cv2), 1))

def flavor(s12=.307, s23=.558, s13=.0219, delta=1.19*math.pi):
    # x.physics.astrophysical-neutrino-flavor: averaged mixing with the PDG 2024 best fit, normal ordering
    c, r, e = (lambda s: math.sqrt(1-s)), math.sqrt, complex(math.cos(delta), math.sin(delta))
    U = [[(1-s12)*(1-s13), s12*(1-s13), s13],
         [abs(r(s12)*c(s23)+c(s12)*r(s23)*r(s13)*e)**2, abs(c(s12)*c(s23)-r(s12)*r(s23)*r(s13)*e)**2, s23*(1-s13)]]
    U.append([1-a-b for a, b in zip(*U)])
    P = [[sum(x*y for x, y in zip(a, b)) for b in U] for a in U]
    earth = lambda S: [round(sum(S[a]*P[a][b] for a in range(3))/sum(S), 3) for b in range(3)]
    return dict(pion=earth((1, 2, 0)), muon_damped=earth((0, 1, 0)), neutron=earth((1, 0, 0)), tau_m_per_PeV=round(87.03/1.77693, 1))

def weakcharge(s0=.23873):
    # x.physics.atomic-parity-violation-samarium: PDG 2024 couplings g_eu = -0.1886, g_ed = 0.3418, against lowest order
    sm, tree = (2*-.1886+.3418, -.1886+2*.3418), (-.5+2*s0, .5)
    q = lambda g, Z, N: -2*(Z*(g[0]+.00005)+N*(g[1]+.00006))*(1-ALPHA/2/math.pi)
    return {k: dict(Cs=round(q(g, 55, 78), 2), R_154_144=round(q(g, 62, 92)/q(g, 62, 82), 5),
                    proton_over_neutron=round(abs(g[1]/g[0]), 1)) for k, g in (('standard_model', sm), ('lowest_order', tree))}

def diffusion(D=5e-10, v=1e-3):
    # x.physics.diffusion-peclet-chemical-signalling: t = L^2/6D, and the length where vL/D = 1
    t = lambda L: L*L/6/D
    return dict(us_20nm=round(t(20e-9)*1e6, 2), s_10um=round(t(1e-5), 3), years_1m=round(t(1)/3.156e7, 1), um_pe1=round(D/v*1e6, 2))

if __name__ == '__main__':
    for name in sys.argv[1:] or ['scalings', 'nuclear', 'witness', 'tradeoff', 'marks', 'copies', 'persister', 'flavor', 'weakcharge', 'diffusion']:
        print(name, globals()[name]())
