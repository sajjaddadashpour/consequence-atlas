"""Rebuilds the walking model of arXiv:2612.34084v1 from its printed equations and tests whether its steady walk is stable.

A stiff upper body rides on two springy, massless legs. Each leg pushes along the line from its foot to one fixed point
on the trunk's axis (the virtual pivot point, VPP) a height `eta` above the body's centre of mass. For each height we find
the steady walk at 1.16 m/s and touchdown angle 69 degrees, nudge it, and see how the nudge has grown one step later:
a factor beyond -1 is a sway that flips side every step and grows. Run: python3 lean-papers/checks/walking_resonance.py
"""

import cmath
import math

M, J, R, L0, G = 80.0, 5.0, 0.1, 1.0, 9.8  # kg, kg m2, m, m, m/s2: the paper's Methods
ANGLE, SPEED = (
    math.radians(69),
    1.16,
)  # touchdown angle of the leg; walking speed in m/s
DT = 1e-3  # s
HEIGHTS = {
    -0.1: 13755.0,
    0.2: 13059.0,
    0.5: 12660.0,
    1.0: 12253.0,
}  # VPP height in m: first guess of leg stiffness, N/m


def rates(s, feet, eta, k):
    x, z, th, vx, vz, w = s
    sn, cs = math.sin(th), math.cos(th)
    hx, hz, px, pz = x - R * sn, z - R * cs, x + eta * sn, z + eta * cs  # hip and VPP
    fx = fz = 0.0
    for foot in feet:
        leg = math.hypot(hx - foot, hz)
        ux, uz, d = (hx - foot) / leg, hz / leg, math.hypot(px - foot, pz)
        dx, dz = (px - foot) / d, pz / d
        push = (
            k * (L0 - leg) / (ux * dx + uz * dz)
        )  # spring force along the leg, total force aimed at the VPP
        fx, fz = fx + push * dx, fz + push * dz
    return vx, vz, w, fx / M, fz / M - G, eta * (cs * fx - sn * fz) / J


def step(s, h, *a):
    k1 = rates(s, *a)
    k2 = rates([p + h / 2 * q for p, q in zip(s, k1)], *a)
    k3 = rates([p + h / 2 * q for p, q in zip(s, k2)], *a)
    k4 = rates([p + h * q for p, q in zip(s, k3)], *a)
    return [
        p + h / 6 * (q1 + 2 * q2 + 2 * q3 + q4)
        for p, q1, q2, q3, q4 in zip(s, k1, k2, k3, k4)
    ]


def until(s, event, *a):
    """Follow the motion until `event` rises through zero; returns the state and the time taken."""
    t, e = 0.0, event(s)
    while t < 1.5:
        new = step(s, DT, *a)
        if e < 0 <= event(new):
            lo, hi = 0.0, DT
            for _ in range(45):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if event(step(s, mid, *a)) < 0 else (lo, mid)
            return step(s, hi, *a), t + hi
        s, t, e = new, t + DT, event(new)
    raise ValueError("no such event")


def hip(s):
    return s[0] - R * math.sin(s[2]), s[1] - R * math.cos(s[2])


def touchdown(s):
    return L0 * math.sin(ANGLE) - hip(s)[1]


def half_step(vx, w, k, eta):
    """From upright, trunk vertical, at the highest point, to the lowest point with both feet down."""
    s, t1 = until([0.0, Z0, 0.0, vx, 0.0, w], touchdown, [0.0], eta, k)
    foot = hip(s)[0] + L0 * math.cos(ANGLE)
    s, t2 = until(s, lambda q: q[4], [0.0, foot], eta, k)
    # zero for a symmetric steady walk at the wanted speed
    return s[2], hip(s)[0] - foot / 2, s[0] / (t1 + t2) - SPEED


Z0 = 1.075  # height of the centre of mass at mid-stance, m (the paper's choice; its symmetric walks pass it upright)


def solve(a, b):
    """Gaussian elimination with pivoting."""
    n = len(b)
    m = [row[:] + [y] for row, y in zip(a, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [u - f * v for u, v in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


def jacobian(f, q, h):
    cols = []
    for i, d in enumerate(h):
        up, dn = list(q), list(q)
        up[i] += d
        dn[i] -= d
        cols.append([(u - v) / (2 * d) for u, v in zip(f(up), f(dn))])
    return [list(r) for r in zip(*cols)]


def steady_walk(eta, k):
    q = [1.1, -0.1, k]

    def f(p):
        return half_step(*p, eta)

    for _ in range(30):
        y = f(q)
        if max(map(abs, y)) < 1e-10:
            return q
        d = solve(jacobian(f, q, (1e-5, 1e-5, 1.0)), y)
        q = [a - b for a, b in zip(q, d)]
    raise ValueError("no steady walk found")


def one_step(q, k, eta):
    """Mid-stance to the next mid-stance: height, tilt, speed, tilt rate, and where the foot is under the body."""
    z, th, vx, w, foot = q
    s, _ = until([0.0, z, th, vx, 0.0, w], touchdown, [foot], eta, k)
    new = hip(s)[0] + L0 * math.cos(ANGLE)
    s, _ = until(
        s, lambda p: math.hypot(hip(p)[0] - foot, hip(p)[1]) - L0, [foot, new], eta, k
    )
    s, _ = until(s, lambda p: -p[4], [new], eta, k)
    return s[1], s[2], s[3], s[5], new - s[0]


def growth_factors(a):
    """Eigenvalues of a small matrix: characteristic polynomial (Faddeev-LeVerrier), then Durand-Kerner."""
    n = len(a)
    c, m = [1.0], [[0.0] * n for _ in range(n)]
    for j in range(1, n + 1):
        m = [
            [
                sum(a[r][i] * m[i][s] for i in range(n)) + (c[-1] if r == s else 0.0)
                for s in range(n)
            ]
            for r in range(n)
        ]
        c.append(-sum(a[r][i] * m[i][r] for r in range(n) for i in range(n)) / j)
    z = [(0.4 + 0.9j) ** i for i in range(n)]
    for _ in range(500):
        for i in range(n):
            num, den = complex(0), complex(1)
            for b in c:
                num = num * z[i] + b
            for r in range(n):
                if r != i:
                    den *= z[i] - z[r]
            z[i] -= num / den
    return z


if __name__ == "__main__":
    for eta, guess in HEIGHTS.items():
        vx, w, k = steady_walk(eta, guess)
        walk = [Z0, 0.0, vx, w, 0.0]
        back = one_step(walk, k, eta)
        assert max(abs(a - b) for a, b in zip(walk, back)) < 1e-6, (
            "the walk does not repeat"
        )
        z = growth_factors(
            jacobian(lambda q, k=k, eta=eta: one_step(q, k, eta), walk, [1e-5] * 5)
        )
        z.remove(
            min(z, key=lambda v: abs(v - 1))
        )  # always 1: a change of energy or pace neither grows nor fades
        top = max(z, key=abs)
        size, turn = abs(top), abs(math.degrees(cmath.phase(top)))
        verdict = (
            "stable"
            if size < 1
            else "unstable, sway flips side each step"
            if turn > 179
            else "unstable, tips to one side"
        )
        print(f"pivot {eta:+.1f} m: {verdict}, growth per step {size:.2f}")
