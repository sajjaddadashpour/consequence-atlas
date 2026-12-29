"""Recomputes numbers in arXiv:2611.14293v2 (tide seen by two optical clocks) from printed inputs, not from its data.

Part 1 uses the paper's Tables 1 and S2b, main text and Fig. 1c. Part 2 rebuilds the solid-Earth part of the predicted lunar
half-day (M2) wave from the clock coordinates and the IERS Conventions (2010). Run: python3 lean-papers/checks/clock_tide.py
"""

import cmath
import math

C = 299792458.0  # m/s

# Part 1: what the paper prints, in units of 1e-18.
COS, SIN = -1.667, -4.185  # free M2 fit, Table S2b
SIGNAL_TO_ERROR = 7.02  # measured S/R of M2, Table 1
PREDICTED = 4.77  # main text
SOLID, LOADING, ANGLE = 3.41, 1.42, 20.0  # Fig. 1c, the loading arrow turned by 20 degrees

free = math.hypot(COS, SIN)
error = free / SIGNAL_TO_ERROR
print(f"free lunar amplitude {free:.2f}")
print(f"gap to prediction in standard errors {(PREDICTED - free) / error:.1f}")
print(f"solid Earth plus loading {abs(SOLID + LOADING * cmath.exp(1j * math.radians(ANGLE))):.2f}")

# Part 2: the solid-Earth M2 wave at each clock.
GM, A, INVERSE_FLATTENING = 3.986004418e14, 6378136.6, 298.25642  # IERS Conventions (2010), Table 1.1
H_M2 = 0.63192  # m, Table 6.7, Cartwright-Tayler convention
K22 = 0.29801  # the paper's value; elastic Earth in IERS Table 6.3
H2, H2_LATITUDE = 0.6078, -0.0006  # IERS section 7.1.1
CLOCKS = {"Shanghai": (31.130, 121.570), "Wuhan": (30.529, 114.357)}  # degrees north and east, from the paper


def wave(lat: float, lon: float) -> complex:
    """The M2 change in potential that a clock on the ground feels, divided by c squared, in units of 1e-18."""
    f = 1 / INVERSE_FLATTENING
    phi = math.atan((1 - f) ** 2 * math.tan(math.radians(lat)))  # geocentric latitude
    r = 1 - f * math.sin(phi) ** 2  # distance from the centre, in equatorial radii
    height = H_M2 * 3 * math.sqrt(5 / (96 * math.pi)) * math.cos(phi) ** 2  # equilibrium tide, m
    love_h = H2 + H2_LATITUDE * (3 * math.sin(phi) ** 2 - 1) / 2
    g_equator, g_local = GM / A**2, 9.780327 * (1 + 0.0053024 * math.sin(math.radians(lat)) ** 2)
    felt = height * (g_equator * (r**2 + K22 / r**3) - g_local * love_h)  # tide + bulge - ground lifted
    return felt / C**2 * 1e18 * cmath.exp(2j * math.radians(lon))


print(f"solid Earth difference recomputed {abs(wave(*CLOCKS['Shanghai']) - wave(*CLOCKS['Wuhan'])):.2f}")
