"""Independently intersect a faceted circular rail pair and the original wheel meshes."""

import numpy as np
from shapely import Polygon

from curve import ENGINE, best
from fleet import bound, ctr, solid
from samples import prism


def rails(R, gauge):
    a = np.linspace(-0.32, 0.32, 641)

    def band(radius):
        return np.array([radius * np.sin(a), radius * np.cos(a)]).T

    parts = []
    for r in [R - gauge / 2, R + gauge / 2]:
        profile = Polygon(np.vstack([band(r - 0.9), band(r + 0.9)[::-1]]))
        parts.append(solid(prism(profile, -3, 3)))
    return parts[0] + parts[1]


def validate_curve(parts):
    wheels = sorted([p for p in parts if p.bounds[0, 2] < 0.1], key=lambda p: ctr(p)[0])
    assert len(wheels) == 6
    for R, gauge in [(280.8, 30.5), (280.8, 30.2), (280.8, 29.9), (1000, 30.2)]:
        ring = rails(R, gauge)
        for travel in [0.322, 1.019]:
            (p, heading, bend), clearance = best(ENGINE, R, gauge, travel, 3.289, True)
            hits = []
            for wheel in wheels:
                X = ctr(wheel)[0]
                angle = heading - np.sign(X) * bend
                # Use an independent search on the mesh: nearest allowed axial shift
                # to the rail centerline at the tread. Then scan near that point.
                t = np.radians(angle)
                target = np.sqrt(R**2 - (X + p * np.sin(t)) ** 2) - p * np.cos(t)
                moves = np.unique(
                    np.clip(target + np.linspace(-0.3, 0.3, 31), -travel, travel)
                )
                w = solid(wheel)

                def collision(move, w=w, angle=angle, p=p, ring=ring):
                    pose = (
                        w.translate([0, move, -1.48])
                        .rotate([0, 0, angle])
                        .translate([0, p, 0])
                    )
                    return (pose ^ ring).volume()

                hits.append(min(collision(v) for v in moves))
            print(
                "arc",
                R,
                gauge,
                "slide",
                travel,
                "screen",
                round(clearance, 3),
                "largest best sampled axle intersection (mm^3)",
                round(max(hits), 6),
            )
            if R < 300 and travel < 0.4:
                assert max(hits) > 0.001
            else:
                assert max(hits) < 1.0e-6


def straight_contact(fleet):
    # Intersect spinning wheels with long flat rails. Cross-check ideal
    # flange strike using polygon meshes in different rotational phases.
    for g in [31, 30.5, 30.2, 29.9, 29.6]:
        pair = None
        for side in [-1, 1]:
            y = side * g / 2
            strip = solid(
                prism(
                    Polygon(
                        [(-10, y - 0.9), (10, y - 0.9), (10, y + 0.9), (-10, y + 0.9)]
                    ),
                    -3,
                    3,
                )
            )
            pair = strip if pair is None else pair + strip
        hits = []
        for _, parts in fleet:
            for axle in parts:
                if axle.bounds[0, 2] > 0.1:
                    continue
                m = solid(axle).translate(-ctr(axle))
                for phase in [0, 13, 37, 75]:
                    # Raise by .01 to avoid coplanar contact with the tread.
                    wheel = m.rotate([0, phase, 0]).translate([0, 0, 5.635])
                    for s in [-1, 1]:
                        hits.append(
                            bound(
                                lambda d, wheel=wheel, s=s, pair=pair: (
                                    (wheel.translate([0, s * d, 0]) ^ pair).volume()
                                    > 1e-8
                                ),
                                1.0,
                            )
                        )
        expected = (g - 29.55) / 2
        print(
            "contact",
            g,
            len(hits),
            "first mesh strike range",
            np.round([min(hits), max(hits)], 4),
        )
        assert min(hits) > expected - 0.005 and max(hits) < expected + 0.04
