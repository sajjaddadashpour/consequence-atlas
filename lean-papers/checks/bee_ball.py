"""Recomputes the heat balance of a bee ball in arXiv:2612.35988v1 from the paper's printed inputs, not from its records.

The ball warms by the bees' heat and loses heat through its surface at a rate `loss` times its excess over the air.
Run: python3 lean-papers/checks/bee_ball.py
"""

H = 11.0  # W/m2/K, heat lost from the surface
HEAT_PER_VOLUME = 1.20e6  # J/m3/K, the packed bees
BEE = 3340.0 * 1e-4  # J/K, one bee: heat capacity of tissue times 0.1 g
# species: steepest warming (K/min), radius (m), air (C), plateau (C)
BALLS = {
    "Apis mellifera": (11.0, 0.0300, 21.8, 42.5),
    "Apis cerana": (8.4, 0.0255, 25.0, 45.1),
}

for name, (slope, radius, air, plateau) in BALLS.items():
    loss = 3 * H / (radius * HEAT_PER_VOLUME)  # per second
    hold = loss * (plateau - air)  # K/s needed to stay on the plateau
    # The paper does not print the temperature at the steepest moment, so both ends of its possible range are used.
    low, high = slope / 60, slope / 60 + hold
    print(
        f"{name}: each bee gives {1000 * BEE * low:.0f} to {1000 * BEE * high:.0f} mW while warming fastest"
    )
    print(
        f"{name}: kept up, {low / loss:.0f} to {high / loss:.0f} K above the air; holding the plateau takes {1000 * BEE * hold:.1f} mW"
    )
