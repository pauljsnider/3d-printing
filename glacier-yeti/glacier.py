"""Glacier. Original face-up hinged figurine, dimensions in millimeters."""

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


def lock(x, y, z, u, v, w, r, thick=None, bend=0):
    # Rounded root, swept ridge, curled tip. True volumetric locks of hair.
    thick = thick or r * 0.75
    dx, dy = u - x, v - y
    d = np.hypot(dx, dy)
    nx, ny = -dy / d, dx / d
    rings = []
    for t, g in [
        (-0.31, 0.09),
        (-0.27, 0.48),
        (-0.17, 0.83),
        (0, 1),
        (0.21, 1.04),
        (0.42, 0.94),
        (0.62, 0.73),
        (0.8, 0.48),
        (0.94, 0.26),
        (1, 0.14),
        (1.02, 0.045),
    ]:
        a = bend * sin(pi * t)
        q = z + (w - z) * t + thick * 0.29 * sin(pi * t)
        rings.append(
            [
                (
                    x + t * dx + nx * (a + r * g * cos(phi)),
                    y + t * dy + ny * (a + r * g * cos(phi)),
                    q + thick * g * sin(phi) * (1 + 0.055 * cos(6 * phi)),
                )
                for phi in np.arange(24) * pi / 12
            ]
        )
    return loft(rings)


def stroke(points):
    beads = [E(x, y, z, r, r, r) for x, y, z, r in points]
    return U(*(M.batch_hull([a, b]) for a, b in zip(beads, beads[1:])))


def hinge(x, y, upper):
    # Transverse pin, clevis and eye. Outer knuckles on the upper segment.
    def ax(radius, width, xx=0, segments=48):
        return (
            M.cylinder(width, radius, radius, segments, True)
            .rotate((0, 90, 0))
            .translate((xx, 0, 4.15))
        )

    if upper:
        lug = pair(ax(4.65, 3.05, 4.675) + B(4.675, 3.65, 4, 3.05, 7.3, 8))
        pin = ax(1.72, 8, 0, 8)
        part = lug + pin
    else:
        part = (ax(4.65, 5.25) + B(0, -3.65, 4, 5.25, 7.3, 8)) - ax(2.28, 8)
    return bed(part).translate((x, y, 0))


def segment(s, top=None, bottom=None):
    # Recess the sculpt as it approaches the knuckles.
    for axes, sign in [(top, -1), (bottom, 1)]:
        if not axes:
            continue
        y = axes[0][1]
        s = s.trim_by_plane((0, sign, 0), sign * y + 5.18)
        s = s.trim_by_plane((0, sign, -0.52), sign * y + 1)
        for x, j in axes:
            s += hinge(x, j, sign == 1)
    return bed(s)


shoulder = (23, 3)
wrist = (30, -17)
waist = (0, -5)
hip = (7.45, -26)
knee = (7.45, -39)
# Hair and chin hang down over the chest.
head = U(
    E(0, 29, 3.8, 16.6, 16, 13.9),
    E(0, 22, 4, 17.3, 11, 11.6),
    E(0, 17, 4, 14.7, 10, 9.6),
)
for x, y, z, u, v, w, r, t, bend in [
    (12, 34, 6, 17, 28, 4, 4.4, 4.4, 1.7),
    (14, 30, 7, 18, 23, 5, 3.8, 4, 1.4),
    (14, 26, 7, 20, 20, 4.4, 3.8, 4, 1),
    (14, 22, 7, 21, 17, 4, 3.7, 3.6, -0.6),
    (12, 20, 7, 19.7, 13, 4.8, 4, 3.5, -0.7),
    (11, 18, 8, 16.8, 10.4, 6, 3.7, 3.7, 0.3),
    (10, 19, 10, 13.6, 9.7, 10.6, 3.75, 4, 1.1),
    (7.4, 19, 11.6, 9.6, 8.1, 11.5, 3.6, 3.75, 1.2),
    (4.2, 18.8, 12.2, 4.7, 7.5, 11.2, 3.1, 3.9, 0.85),
    (12, 24, 10, 17, 16.3, 8.5, 2.6, 3, 0.35),
]:
    head += pair(lock(x, y, z, u, v, w, r, t, bend))
head += lock(0, 19, 12, 1.3, 6.2, 11, 3.55, 4.3, -0.52)
head += pair(lock(3.6, 18.5, 14.5, 2.1, 10.7, 15, 2.3, 2.65, 0.77))
head += pair(lock(8.2, 19.7, 14, 6.45, 11.6, 13.9, 2.45, 2.75, 0.88))
head += pair(lock(11.4, 21.5, 12.8, 14.3, 14, 12.4, 2.6, 2.7, 0.53))
head += pair(lock(14.35, 26.5, 9.1, 19.8, 21.9, 7.8, 2.35, 2.75, -0.4))
for x, y, z, u, v, w, r, b in [
    (-9, 36, 6, -10, 43, 4, 3.65, 0.7),
    (-6, 38, 6, -2.8, 46.5, 4.7, 4, 1.1),
    (-2.6, 38, 8, 3.2, 49, 5, 4.7, 0.2),
    (3, 38, 7, 9.7, 46.6, 4, 4.1, 1),
    (8, 36, 6, 13.5, 43.6, 4, 3.7, 0.2),
    (-6, 36, 11, 1.7, 45.2, 10.5, 3.3, 0.45),
    (0, 37, 11.5, 7.8, 45.8, 9.6, 3.6, -0.3),
    (6, 36, 10, 12, 41, 8, 3.1, 0.4),
]:
    head += lock(x, y, z, u, v, w, r, 3.3, b)
# Back the swept crown with rounded roots on the build plate.
head += M.batch_hull([E(4, 40, 1, 4, 3, 4), E(8, 45, 1.6, 1.8, 1.82, 3.3)])
head += M.batch_hull([E(-2, 40, 1, 4.2, 3.6, 4), E(2, 46, 1.6, 2.15, 2.7, 3.7)])
# Face, arched brows, projecting lower muzzle and two lower teeth.
mask = pair(E(5.48, 30, 14.15, 7.35, 7.4, 4.25)) + E(0, 29, 14.3, 11.8, 6.9, 4.5)
eyes = pair(E(5.5, 30.2, 17.25, 4.87, 4.85, 3.35))
pupils = pair(E(5.05, 30.1, 19.78, 2.63, 2.73, 1.41))
glint = pair(E(4.26, 31.05, 20.74, 0.76, 0.76, 0.59))
brows = pair(
    lock(5, 36.05, 17.25, 11.7, 34.4, 15.6, 2.12, 2.45, 1.15)
    + E(3.8, 35.94, 17.4, 3.85, 2, 2.02, 12)
)
muzzle = U(
    E(0, 23.5, 17.2, 13.35, 5.35, 4.4),
    E(0, 25.25, 18.85, 12.35, 3.26, 3.53),
    E(0, 21.32, 17.5, 11.55, 3.03, 3.75),
)
nose = E(0, 28.1, 20.66, 3.63, 1.99, 2.32) - pair(E(1.57, 27.7, 22.8, 0.67, 0.53, 0.85))


def lip(x):
    y = 21.8 + 0.019 * x * x
    z = 17.2 + 4.4 * np.sqrt(1 - (x / 13.35) ** 2 - ((y - 23.5) / 5.35) ** 2)
    z = max(
        z,
        18.85
        + 3.53 * np.sqrt(max(0, 1 - (x / 12.35) ** 2 - ((y - 25.25) / 3.26) ** 2)),
    )
    return float(x), y, z - 0.08, 0.55


smile = stroke([lip(x) for x in np.linspace(-10.6, 10.6, 27)])
fangs = pair(
    M.batch_hull(
        [E(7.2, 21.8, 20.65, 1.23, 1.01, 1.35), E(7.6, 23.47, 21.18, 0.45, 0.55, 0.61)]
    )
)


# Hood over each horizontal pin, bridged between the two cheeks of the fork.
def hood(x, y, width=6.8, height=13, sweep=0):
    a = E(0, 4, 5, width, 7.6, height - 5)
    t = U(
        *(
            lock(
                k * width * 0.57,
                4,
                height - 2,
                k * width * 0.73 + sweep,
                (-0.75 if k else -1.4),
                10.8,
                width * 0.39,
                2.42,
                k * 0.28,
            )
            for k in (-1, 0, 1)
        )
    )
    skin = (a + t).trim_by_plane((0, 0, 1), 9.45)
    # Supports either side of the narrow central bridge.
    cheeks = (a - B(0, 0, 0, 6.32, 22, 25)).trim_by_plane((0, 1, 0), 0.05)
    cheeks += B(0, 5.9, 7, 10, 1.35, 6.8)
    return bed(skin + cheeks).translate((x, y, 0))


def lower(x, y, width=6.4, thick=10):
    a = E(0, -6.3, 1, width, 5.5, thick - 1)
    a = a - M.cylinder(34, 5.2, 5.2, 64, True).rotate((0, 90, 0)).translate(
        (0, 0, 4.15)
    )
    return bed(a.trim_by_plane((0, -1, -0.48), 0.35)).translate((x, y, 0))


# Wide trapezius, smaller torso below the beard.
chest = U(
    E(0, 8, 2, 16, 12, 10),
    E(0, 6, 2.7, 15.4, 8, 10),
    pair(E(16.5, 11, 2.2, 12.6, 6.8, 8.5)),
)
for x in [3, 8, 12]:
    chest += pair(lock(x, 7, 9, x + 2, 1.2, 7.9, 3.5, 2.65, 0.6))
chest += pair(lock(22, 14, 5, 29, 9, 3, 3.8, 3.6, 1))
chest = segment(chest, bottom=[waist])
chest = chest - B(27, 1, 10, 19, 14.4, 25) - B(-27, 1, 10, 19, 14.4, 25)
chest += pair(hinge(*shoulder, True) + hood(*shoulder, 7.25, 12.9, 1.2))
chest += hood(*waist, 12.8, 13.3)
chest += pair(E(11.3, 5, 3.1, 6.1, 8.4, 7.9))
chest += pair(lock(18, 12.6, 7, 24.7, 6.4, 10, 4.1, 3.35, 1.3))
chest += pair(lock(12, 9.4, 9.4, 17, 2.4, 9.4, 3, 2.8, 0.4))
belly = segment(
    U(
        E(0, -14.8, 2, 13.15, 12.2, 10.2),
        E(0, -16, 6, 10.8, 10, 8.2),
        pair(lock(8, -10, 5, 12, -19, 4, 3.1, 3.2, 0.8)),
    ),
    top=[waist],
    bottom=[hip, (-hip[0], hip[1])],
)
arm = segment(
    U(
        E(26, -7, 1.4, 6.45, 12, 8, -21),
        E(28, -10, 2, 7.4, 9, 8, -20),
        lock(24, -5, 6, 23, -12.4, 4.5, 3.25, 3, 0.5),
        lock(27, -5, 7, 29, -12.7, 6.3, 3.9, 3.1, 0.5),
        lock(30, -6, 4, 35, -12.6, 3, 3.5, 3.4, 0.6),
    ),
    top=[shoulder],
    bottom=[wrist],
)
hand = U(E(31, -26, 2, 5.1, 7.5, 6, -8), E(27, -25.9, 3.1, 2.4, 5.55, 3.57, -23))
for i in range(4):
    hand += E(
        28.1 + i * 2.42,
        -30.25 + 0.34 * i,
        2.35,
        1.68,
        6.1 - abs(i - 1) * 0.63,
        3.65,
        5 - i * 2,
    )
hand = segment(hand, top=[wrist])
thigh = segment(
    U(E(7.45, -32.6, 1.6, 6.99, 7.8, 9), B(7.45, -32.5, 3, 12.3, 5, 6)),
    top=[hip],
    bottom=[knee],
)
shin = segment(
    U(
        E(7.7, -46, 1, 6.95, 7.2, 8.75),
        lock(6, -45, 6, 4, -51, 5, 3, 2.6, 0.2),
        lock(10, -45, 6, 13, -51, 5.4, 3.2, 3, 0.25),
        lock(8, -45, 6.7, 9, -52, 6.5, 3, 3, 0.45),
    ),
    top=[knee],
)
belly += lower(*waist, 11.9, 12) + pair(hood(*hip, 6.94, 12.2))
belly += bed(E(0, -16, 4.25, 11.2, 7.7, 9.7))
arm += lower(*shoulder, 6.25, 10.3) + hood(*wrist, 7.1, 12.75)
arm += (
    bed(E(26.9, -7.75, 2.1, 6.8, 8.05, 8.5, -21))
    .trim_by_plane((0, -1, -0.48), -2.6)
    .trim_by_plane((0, 1, 0), -11.8)
)
hand += lower(*wrist, 5.3, 8.5)
thigh += lower(*hip, 6.6, 10.3) + hood(*knee, 6.94, 12.4)
shin += lower(*knee, 6.5, 9.7)
shin += lock(8, -46.8, 8.6, 6, -52.1, 8, 3.4, 2.7, 0.55) + lock(
    10.4, -46.9, 7.5, 15, -51.8, 6.25, 3.2, 2.75, 0.15
)
foot = E(11.1, -51.45, 1.4, 10.67, 5.05, 5.2, 16)
for i in range(5):
    foot += E(
        7.3 + 3.75 * i,
        -55.6 + i * 0.96,
        2,
        3.35 - 0.29 * i,
        5.4 - 0.54 * i,
        5.3 - 0.43 * i,
        21,
    )
foot = bed(foot)


# Shape the organic cuffs around the hinge clearance envelopes.
def clear(s, x, y, upper):
    if upper:
        cutter = B(x, y - 4.9, 3.7, 6.32, 20.2, 11.5)
        # Keep the axle. Limit the side cheeks to a round arc.
        side = B(x, y - 5, 3.7, 13.34, 10, 11.5) - M.cylinder(
            16, 4.65, 4.65, 64, True
        ).rotate((0, 90, 0)).translate((x, y, 4.15))
        return (s - cutter - side) + hinge(x, y, True)
    cylinder = (
        M.cylinder(14, 5.21, 5.21, 64, True).rotate((0, 90, 0)).translate((x, y, 4.15))
    )
    cutter = B(x, y + 6.25, 8, 14, 13, 20)
    return (s - cylinder - cutter) + hinge(x, y, False)


chest += pair(lock(4, 4.65, 11, 7.3, 0.3, 11.3, 2.35, 2.4, 0.1))
chest += pair(lock(12, 7.5, 10.8, 14.8, 3.4, 10.6, 2.35, 2.5, 0.25))
chest += pair(lock(21, 11.1, 9.6, 27.6, 7.2, 9.55, 2.75, 2.8, 0.75))
chest += pair(lock(6, 9, 10, 9, 1.8, 11.6, 3.1, 2.45, 0.4))
chest += pair(lock(11, 8, 9.5, 14, 1.7, 9.1, 2.8, 2.75, -0.25))
for x, y in [shoulder, (-23, 3), waist]:
    chest = clear(chest, x, y, True)
arm += lock(24, -4, 6, 28, -13, 9, 3.8, 3.1, -1.4) + lock(
    27, -6, 6, 33, -12, 7, 3.7, 3.35, -0.85
)
arm += bed(E(26.8, -7.7, 3.1, 6.1, 8.5, 6.3, -27))
arm += lock(24.5, -6, 8, 27.9, -11, 9.9, 2.69, 2.4, -0.8)
arm += lock(28.8, -6.85, 7.4, 34.3, -11.8, 8.35, 2.8, 2.65, 0.5)
arm = clear(clear(arm, *wrist, True), *shoulder, False)
hand = clear(hand, *wrist, False)
belly += bed(E(0, -16.9, 7.25, 10.55, 7.35, 8.5))
belly = clear(belly, *waist, False)
belly = belly.trim_by_plane((0, -1, -0.53), 5.8) + hinge(*waist, False)
for x, y in [hip, (-hip[0], hip[1])]:
    belly = clear(belly, x, y, True)
thigh = clear(clear(thigh, *knee, True), *hip, False)
thigh = thigh.trim_by_plane((0, -1, -0.51), 26.5) + hinge(*hip, False)
shin = clear(shin, *knee, False)


# Keep color volumes disjoint, with the topmost details taking priority.
def layers(base, stack):
    seen = M()
    for name, col, obj in stack:
        obj = bed(obj)
        parts[name] = (col, obj - seen)
        seen += obj
    parts["Coat"] = (4, bed(base) - seen)


# Preserve a colored skin while assigning deep overlaps to the underlying body.
mask = mask - (E(0, 29, 3.8, 15.85, 15.25, 13.15) + E(0, 22, 4, 16.55, 10.25, 10.85))
muzzle = muzzle - E(0, 22, 4, 16.55, 10.25, 10.85)
pupils -= pair(E(5.5, 30.2, 17.25, 4.17, 4.15, 2.65))
nose -= E(0, 25.25, 18.85, 11.65, 2.56, 2.83)
parts = {}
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
        ("Feet", 1, pair(foot - shin)),
    ],
)
if __name__ == "__main__":
    data = {}
    for n, (c, o) in parts.items():
        m = mesh(o)
        print(n, o.status(), len(o.decompose()), round(o.volume(), 2))
        data[n] = [c, m.vertices.tolist(), m.faces.tolist()]
    json.dump(data, open("glacier.json", "w"))
    whole = U(*(p for c, p in parts.values()))
    print(
        "pieces",
        [
            (round(m.volume(), 2), np.round(m.bounding_box(), 1).tolist())
            for m in whole.decompose()
            if abs(m.volume()) > 0.001
        ],
    )
    mesh(whole).export("Glacier.stl")
