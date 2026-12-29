"""Yeti V3. Original face-up hinged figurine, dimensions in millimeters."""

import numpy as np
import manifold3d as md
import json, trimesh as tm
from math import sin, cos, pi

M = md.Manifold


def U(*v):
    return M.batch_boolean(list(v), md.OpType.Add)


def B(x, y, z, a, b, c):
    return M.cube([a, b, c], True).translate([x, y, z])


def E(x, y, z, a, b, c, angle=0):
    return M.sphere(1, 40).scale((a, b, c)).rotate((0, 0, angle)).translate((x, y, z))


def mirror(s):
    return s.mirror((1, 0, 0))


def pair(s):
    return U(s, mirror(s))


def bed(s):
    return s.trim_by_plane((0, 0, 1), 0)


def mesh(s):
    a = s.to_mesh()
    return tm.Trimesh(a.vert_properties[:, :3], a.tri_verts, process=False)


def loft(rings):
    rings = np.array(rings)
    l, n, _ = rings.shape
    v = rings.reshape(-1, 3)
    f = []
    for i in range(l - 1):
        for j in range(n):
            a = i * n + j
            b = i * n + (j + 1) % n
            f.extend([[a, b, a + n], [a + n, b, b + n]])
    for i in range(1, n - 1):
        k = (l - 1) * n
        f.extend([[0, i + 1, i], [k, k + i, k + i + 1]])
    obj = tm.Trimesh(v, f, process=False)
    if obj.volume < 0:
        obj.invert()
    return M(md.Mesh(obj.vertices.astype("f"), obj.faces.astype("uint32")))


def fur(x, y, z, u, v, w, r, h, b=0, twist=0.33):
    # Curved locks with concave channels on the leading face.
    d = np.hypot(u - x, v - y)
    nx, ny = (y - v) / d, (u - x) / d
    rings = []
    for t, g in [
        (-0.28, 0.12),
        (-0.25, 0.51),
        (-0.16, 0.84),
        (0, 1),
        (0.16, 1.03),
        (0.31, 1),
        (0.46, 0.92),
        (0.6, 0.79),
        (0.73, 0.62),
        (0.84, 0.43),
        (0.93, 0.27),
        (1, 0.115),
        (1.014, 0.045),
    ]:
        a = b * sin(pi * t) + twist * sin(2 * pi * t)
        q = z + (w - z) * t + h * 0.34 * sin(pi * t)
        ring = []
        for phi in np.arange(40) * pi / 20:
            k = cos(phi)
            groove = np.exp(-(((k + 0.31 - 0.19 * t) / 0.128) ** 2)) + 0.67 * np.exp(
                -(((k - 0.48 + 0.12 * t) / 0.108) ** 2)
            )
            dz = h * g * sin(phi) - min(0.59, h * 0.225) * g * max(0, sin(phi)) * groove
            ring.append(
                (
                    x + t * (u - x) + nx * (a + r * g * k),
                    y + t * (v - y) + ny * (a + r * g * k),
                    q + dz,
                )
            )
        rings.append(ring)
    return loft(rings)


def bunch(rows):
    return U(*(fur(*row) for row in rows))


def hull(*shapes):
    return M.batch_hull(list(shapes))


def stroke(points):
    balls = [E(x, y, z, r, r, r) for x, y, z, r in points]
    return U(*(hull(a, b) for a, b in zip(balls, balls[1:])))


H = 3.62
shoulder = (21.7, 4.6)
wrist = (29.25, -15.1)
waist = (0, 0.2)
hip = (7.55, -24.72)
knee = (7.55, -36.6)


def axle(r, width, x=0, segments=48):
    return (
        M.cylinder(width, r, r, segments, True).rotate((0, 90, 0)).translate((x, 0, H))
    )


def trim(s, sign, angle=0.165):
    # Relief either side of a transverse seam. Broader below for the back bend.
    return s.trim_by_plane((0, sign, -angle), 0.28 - angle * H).trim_by_plane(
        (0, sign, 0.39), 0.28 + 0.39 * H
    )


def joint(s, x, y, upper, angle=0.165):
    # Inner bearing on the distal part, fork enclosed in the proximal part.
    s = s.translate((-x, -y, 0))
    if upper:
        s = trim(s, 1, angle)
        cheeks = pair(axle(3.96, 2.23, 3.88) + B(3.88, 2.75, 3.55, 2.23, 5.5, 6.8))
        s = (s + cheeks) - axle(4.51, 5.55)
        s += axle(1.49, 6.85, segments=8)
        # Domed shell spans across the top of the distal bearing.
        wide = x == 0
        r = (
            12.72
            if wide
            else (5.84 if y == knee[1] else 6.5 if y != shoulder[1] else 5.96)
        )
        hood = E(0, 3.8, 5.71, r, 7.25, 5.62)
        if y == hip[1]:
            hood += E(-0.35, 3.28, 6.4, 6.1, 6, 5.9)
        else:
            for k in [-1, 0, 1]:
                hood += fur(
                    0.55 * k * r,
                    4.63,
                    9.06,
                    0.72 * k * r + 0.41,
                    (-1.4 if k else -2.47),
                    8.7,
                    r * 0.41,
                    2.63,
                    0.47 * k,
                    0.16,
                )
        hood = hood.trim_by_plane((0, 0, 1), 8.18).trim_by_plane((0, 1, -0.29), -3.06)
        # Layer tapered fringe over the smooth hinge arch.
        fringe = []
        if y != hip[1]:
            count = 5 if wide else 3
            for j in range(count):
                k = j - (count - 1) / 2
                xx = k * r * 0.69 * (3 / count)
                end = -1.12 - 0.36 * cos(3.3 * k + y)
                fringe.append(
                    fur(
                        xx,
                        3.76,
                        9.91,
                        xx + 0.57 * k + 0.22,
                        end,
                        9.39 + 0.57 * cos(k * 2),
                        r * 1.16 / count,
                        2.31,
                        0.43 * k,
                        0.22,
                    )
                )
        if fringe:
            hood += (
                U(*fringe)
                .trim_by_plane((0, 0, 1), 8.23)
                .trim_by_plane((0, 1, 0.61), 4.44)
            )
        if y == knee[1]:
            hood = hood.trim_by_plane((0, -1, 0), -7.46)
        s += hood
    else:
        s = trim(s, -1, angle).trim_by_plane((0, -1, -0.59), -1.65)
        side = pair(axle(4.51, 3.49, 4.005))
        s = (s - side) + axle(3.96, 4.47) + B(0, -2.52, 3.64, 4.47, 5.04, 6.82)
        s -= axle(2.02, 5.48)
    return max(bed(s).decompose(), key=lambda p: p.volume()).translate((x, y, 0))


# Face and temples
head = U(
    E(0, 32, 3.55, 16.25, 15.05, 13.3),
    E(0, 24.4, 3, 16.95, 11.6, 12.6),
    E(0, 18.6, 3.55, 14.4, 9, 10.9),
)
head += pair(
    bunch(
        [
            (12.3, 36, 6, 16.9, 31.9, 4, 3.3, 4, 0.92),
            (13, 33, 6.4, 17.25, 28.5, 5, 3.45, 4, 0.82),
            (13.3, 30, 7, 17.5, 24.8, 5.3, 3.5, 4, 1.1),
            (13.45, 27.4, 7.3, 19.85, 22.2, 4.3, 3.4, 3.4, -0.35),
            (13.6, 24.25, 7.05, 21.25, 20.3, 4.1, 3.55, 3.5, -0.71),
            (14, 21.3, 6.4, 21.65, 16.35, 4.65, 3.2, 3.5, -1.15),
            (12.3, 20.7, 7, 20.4, 13.35, 4.25, 3.72, 3.7, -0.2),
            (11.6, 19.45, 8, 17.1, 11.95, 5.75, 3.65, 4.05, 0.76),
            (13, 32, 10.2, 16.7, 28, 9, 2.18, 2.5, 0.96),
            (12.8, 29.1, 10, 17.9, 24.7, 8.2, 2.48, 2.9, -0.11),
            (13.4, 25.5, 10.25, 18.85, 21.65, 9, 2.3, 2.35, -0.52),
            (12, 23.9, 10.25, 18.7, 17.4, 8.55, 2.9, 3.15, -0.55),
            (11, 21.7, 11.8, 17.6, 15.4, 9.8, 3.3, 3.45, -0.68),
            (10.5, 20, 10.3, 14, 10.8, 9.4, 3.8, 3.98, 1.37),
            (7.2, 19.9, 11.7, 8.1, 9.6, 9.75, 3.95, 4.05, 1.88),
            (3.2, 19.8, 12.4, 5.05, 9.45, 10.6, 3.47, 3.85, 0.19),
            (10.1, 20.65, 13, 12.3, 13.95, 12.7, 2.45, 3.02, 1.3),
            (6.17, 20.6, 13.8, 6.6, 12.4, 13.5, 2.69, 3.44, 1.15),
            (2.7, 19.84, 14.5, 3.23, 11.3, 13.2, 2.53, 3.12, 0.75),
        ]
    )
)
head += fur(0.22, 19.7, 13.35, 0.14, 7.6, 10.55, 3.75, 4.4, 0.6, -0.28)
head += fur(0.3, 19.6, 15.1, 0.8, 9.45, 12.65, 2.2, 2.99, -0.45)
# Rounded support below the crest and the asymmetric swept fringe.
head += hull(E(0, 40, 1.15, 11, 3.6, 5), E(2.35, 47, 1, 3.6, 2.72, 4))
head += bunch(
    [
        (-10, 38, 5, -8.55, 46, 3.45, 3.28, 3.4, 1.2),
        (-7, 40, 7, -2.9, 47.65, 5.5, 3.15, 3.6, 0.76),
        (-4, 39, 7.1, 0.9, 50.1, 4.75, 4.1, 4.1, 1.07),
        (-1.65, 39.5, 8.5, 4.8, 50.6, 4.8, 3.9, 4.1, 0.12),
        (3.15, 40.1, 8.1, 7, 49.5, 5, 3.6, 3.6, -0.76),
        (6.73, 39.5, 6.8, 11.05, 46.7, 4.2, 3.4, 3.2, -0.2),
        (8.7, 38.5, 5.9, 14.1, 43.65, 3.4, 3.5, 3.37, 0.29),
        (-7.5, 39.8, 10.2, -3.7, 46, 8.45, 3.6, 3.49, 0.58),
        (-3.65, 39.75, 11.5, 2.8, 48.4, 9, 3.25, 3.35, 0.55),
        (-0.6, 39.5, 12.9, 5, 47.6, 10, 3.16, 3.64, -0.08),
        (4.22, 39.4, 11.65, 9.42, 45, 9.4, 3.18, 3.1, -0.65),
        (8.29, 38.8, 9.75, 12.4, 42.7, 7.7, 2.85, 2.85, 0.03),
    ]
)
head += pair(E(8.64, 22.15, 13.03, 1.25, 1.28, 1.28))
head += pair(
    hull(E(15.15, 24.3, 1.25, 3, 2.8, 4.5), E(18.4, 22.66, 1.05, 1.64, 1.65, 3.3))
)
head += hull(E(3, 45, 1.6, 3.6, 2.9, 3.3), E(4.2, 48.85, 1.3, 1.54, 1.6, 3.35))
head += pair(E(9.5, 37.8, 9.1, 3.78, 3.15, 5.72))
# A raised blue orbital rim, partially hooded eyes and a broad rounded jaw.
mask = pair(E(5.54, 32.55, 13.25, 7.59, 7.16, 4.69)) + E(0, 31.1, 14, 11.35, 6.22, 4.45)
eyes = pair(E(5.76, 32.74, 16.4, 4.49, 4.14, 3.42, -9))
pupils = pair(E(5.42, 32.99, 18.94, 2.64, 2.78, 1.33, -12))
glint = pair(E(4.68, 33.92, 19.91, 0.64, 0.64, 0.5))
brows = pair(
    bunch(
        [
            (3.7, 38.08, 16.66, 11.95, 35.55, 13.9, 2.18, 2.55, 1.36, 0.12),
            (3.3, 38.75, 16.22, 10.95, 38.55, 13.96, 1.79, 2.21, 1.1, 0.1),
        ]
    )
    + E(3.17, 38.1, 16.36, 2.95, 1.98, 2.59, 15)
)
muzzle = hull(*[E(i * 7.5, 26.12, 16, 5.65, 5.07, 4.65) for i in [-1, 1]])
muzzle += E(0, 27.97, 18, 12.42, 3.16, 4.1)
muzzle += E(0, 23.61, 17.19, 11.75, 2.93, 3.63)
nose = hull(*[E(i * 1.37, 30.66, 20.39, 2.2, 1.84, 2.21) for i in [-1, 1]]) - pair(
    E(1.42, 30.04, 22.43, 0.73, 0.68, 1.18)
)


def lip(x):
    y = 24.44 + 0.0165 * x * x
    z = max(
        16
        + 4.65
        * np.sqrt(1 - ((y - 26.12) / 5.07) ** 2 - (max(0, abs(x) - 7.5) / 5.65) ** 2),
        18 + 4.1 * np.sqrt(max(0, 1 - (x / 12.42) ** 2 - ((y - 27.97) / 3.16) ** 2)),
        17.19
        + 3.63 * np.sqrt(max(0, 1 - (x / 11.75) ** 2 - ((y - 23.61) / 2.93) ** 2)),
    )
    return x, y, z - 0.23, 0.51


smile = stroke([lip(x) for x in np.linspace(-10.65, 10.65, 29)])
fangs = pair(
    hull(
        E(7.33, 24.77, 20.14, 1.25, 0.99, 1.28), E(7.58, 26.4, 20.84, 0.58, 0.66, 0.72)
    )
)
# Sloped shoulders meet the beard. Leave an open armpit below the shoulder.
chest = U(
    E(0, 6, 2.2, 15.2, 12, 10.95),
    E(0, 9, 4.3, 17.25, 8.5, 9.35),
    E(0, 2, 2, 14.1, 9, 10.2),
)
chest += pair(
    bunch(
        [
            (4, 7.4, 10.2, 8, 0.75, 10.35, 3.45, 2.9, -1.2),
            (9.7, 8.9, 9.8, 14.5, 3.45, 8.3, 3.51, 3, -1.23),
            (11.5, 8.5, 8, 16.4, 5.2, 6.4, 2.65, 3.25, -0.62),
            (1.6, 6.8, 10.73, 3.75, 1.58, 11.5, 2.74, 2.7, -0.66),
        ]
    )
)
chest = joint(chest, *waist, True, 0.127)
cap = U(
    E(19.9, 9, 2.2, 6.93, 6.08, 8.4),
    E(21.5, 5.7, 1.2, 6.17, 9.7, 9.3),
    E(16.4, 10.25, 2.75, 7.35, 4.8, 7.76),
)
cap += bunch(
    [
        (19.5, 12.5, 6.7, 26.3, 8.12, 4.4, 3.02, 3.1, 0.76),
        (19.4, 10.2, 7.55, 24, 6.3, 8, 3, 3.15, 0.85),
        (23.7, 10.4, 5.6, 27.36, 6.8, 4.4, 2.64, 3, 0.56),
    ]
)
chest += pair(joint(cap, *shoulder, True))
# The waist bell, short torso locks and the smooth rounded belly.
belly = U(
    E(0, -7.4, 2, 12.08, 14.45, 10.5),
    E(0, -17.3, 2.6, 13.85, 13.4, 10.76),
    E(0, -16.47, 6.1, 11.45, 11.5, 9.65),
)
belly += pair(
    bunch(
        [
            (7.7, -3.2, 8.1, 9.63, -10.17, 9.26, 3, 3.57, 0.59),
            (4.55, -3.18, 10.26, 6.48, -11, 11.8, 3.28, 3.65, 0.93),
            (2, -3.21, 10.41, 3.48, -9.97, 12.75, 2.86, 3.67, 0.12),
        ]
    )
)
belly += fur(-0.9, -3.36, 10.17, 0.83, -10.82, 12.15, 3.67, 4, 0.42)
belly += pair(
    bunch(
        [
            (2.8, -6.83, 12.37, 4.61, -11.88, 13.48, 2.37, 2.45, 0.62),
            (6.75, -6.71, 10.85, 8.58, -11.24, 10.86, 2.29, 2.9, -0.31),
        ]
    )
)
belly = joint(belly, *waist, False, 0.127)
# Build both hip forks from separate halves.
belly = pair(joint(belly.trim_by_plane((1, 0, 0), 0), *hip, True, 0.14))
# Forearm tapers towards the elbow and flares over the wrist.
arm = hull(E(21.72, 3, 1.21, 5.88, 7.85, 9.26), E(29.2, -14, 1.08, 6.68, 7.9, 9.08))
arm += bunch(
    [
        (23, 0.4, 8.12, 25.4, -4.7, 8.94, 2.67, 3.1, 0.86),
        (27.3, -6.4, 8.34, 34.42, -11.75, 8.43, 2.98, 3.43, -0.95),
        (22.56, -5.7, 7.35, 22.83, -11.7, 7.01, 2.45, 2.97, 0.66),
        (22.6, 0.92, 7.5, 24.15, -6.4, 7.55, 3, 2.75, 0.87),
        (23.25, -0.16, 5.35, 29.56, -4.4, 4.7, 3.13, 3.16, -0.23),
        (22.85, -4.72, 6.39, 23.83, -12.2, 6.15, 3, 3.12, -0.86),
        (25.5, -4.3, 7.37, 31.48, -10.3, 7.26, 3.71, 3.48, -0.52),
        (28.1, -6.68, 5.77, 35.7, -12.07, 3.2, 3.94, 3.65, -0.82),
        (26.4, -9.45, 7.92, 27.56, -15.2, 6.81, 3.26, 3.15, 0.36),
        (29.85, -10.25, 7.61, 33.91, -14.85, 6.22, 3.38, 3.4, -0.81),
    ]
)
arm = joint(joint(arm, *shoulder, False), *wrist, True)
# Relaxed, edge-on hand with individual curved fingers, then a separate thumb.
hand = hull(
    E(29.38, -16.43, 1.4, 5.44, 6.38, 8.67), E(32.25, -25, 2.9, 4.03, 5.02, 6.82)
)
for i in range(4):
    x = 34.55 - i * 1.55
    z = 1.38 + i * 1.98
    hand += stroke(
        [
            (x - 0.99, -23, z, 2.46),
            (x, -28, z, 2.16),
            (x - 0.42, -32.3 + i * 0.22, z + 0.22, 1.89),
            (x - 1.61, -34.87 + abs(i - 1) * 0.84, z + 0.28, 1.45),
        ]
    )
hand += stroke(
    [
        (28.8, -22.6, 5.4, 2.44),
        (27.44, -25.9, 5.94, 2.2),
        (26.53, -28.4, 6.19, 1.9),
        (26.92, -30.21, 6.04, 1.51),
    ]
)
hand = joint(hand, *wrist, False)
# Short furry breeches and cuffs.
thigh = U(E(7.62, -30.8, 1.65, 6.87, 12.25, 9.18), E(7.68, -30.8, 3.2, 6.58, 9.6, 8.13))
thigh += bunch(
    [
        (7.34, -29, 8.9, 3.53, -34.03, 8.52, 2.98, 3.17, -0.47),
        (6.65, -28.28, 8, 2.16, -34.45, 5.81, 2.67, 3, -0.53),
        (7, -29.35, 8.46, 10.02, -35.8, 7.37, 3.48, 3.1, -1),
        (11.24, -30.13, 5.2, 14.32, -34.42, 4.16, 2.7, 3.4, -0.74),
    ]
)
thigh = joint(joint(thigh, *hip, False, 0.14), *knee, True)
shin = hull(E(7.6, -37.8, 1.2, 6.32, 7.86, 9.2), E(8.13, -44.65, 1.12, 6.8, 5.76, 8.24))
shin += bunch(
    [
        (5.84, -41.4, 7, 2.22, -47, 6.2, 2.34, 3, 0.02),
        (7.1, -41.7, 7.9, 8.88, -48.26, 7.19, 3.42, 3.34, 0.36),
        (11.12, -42.75, 7.2, 17.5, -51.3, 5.7, 3.75, 3.58, -0.4),
        (12.9, -44.81, 5.2, 20.5, -50.39, 4.09, 2.95, 3.32, -0.11),
    ]
)
shin = joint(shin, *knee, False)
# Fan out from the heel with a large leading toe and four descending toenails.
foot = hull(E(8.5, -48.2, 1.24, 6.84, 4.65, 6.32), E(21.76, -51, 1.3, 7.69, 4.83, 5.51))
nails = []
for i, (x, y, r) in enumerate(
    [
        (18.36, -56.59, 3.18),
        (23.15, -55.53, 2.56),
        (26.81, -54.42, 2.21),
        (29.43, -52.67, 1.95),
        (31.06, -50.18, 1.69),
    ]
):
    foot += hull(
        E(x - 5.12, y + 3.21, 1.61, r * 1.23, r, 4.48),
        E(x, y, 1.46, r, r * 0.97, r * 1.04),
    )
    nails.append(E(x + 0.45, y - 0.9, 1.46 + r * 0.95, r * 0.54, r * 0.42, 0.66, 17))
foot += hull(
    E(18.5, -53.5, 2.08, 5.8, 4.86, 4.1), E(26.65, -51.74, 1.8, 4.13, 3.59, 3.4)
)
foot = bed(foot)
nails = U(*nails)
parts = {}


def layers(base, stack):
    seen = M()
    for name, col, obj in stack:
        obj = bed(obj)
        parts[name] = (col, obj - seen)
        seen += obj
    parts["Coat"] = (4, bed(base) - seen)


mask -= E(0, 32, 3.55, 15.41, 14.2, 12.44)
muzzle -= E(0, 24.4, 3, 16.12, 10.74, 11.73)
pupils -= pair(E(5.76, 32.74, 16.4, 3.95, 3.53, 2.96, -9))
layers(
    U(head, chest, belly, pair(arm), pair(thigh), pair(shin)),
    [
        ("Spark", 4, glint),
        ("Iris", 3, pupils),
        ("Tusks", 4, fangs),
        ("Grin", 3, smile),
        ("Nose", 3, nose),
        ("Brows", 4, brows),
        ("Muzzle", 1, muzzle),
        ("Eyes", 4, eyes),
        ("Face", 1, mask),
        ("Hands", 1, pair(hand)),
        ("Nails", 4, pair(nails)),
        ("Feet", 1, pair(foot - shin)),
    ],
)
if __name__ == "__main__":
    data = {}
    for n, (c, o) in parts.items():
        m = mesh(o)
        print(n, o.status(), len(o.decompose()), round(o.volume(), 2))
        data[n] = [c, m.vertices.tolist(), m.faces.tolist()]
    json.dump(data, open("yeti.json", "w"))
    whole = U(
        head,
        chest,
        belly,
        pair(arm),
        pair(hand),
        pair(thigh),
        pair(shin),
        pair(foot),
        pair(nails),
        glint,
        pupils,
        fangs,
        smile,
        nose,
        brows,
        muzzle,
        eyes,
        mask,
    )
    whole = bed(whole)
    whole = U(*(p for p in whole.decompose() if p.volume() > 0.001))
    print(
        "pieces",
        [
            (round(m.volume(), 3), np.round(m.bounding_box(), 1).tolist())
            for m in whole.decompose()
            if abs(m.volume()) > 0.001
        ],
    )
    tm.util.concatenate(
        [p for p in mesh(whole).split(only_watertight=False) if p.volume > 0.001]
    ).export("Yeti V3.stl")
