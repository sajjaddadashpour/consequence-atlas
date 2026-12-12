"""claude-toe-ten-v1: ten cross-field attempts. Definitions are in LOCK.md (locked before this file)."""
import math
from pathlib import Path

import mpmath
import numpy as np
from scipy import constants as sc
from scipy import integrate, optimize, stats

OUT = []


def p(s=""):
    OUT.append(s)
    print(s, flush=True)


def verdict(name, ok):
    p(f"{name} {'SURVIVED' if ok else 'KILLED'}")
    return ok


def pc(key):
    v, unit, u = sc.physical_constants[key]
    return v, u


# ---------- look-elsewhere family G ----------
def family_g():
    n = np.arange(1, 11)
    ex = np.arange(-6, 7)
    nm = (n[:, None] / n[None, :]).ravel()
    a, c, d = np.meshgrid(ex, ex, ex, indexing="ij")
    powers = (np.pi ** a * 2.0 ** c * 3.0 ** d).ravel()
    return (nm[:, None] * powers[None, :]).ravel()


G = family_g()


def chance_count(x, r):
    return int(np.sum(np.abs(G / x - 1) <= r))


def expected_chance(x, r, window=0.05):
    """Density of family G near x (members within +-5% in log), scaled to a window of relative width 2r."""
    lo, hi = x * math.exp(-window), x * math.exp(window)
    dens = np.sum((G >= lo) & (G <= hi)) / (2 * window)
    return dens * 2 * r


def koide(m):
    s = sum(math.sqrt(abs(x)) * (1 if x >= 0 else -1) for x in m)
    return sum(abs(x) for x in m) / s ** 2


def main():
    res = {}
    p(f"family G size: {G.size}")

    # A1
    p("\nA1 Koide, charged leptons")
    (me, ue), (mmu, umu), (mt, ut) = (pc("electron mass energy equivalent in MeV"),
                                      pc("muon mass energy equivalent in MeV"),
                                      pc("tau mass energy equivalent in MeV"))
    Q = koide([me, mmu, mt])
    dQ = (koide([me, mmu, mt + ut]) - koide([me, mmu, mt - ut])) / 2
    nsig = (Q - 2 / 3) / dQ
    p(f"  m_tau = {mt} +- {ut} MeV; Q = {Q:.8f}; Q - 2/3 = {Q - 2/3:.2e}; sigma(Q) = {abs(dQ):.2e}; deviation {nsig:.2f} sigma")
    fracs = sorted({pq / q for q in range(1, 11) for pq in range(1, q + 1) if 1 / 3 <= pq / q <= 1})
    win = abs(Q - 2 / 3)
    covered = sum(min(f + win, 1) - max(f - win, 1 / 3) for f in fracs)
    p(f"  chance that a uniform Q in [1/3,1] lies that close to some p/q (q<=10): {covered / (2/3):.2e}")
    res["A1"] = verdict("A1", abs(nsig) <= 2)

    # A2
    p("\nA2 Koide, quarks (PDG MS-bar; scheme-dependent)")
    Qu, Qd = koide([2.16, 1273, 172570]), koide([4.70, 93.5, 4183])
    p(f"  up-type Q = {Qu:.4f} ({(Qu / (2/3) - 1) * 100:+.1f}% from 2/3); down-type Q = {Qd:.4f} ({(Qd / (2/3) - 1) * 100:+.1f}%)")
    res["A2"] = verdict("A2", abs(Qu / (2/3) - 1) > 0.05 and abs(Qd / (2/3) - 1) > 0.05)

    # A3
    p("\nA3 Koide, neutrinos (normal ordering)")
    dm21, dm31 = 7.49e-5, 2.513e-3
    masses = lambda m1: (m1, math.sqrt(m1 ** 2 + dm21), math.sqrt(m1 ** 2 + dm31))
    qpos = lambda m1: koide(masses(m1))
    grid = np.concatenate([[0.0], np.logspace(-6, 0, 2000)])
    qmax = max(qpos(m) for m in grid)
    p(f"  all roots positive: max Q over m1 in [0, 1 eV] = {qmax:.4f} (at m1 = 0: {qpos(0):.4f})")
    res["A3a"] = verdict("A3 P3a", qmax < 2 / 3)
    qneg = lambda m1: sum(masses(m1)) / (-math.sqrt(m1) + math.sqrt(masses(m1)[1]) + math.sqrt(masses(m1)[2])) ** 2
    vals = [(m, qneg(m)) for m in grid[1:]]
    sol = None
    for (m_a, q_a), (m_b, q_b) in zip(vals, vals[1:]):
        if (q_a - 2 / 3) * (q_b - 2 / 3) < 0:
            sol = optimize.brentq(lambda m: qneg(m) - 2 / 3, m_a, m_b, xtol=1e-15)
            break
    if sol is None:
        p("  negative lightest root: no solution in m1 <= 1 eV")
        res["A3b"] = verdict("A3 P3b", False)
    else:
        ms = masses(sol)
        p(f"  negative lightest root: m1 = {ms[0]*1e3:.4f} meV, m2 = {ms[1]*1e3:.4f}, m3 = {ms[2]*1e3:.4f}; sum = {sum(ms):.5f} eV (DESI bound 0.0642)")
        res["A3b"] = verdict("A3 P3b", sum(ms) < 0.0642)

    # A4
    p("\nA4 Wyler's alpha")
    alpha, ua = pc("fine-structure constant")
    aw = 9 / (8 * math.pi ** 4) * (math.pi ** 5 / (2 ** 4 * math.factorial(5))) ** 0.25
    rel = aw / alpha - 1
    p(f"  CODATA 1/alpha = {1/alpha:.9f}; Wyler 1/alpha = {1/aw:.9f}; relative difference {rel:.2e} = {abs(aw - alpha)/ua:.0f} sigma")
    p(f"  family G members within Wyler's accuracy of 1/alpha: {chance_count(1/alpha, abs(rel))}; expected by density {expected_chance(1/alpha, abs(rel)):.4f}")
    best = G[np.argmin(np.abs(G * alpha - 1))]
    p(f"  best family-G match to 1/alpha: {best:.9f} (relative {best*alpha - 1:.2e})")
    res["A4"] = verdict("A4", abs(aw - alpha) / ua > 5)

    # A5
    p("\nA5 Lenz m_p/m_e = 6 pi^5")
    mu, umu_ = pc("proton-electron mass ratio")
    lenz = 6 * math.pi ** 5
    rel5 = lenz / mu - 1
    exp5 = expected_chance(mu, abs(rel5))
    p(f"  CODATA {mu:.8f} +- {umu_:.1e}; 6 pi^5 = {lenz:.8f}; relative {rel5:.2e} = {abs(lenz - mu)/umu_:.0f} sigma")
    p(f"  family G members within its accuracy: {chance_count(mu, abs(rel5))} (6 pi^5 itself is in G); expected by chance {exp5:.4f}")
    res["A5_physics"] = verdict("A5 (as physics: KILLED expected; SURVIVED here means the prediction 'wrong by >5 sigma' held)", abs(lenz - mu) / umu_ > 5)
    res["A5_notable"] = verdict("A5 (numerically notable: expected chance < 0.05)", exp5 < 0.05)

    # A6
    p("\nA6 Dirac large numbers: Gdot/G = -1/t0")
    pred = -1 / 13.8e9
    sig6 = abs(pred - 7.1e-14) / 7.6e-14
    p(f"  predicted {pred:.2e} per yr; LLR (7.1 +- 7.6)e-14; tension {sig6:.0f} sigma")
    res["A6"] = verdict("A6 (prediction: excluded at >5 sigma)", sig6 > 5)

    # A7
    p("\nA7 Gauge coupling unification, one loop")
    a_em, s2, a3 = 1 / 127.930, 0.23129, 0.1180
    inv0 = np.array([3 / 5 * (1 - s2) / a_em, s2 / a_em, 1 / a3])
    MZ = 91.1876
    b_sm, b_mssm = np.array([41 / 10, -19 / 6, -7.0]), np.array([33 / 5, 1.0, -3.0])

    def inv(mu, susy):
        t = math.log(mu / MZ)
        if not susy or mu <= 1000:
            return inv0 - b_sm / (2 * math.pi) * t
        t1 = math.log(1000 / MZ)
        return inv0 - b_sm / (2 * math.pi) * t1 - b_mssm / (2 * math.pi) * (t - t1)

    def cross(i, j, susy):
        f = lambda lm: inv(10 ** lm, susy)[i] - inv(10 ** lm, susy)[j]
        return optimize.brentq(f, 2.5, 19.5)

    for susy in (False, True):
        sc12, sc23, sc13 = cross(0, 1, susy), cross(1, 2, susy), cross(0, 2, susy)
        span = max(sc12, sc23, sc13) - min(sc12, sc23, sc13)
        at = inv(10 ** sc12, susy)
        mism = abs(at[2] - at[0]) / at[0]
        tag = "MSSM" if susy else "SM"
        p(f"  {tag}: log10 crossings 12: {sc12:.2f}, 23: {sc23:.2f}, 13: {sc13:.2f}; span {span:.2f} decades; "
          f"at the 1-2 crossing 1/alpha = {at.round(2)}, alpha3 mismatch {mism*100:.1f}%")
        if susy:
            ok_mssm = span < 0.5 and mism < 0.03
        else:
            ok_sm = span > 1
    res["A7"] = verdict("A7", ok_sm and ok_mssm)

    # A8
    p("\nA8 CPT-symmetric universe: lightest neutrino massless")
    s_no = math.sqrt(dm21) + math.sqrt(dm31)
    dm32 = 2.484e-3
    s_io = math.sqrt(dm32) + math.sqrt(dm32 + dm21)
    p(f"  normal ordering sum = {s_no:.5f} eV; inverted ordering sum = {s_io:.5f} eV; DESI bound 0.0642")
    res["A8a"] = verdict("A8 P8a", s_no < 0.0642)
    res["A8b"] = verdict("A8 P8b", s_io > 0.0642)

    # A9
    p("\nA9 Riemann zeros vs GUE (first 1000 zeros; this takes a minute)")
    gam = np.array([float(mpmath.zetazero(n).imag) for n in range(1, 1001)])
    N = lambda T: T / (2 * math.pi) * np.log(T / (2 * math.pi * math.e)) + 7 / 8
    s = np.diff(N(gam))
    s = s / s.mean()
    gue_pdf = lambda x: 32 / math.pi ** 2 * x ** 2 * math.exp(-4 * x ** 2 / math.pi)
    gue_cdf = np.vectorize(lambda x: integrate.quad(gue_pdf, 0, x)[0] if x > 0 else 0.0)
    ks_gue = stats.kstest(s, gue_cdf)
    ks_poi = stats.kstest(s, lambda x: 1 - np.exp(-np.clip(x, 0, None)))
    p(f"  gamma_1000 = {gam[-1]:.3f}; KS to GUE D = {ks_gue.statistic:.4f} (p = {ks_gue.pvalue:.3g}); "
      f"KS to Poisson D = {ks_poi.statistic:.4f} (p = {ks_poi.pvalue:.3g})")
    res["A9"] = verdict("A9", ks_gue.statistic < ks_poi.statistic and ks_poi.pvalue < 0.01)

    # A10
    p("\nA10 Benford's law in CODATA constants")
    vals = sorted({abs(v[0]) for v in sc.physical_constants.values() if v[0] != 0})
    first = np.array([int(f"{v:.6e}"[0]) for v in vals])
    obs = np.array([np.sum(first == d) for d in range(1, 10)])
    expd = len(first) * np.log10(1 + 1 / np.arange(1, 10))
    chi = stats.chisquare(obs, expd)
    p(f"  constants: {len(first)}; observed {obs.tolist()}; Benford expects {expd.round(1).tolist()}")
    p(f"  chi-square = {chi.statistic:.2f}, p = {chi.pvalue:.3f}")
    res["A10"] = verdict("A10", chi.pvalue >= 0.05)

    p("\nSUMMARY " + ", ".join(f"{k}: {'S' if v else 'K'}" for k, v in res.items()))
    (Path(__file__).parent / "output.txt").write_text("\n".join(OUT) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
