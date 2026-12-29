"""Compares the floor 1 - 1/R^2 of arXiv:2612.24220v1 with the exact outbreak size, solved from the final-size equation.

R is the basic reproduction number, scanned from 1.001 to 30 in steps of 0.001; from there up the gap is below 1/R^2,
under 0.12 per cent. Below 1.001 it is under 0.1 per cent (it falls in step with R - 1).
Run: python3 lean-papers/checks/outbreak_size.py
"""

import math


def outbreak(r: float) -> float:
    """The share infected: 1 - s, where R (1 - s) = -ln s, by halving the interval from e^-R to 1/R."""
    lo, hi = math.exp(-r), 1 / r
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if r * (1 - mid) + math.log(mid) > 0 else (mid, hi)
    return 1 - (lo + hi) / 2


def floor(r: float) -> float:
    return 1 - 1 / r**2


grid = [1 + i / 1000 for i in range(1, 29001)]
exact = {r: outbreak(r) for r in grid}
assert all(exact[r] > floor(r) for r in grid)
worst = max(grid, key=lambda r: 1 - floor(r) / exact[r])
shortfall = 100 * (1 - floor(worst) / exact[worst])
print(f"the floor 1 - 1/R^2 falls short by at most {shortfall:.1f} per cent of the exact size, at R = {worst:.2f}")
print(
    f"at R = 2 the floor is {100 * floor(2.0):.0f} per cent and the exact size {100 * outbreak(2.0):.0f} per cent"
)
print(
    f"escaping share at R = 5: at most {100 / 25:.1f} per cent by the floor, exactly {100 * (1 - outbreak(5.0)):.1f}"
)
