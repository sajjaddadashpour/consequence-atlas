"""archive-depth v1: decay / copies model (LOCK §3, A1(a)). Independent re-implementation; V1 checks it
against Chemist's decay_channels.py."""
import math
T = 25.0                      # ASSUMED
TH_NUC, TH_MT = 260.5, 521.0  # IMPORTED bounds (Allentoft 2012)
INF = math.inf


def s1(t, th):
    """first-order survival 2^(-t/th); th = inf -> 1"""
    return 1.0 if (th == INF or t == 0) else 2.0 ** (-t / th)


def cat(t, tau):
    return 1.0 if tau == INF else math.exp(-t / tau)


def copy_surv(t, th, tau):
    return s1(t, th) * cat(t, tau)


def p_lost_copies(t, th, taus):
    """LOCK §3 copies model: lost iff every independent copy lost."""
    p = 1.0
    for tau in taus:
        p *= 1.0 - copy_surv(t, th, tau)
    return p


def p_lost_shared(t, ths, tau):
    """sub-channels at ONE site sharing its catastrophe draw"""
    c = cat(t, tau); g = 1.0
    for th in ths:
        g *= 1.0 - s1(t, th)
    return (1.0 - c) + c * g


def q_eff(g, dna=None, written=None, oral=None, extra_lost=()):
    """P(no parent-link channel constrains). written = (th, taus tuple)."""
    t = g * T; q = 1.0
    if dna is not None: q *= 1.0 - s1(t, dna)
    if written is not None: q *= p_lost_copies(t, written[0], written[1])
    if oral is not None: q *= 1.0 - s1(t, oral)
    for f in extra_lost: q *= f(t)
    return q


def g_at(target, f, lo=0.0, hi=1e6):
    if f(lo) >= target: return lo
    if f(hi) < target: return None
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) < target: lo = mid
        else: hi = mid
    return hi


def p_true_excl_aon(s, k, eps):
    return s * (1.0 - (1.0 - eps) ** k)


# Arm D configurations (LOCK §4.1)
ARMD_CONFIGS = {
    'C1': dict(dna=TH_MT),
    'C1n': dict(dna=TH_NUC),
    'C2': dict(dna=TH_MT, written=(521.0, (INF,))),
    'C2n': dict(dna=TH_NUC, written=(521.0, (INF,))),
}
ARMD_G = (3, 5, 6, 9, 11, 12, 15, 18, 21, 25)


def armd_q(c, g):
    return round(q_eff(g, **ARMD_CONFIGS[c]), 3)


# DERIVED code checks (LOCK §5): (name, function returning value, expected, tol)
def derived_checks():
    C = []
    dna = lambda th: (lambda g: q_eff(g, dna=th))
    C += [('P1 DNA521 q=.25', g_at(.25, dna(521)), 8.649, 1e-3), ('P1 DNA521 q=.50', g_at(.5, dna(521)), 20.840, 1e-3),
          ('nuc260.5 q=.25', g_at(.25, dna(260.5)), 4.325, 1e-3), ('nuc260.5 q=.50', g_at(.5, dna(260.5)), 10.420, 1e-3)]
    table = {100: (10.608, 21.581), 200: (13.523, 25.006), 500: (20.417, 36.173), 1000: (29.483, 53.244), 2000: (44.915, 86.978)}
    for th, (a, b) in table.items():
        f = lambda g, th=th: q_eff(g, dna=521, written=(th, (INF,)))
        C += [(f'P2 W{th} q=.25', g_at(.25, f), a, 1e-3), (f'P2 W{th} q=.50', g_at(.5, f), b, 1e-3)]
    f521 = lambda g: q_eff(g, dna=521, written=(521, (INF,)))
    C += [('P2 W521 q=.25 (>=20.840; K2 code clause >=16)', g_at(.25, f521), 20.840, 1e-3)]
    fo = lambda g: q_eff(g, dna=521, oral=75)
    C += [('oral75 q=.25', g_at(.25, fo), 9.826, 1e-3), ('oral75 q=.50', g_at(.5, fo), 21.074, 1e-3)]
    fwo = lambda g: q_eff(g, dna=521, written=(521, (INF,)), oral=75)
    C += [('DNA+W521+oral75 q=.25', g_at(.25, fwo), 20.959, 1e-3)]
    C += [('P3 W(inf,tau500) q=.25', g_at(.25, lambda g: q_eff(g, dna=521, written=(INF, (500.,)))), 17.135, 1e-3),
          ('P3 W(521,tau500) q=.25', g_at(.25, lambda g: q_eff(g, dna=521, written=(521, (500.,)))), 13.741, 1e-3)]
    # two written sub-channels 521 each: independent sites vs one shared site
    ind = lambda g: q_eff(g, dna=521) * (1 - copy_surv(g * T, 521, 500)) ** 2
    sh = lambda g: q_eff(g, dna=521) * p_lost_shared(g * T, (521, 521), 500)
    gi, gs = g_at(.25, ind), g_at(.25, sh)
    C += [('P3 two subch independent q=.25', gi, 17.099, 1e-3), ('P3 two subch shared q=.25', gs, 15.615, 1e-3),
          ('P3 order independent > shared (1=true)', float(gi > gs), 1.0, 0),
          ('K3 order lam0 > tau500 > DNA-only (1=true)', float(g_at(.25, f521) > g_at(.25, lambda g: q_eff(g, dna=521, written=(521, (500.,)))) > g_at(.25, dna(521))), 1.0, 0)]
    for g, e in ((1, .388), (9, .297), (21, .199)):
        C += [(f'P5 P(true excl) k51 eps.01 g{g}', p_true_excl_aon(s1(g * T, 521), 51, .01), e, 1.5e-3)]
    C += [('P1n q at g=5', q_eff(5, dna=260.5), .283, 1e-3), ('P1n q at g=11', q_eff(11, dna=260.5), .519, 1e-3)]
    return C
