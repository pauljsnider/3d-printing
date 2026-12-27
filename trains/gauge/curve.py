"""Best-case constant-radius screen for two groups of axles sharing one pin."""

import numpy as np
from scipy.optimize import differential_evolution

ENGINE = np.array([-54.375, -39.375, -24.375, 19.125, 34.125, 49.125])
BED = ENGINE[[0, 1, 4, 5]]


def slack(state, xx, R, gauge, travel, spread=0.0, sweep=False, bearing=0.0):
    """Positive indicates spare lateral room in millimeters.

    Axle shift 'a' toward outside increases inside-wheel flange clearance
    and decreases outside-wheel flange clearance. Compute the intersection
    of allowed intervals for BOTH wheels, then compare with available slide.
    """
    pin, mean_angle, half_angle = state
    theta = np.deg2rad(mean_angle - np.sign(xx) * half_angle)
    L = xx + pin * np.sin(theta)
    P = pin * np.cos(theta)
    edge = (gauge - 1.8) / 2
    outer = np.sqrt((R + edge) ** 2 - L**2) - P
    inner = P - np.sqrt((R - edge) ** 2 - L**2)
    # A tread must reach at least 'bearing' past the rail's inner corner.
    # The rest of that rail extends a further ~1.8 mm across the tread.
    lo = outer - 16.125 + bearing
    hi = 16.125 - inner - bearing
    if sweep:
        # At fore/aft offset s, the cone reaches down to rail height
        # a distance sqrt(r^2+s^2)-r farther inboard than at s=0.
        t = np.linspace(
            -np.sqrt(7.125**2 - 5.625**2), np.sqrt(7.125**2 - 5.625**2), 441
        )[:, None]
        cone = np.hypot(5.625, t) - 5.625
        outer = (np.sqrt((R + edge) ** 2 - (L + t) ** 2) - P + cone).min(0)
        inner = (P - np.sqrt((R - edge) ** 2 - (L + t) ** 2) + cone).min(0)
    lo = np.maximum(lo, 13.875 - inner + spread)
    hi = np.minimum(hi, outer - 13.875 - spread)
    return min(((hi - lo) / 2).min(), (hi + travel).min(), (travel - lo).min())


def best(xx, R, gauge, travel, half, sweep=False):
    # Let the car choose its heading, pin radius and bend independently of
    # neighbours. This is optimistic: no coupler force, yaw loss or friction.
    bounds = [(R - 12, R + 5), (-8, 8), (-half, half)]

    def objective(t):
        return -slack(t, xx, R, gauge, travel, sweep=sweep)

    result = differential_evolution(objective, bounds, tol=1e-6, seed=44, popsize=7)
    return result.x, -result.fun


if __name__ == "__main__":
    for xx, limit in [(ENGINE, 3.289), (BED, 3.423)]:
        for r in [280.8, 1000]:
            for g in [29.6, 29.9, 30.2, 30.5, 31, 31.8]:
                st, s = best(xx, r, g, 0.322, limit)
                print(
                    len(xx),
                    r,
                    g,
                    st.round(3),
                    round(s, 3),
                    round(slack(st, xx, r, g, 0.322, sweep=True), 3),
                )
