"""claude-hubble-gap-de-v1: definitions are in LOCK.md (locked before this file was written)."""
import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

H0_LOCAL, S_LOCAL = 73.50, 0.81
LCDM = {"H0": 68.17, "s": 0.28, "Om": 0.3027}
ROWS = [  # name, w0, wa, Om, H0, (lower, upper) half-widths
    ("DESI+CMB", -0.42, -1.75, 0.353, 63.6, (2.1, 1.6)),
    ("DESI+CMB+Pantheon+", -0.838, -0.62, 0.3114, 67.51, (0.59, 0.59)),
    ("DESI+CMB+Union3", -0.667, -1.09, 0.3275, 65.91, (0.84, 0.84)),
    ("DESI+CMB+DESY5", -0.752, -0.86, 0.3191, 66.74, (0.56, 0.56)),
]
OMEGA_R = 4.18e-5
OMEGA_M = LCDM["Om"] * (LCDM["H0"] / 100) ** 2
ZSTAR = 1090.0
C = 299792.458


def gap(h0, s):
    return (H0_LOCAL - h0) / math.sqrt(S_LOCAL ** 2 + s ** 2)


def E(z, h, w0, wa):
    a = 1.0 / (1.0 + z)
    om, orad = OMEGA_M / h ** 2, OMEGA_R / h ** 2
    ode = 1.0 - om - orad
    rho_de = a ** (-3.0 * (1.0 + w0 + wa)) * math.exp(-3.0 * wa * (1.0 - a))
    return math.sqrt(om * (1 + z) ** 3 + orad * (1 + z) ** 4 + ode * rho_de)


def dm(h, w0, wa):
    # comoving distance in Mpc; split the integral for accuracy
    f = lambda z: 1.0 / E(z, h, w0, wa)
    i1, _ = quad(f, 0.0, 10.0, epsrel=1e-10, limit=500)
    i2, _ = quad(f, 10.0, ZSTAR, epsrel=1e-10, limit=500)
    return C / (100.0 * h) * (i1 + i2)


DM_TARGET = dm(LCDM["H0"] / 100, -1.0, 0.0)


def h_model(w0, wa):
    return brentq(lambda h: dm(h, w0, wa) - DM_TARGET, 0.4, 1.0, xtol=1e-12)


def main():
    out = []
    p = out.append
    p(f"D_M(z*=1090) LambdaCDM target = {DM_TARGET:.3f} Mpc; omega_m = {OMEGA_M:.6f}")
    p(f"check: model H0 at (-1, 0) = {100 * h_model(-1, 0):.4f} (should be 68.17)")
    g_lcdm = gap(LCDM["H0"], LCDM["s"])
    p(f"LambdaCDM DESI+CMB: H0 68.17, gap {g_lcdm:.2f} sigma")

    # P1
    p1 = True
    p("\nP1: published w0waCDM H0 vs LambdaCDM")
    for name, w0, wa, om, h0, (lo, hi) in ROWS:
        g = gap(h0, (lo + hi) / 2)
        ok = h0 < LCDM["H0"] and g > g_lcdm
        p1 &= ok
        p(f"  {name:20s} H0 {h0:6.2f}  gap {g:5.2f} sigma  {'lower and wider' if ok else 'NOT'}")
    p(f"P1 {'SURVIVED' if p1 else 'KILLED'}")

    # P2
    p("\nP2: geometric model (CMB distance only) vs Table V")
    model = {}
    for name, w0, wa, om, h0, _ in ROWS:
        model[name] = 100 * h_model(w0, wa)
        p(f"  {name:20s} model H0 {model[name]:6.2f}  Table V {h0:6.2f}  diff {model[name] - h0:+.2f}")
    order_pub = [r[0] for r in sorted(ROWS, key=lambda r: r[4])]
    order_mod = sorted(model, key=model.get)
    within = all(abs(model[r[0]] - r[4]) <= 2.0 for r in ROWS if r[0] != "DESI+CMB")
    p2 = order_pub == order_mod and within
    p(f"  order Table V: {order_pub}\n  order model:   {order_mod}\n  within 2.0 (SN rows): {within}")
    p(f"P2 {'SURVIVED' if p2 else 'KILLED'}")

    # P3
    d = 0.01
    gw0 = 100 * (h_model(-1 + d, 0) - h_model(-1 - d, 0)) / (2 * d)
    gwa = 100 * (h_model(-1, d) - h_model(-1, -d)) / (2 * d)
    grad = np.array([gw0, gwa])
    p(f"\nP3: gradient of model H0 at (-1, 0): dH0/dw0 = {gw0:.2f}, dH0/dwa = {gwa:.2f} (km/s/Mpc per unit)")
    p3 = True
    for name, w0, wa, *_ in ROWS:
        move = np.array([w0 + 1, wa])
        ang = math.degrees(math.acos(np.dot(move, grad) / (np.linalg.norm(move) * np.linalg.norm(grad))))
        if name != "DESI+CMB":
            p3 &= ang > 90
        p(f"  {name:20s} angle between DESI's move and the gap-closing direction: {ang:6.1f} deg")
    p(f"P3 {'SURVIVED' if p3 else 'KILLED'}")

    # P4
    # Bracket found by stepping down from w0 = -0.5 in steps of 0.05 (the lock did not fix this
    # bracket; the first run used [-2.5, -0.5], which leaves the locked h range, and crashed
    # before printing anything).
    hi_w = -0.5
    lo_w = hi_w
    while True:
        lo_w -= 0.05
        if 100 * h_model(lo_w, 0.0) - H0_LOCAL > 0:
            break
    w0_close = brentq(lambda w: 100 * h_model(w, 0.0) - H0_LOCAL, lo_w, lo_w + 0.05, xtol=1e-10)
    p4 = w0_close < -1
    p(f"\nP4: w0 at wa = 0 that gives model H0 = 73.50: {w0_close:.4f}")
    p(f"P4 {'SURVIVED' if p4 else 'KILLED'}")

    # derived variable, reported (not a prediction): the "strain" each fit adds to the Hubble gap
    p("\nDerived variable (reported, not predicted): Hubble strain = gap(w0wa) - gap(LambdaCDM)")
    for name, w0, wa, om, h0, (lo, hi) in ROWS:
        p(f"  {name:20s} {gap(h0, (lo + hi) / 2) - g_lcdm:+.2f} sigma")
    text = "\n".join(out)
    print(text)
    with open(__file__.replace("test.py", "output.txt"), "w") as fh:
        fh.write(text + "\n")


if __name__ == "__main__":
    main()
