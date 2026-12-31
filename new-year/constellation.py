"""Printable relief for a midnight ball with three sizes of crystal."""

import numpy as np
import shapely as s
from shapely import affinity

from generate import star


def crystal_ball(x, y):
    highlights = s.union_all(
        [star(x - 6.25, y + 6.5, 4.45, 4), star(x + 7, y - 4, 3.6, 4)]
    )
    dots = [highlights]
    for j in range(-5, 6):
        for i in range(-6, 7):
            latitude = j * 0.236
            longitude = (i + 0.5 * (j % 2)) * 0.248
            if abs(longitude) > 1.39:
                continue
            depth = np.cos(longitude) * np.cos(latitude)
            cx = x + 17.4 * np.sin(longitude) * np.cos(latitude)
            cy = y + 17.4 * np.sin(latitude)
            radius = 1.68 if depth > 0.77 else 1.28 if depth > 0.48 else 0.86
            disc = s.Point(cx, cy).buffer(radius, quad_segs=12)
            disc = affinity.scale(
                disc, max(0.72, np.cos(longitude)), max(0.72, np.cos(latitude))
            )
            if all(existing.distance(disc) > 0.39 for existing in dots):
                dots.append(disc)
    return s.union_all(dots)
