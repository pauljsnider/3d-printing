"""Snowcap, a palm-sized print-in-place snow monster. Millimeters, face up."""

import manifold3d as md, numpy as np, trimesh as tm, math, json

M = md.Manifold


def union(*p):
    return M.batch_boolean(list(p), md.OpType.Add)


def ball(x, y, z, a, b, c, angle=0):
    return M.sphere(1, 48).scale((a, b, c)).rotate((0, 0, angle)).translate((x, y, z))


def box(x, y, z, a, b, c):
    return M.cube((a, b, c), True).translate((x, y, z))


def disk(x, y, z, r, h):
    return M.cylinder(h, r, r, 64).translate((x, y, z))


def slab(path, z, h):
    return (
        md.CrossSection(
            [
                path
                if sum(
                    p[0] * q[1] - q[0] * p[1] for p, q in zip(path, path[1:] + path[:1])
                )
                > 0
                else path[::-1]
            ]
        )
        .extrude(h)
        .translate((0, 0, z))
    )


def oval(x, y, a, b, z, h):
    return disk(0, 0, z, 1, h).scale((a, b, 1)).translate((x, y, 0))


def tuft(x, y, u, v, r, z=3.2):
    return M.batch_hull(
        [ball(x, y, z, r, r, r * 0.65), ball(u, v, z * 0.68, 1.45, 1.45, 1.45)]
    )


def crop(s, h=8):
    return s ^ box(0, 0, h / 2, 150, 150, h)


def pair(s):
    return s + s.mirror((1, 0, 0))


def place(s, x, y, a):
    return s.rotate((0, 0, a)).translate((x, y, 0))


def barrel(g):
    # Broad middle traps each pin in the axial direction.
    return md.CrossSection(
        [
            (0, -1),
            (3.45 + g, -1),
            (3.45 + g, 1.7),
            (4.65 + g, 3.3),
            (4.65 + g, 4.1),
            (3.45 + g, 5.7),
            (3.45 + g, 8),
            (0, 8),
        ]
    ).revolve(72)


def socket():
    return (
        disk(0, 0, 0, 6.95, 7.4)
        - barrel(0.52)
        - slab([(0, 0), (-10, -11), (10, -11)], -1, 10)
    )


def peg():
    return crop(barrel(0), 7.4) + box(0, -6, 3.7, 3.1, 7, 7.4)


# Rounded crown and swept locks framing a heart-shaped mask.
body = union(
    ball(0, 24, 1.6, 21, 17, 7.7),
    ball(0, -5, 1.3, 15, 16, 6.6),
    ball(0, -7, 2, 11, 11, 6),
    ball(0, 23, 2, 17, 13, 9),
)
body += ball(0, 28, 1.6, 19.6, 14, 6.6)
for x, y, u, v, r, z in [
    (15, 31, 20, 24, 5.5, 3.6),
    (16, 26, 22, 18, 5.3, 3.8),
    (15, 20, 20, 13, 5.2, 4.2),
    (12, 15, 15, 9.6, 5, 4.2),
    (7, 13, 8, 6, 4.8, 4.5),
    (10, 0, 14, -6, 3.8, 3),
    (10, -6, 13, -11, 3.8, 3),
]:
    body += pair(tuft(x, y, u, v, r, z))
body += tuft(0, 12, 0, 4, 5.5, 4.5)
for x, y, u, v, r in [(-10, 36, -7, 42, 4.7), (-4, 38, 2, 46, 5.4), (4, 37, 9, 43, 5)]:
    body += tuft(x, y, u, v, r, 4.5)
body += pair(
    M.batch_hull(
        [
            ball(15, 34, 1.5, 4, 4, 5),
            ball(18, 38, 1, 2.8, 3, 3.3),
            ball(19, 43, 1, 1.05, 1.3, 1.6),
        ]
    )
)
body += pair(ball(7, 33.7, 5.4, 6.6, 2.5, 2.65, 12))
# Raised belly medallion with an inset snow crystal.
body += ball(0, -6, 1.8, 10.3, 10.8, 6.5)
flake = union(
    *[
        (
            box(0, 3.35, 8, 1.22, 6.7, 2)
            + pair(place(box(0, 0, 8, 1.1, 3.55, 2), 1.05, 4.45, -43))
        ).rotate((0, 0, k * 60))
        for k in range(6)
    ]
)
body -= flake.translate((0, -6, 0))
body += pair(ball(14, 2, 1, 7, 6, 6))
body += pair(ball(7, -15, 1, 7, 6, 5))
body = crop(body)
# Shoulders and hips share one bearing profile. Limbs point down the local Y axis.
axes = [(21, 2, 26), (8, -19, 10)]
parts = {}
for i, (x, y, a) in enumerate(axes):
    cut = disk(0, 0, -1, 6.94, 12) + slab([(0, 0), (-23, -25), (23, -25)], -1, 12)
    body -= pair(place(cut, x, y, a))
    body += pair(place(socket(), x, y, a))
    limb = peg()
    if i == 0:
        limb += ball(0, -16, 1, 6.6, 8.3, 6.9)
        for k in (-1, 1):
            limb += tuft(k * 3, -17, k * 6.6, -23, 3.6, 3.6)
        limb += tuft(0, -18, 0, -25, 4.2, 4.5)
        limb += ball(0, -27, 1, 6, 7.2, 9)
        pad = oval(0, -26.5, 3.65, 2.55, 8, 0.6)
        for j in range(3):
            limb += ball((j - 1) * 3.05, -31 + (j - 1) ** 2, 1, 2.35, 4.3, 8.9)
            pad += oval((j - 1) * 2.85, -31.6 + (j - 1) ** 2 * 0.48, 1.06, 1.33, 8, 0.6)
        limb += ball(-4, -26, 1, 3.3, 4.4, 6.3, -30)
    else:
        limb += ball(0, -15, 1, 6.7, 7.1, 6.8)
        for k in (-1, 1):
            limb += tuft(k * 2, -14, k * 6, -20, 3.8, 3.5)
        limb += tuft(0, -14, 0, -21, 4.6, 4.6)
        limb += ball(1, -23, 1, 8.7, 6.9, 9.4)
        pad = oval(1, -22, 4.6, 2.33, 8, 0.6)
        for j in range(4):
            q = -4.4 + 3.7 * j
            limb += ball(q, -26 + j * 0.47, 1, 2.95, 4.9, 9)
            pad += oval(q, -26.8 + j * 0.34, 1.34, 1.32, 8, 0.6)
    limb = crop(limb)
    pad = pad ^ (crop(limb, 8).translate((0, 0, 0.61)))
    for sign in [1, -1]:
        for name, s in [("Snow", limb), ("Pad", pad)]:
            v = place(s, x, y, a)
            parts[f"{name}{i}_{sign}"] = (
                4 if name == "Snow" else 1,
                v if sign == 1 else v.mirror((1, 0, 0)),
            )
# Mask, raised eyes and two little tusks.
mask = union(pair(oval(5, 26, 8, 7.5, 8, 0.6)), oval(0, 21, 13, 6.8, 8, 0.6))
body += mask.hull().translate((0, 0, -0.6)).hull() + mask.hull().translate((0, 0, -1.2))
body += M.batch_hull([mask.hull().translate((0, 0, -0.6)), oval(0, 24, 11, 8, 3, 1)])
eyes = pair(oval(5.4, 26.4, 4.1, 4.45, 8.6, 0.6))
pupils = pair(oval(4.85, 26, 2.38, 2.66, 9.2, 0.6))
nose = oval(0, 22, 2.45, 1.45, 8.6, 1.2)
smile = union(
    *[disk(x, 17.7 + 0.033 * x * x, 8.6, 0.61, 1.2) for x in np.linspace(-8, 8, 35)]
)
teeth = pair(
    slab([(4.75, 19.25), (7.15, 20.05), (6.55, 17.35), (5.8, 17.25)], 8.6, 0.6)
)
# Stack three separate color bands above the fur. No black in the white eye layers.
smile -= teeth


def band(s, z):
    return s ^ box(0, 0, z + 0.3, 120, 120, 0.6)


parts.update(
    Underlay=(4, band(nose + smile, 8.6)),
    Coat=(4, body),
    Mask=(1, mask),
    Eyes=(4, eyes),
    Teeth=(4, teeth),
    Gaze=(3, pupils),
    Nose=(3, band(nose, 9.2)),
    Smile=(3, band(smile, 9.2)),
)


def mesh(v):
    m = v.to_mesh()
    return tm.Trimesh(m.vert_properties[:, :3], m.tri_verts, process=False)


if __name__ == "__main__":
    for n, (c, v) in parts.items():
        print(n, v.status(), len(v.decompose()), round(v.volume(), 2))
    whole = union(*(v for c, v in parts.values()))
    assert len(whole.decompose()) == 5 and mesh(whole).is_volume
    print("shells", [(round(m.volume(), 3)) for m in whole.decompose()])
    print(whole.bounding_box())
    for i, (x, y, a) in enumerate(axes):
        p = parts[f"Snow{i}_1"][1]
        obstacles = union(
            body,
            *(
                v
                for n, (c, v) in parts.items()
                if n.startswith("Snow") and n != f"Snow{i}_1"
            ),
        )
        for j in range(-18, 19):
            assert (
                place(p.translate((-x, -y, 0)), x, y, j) ^ obstacles
            ).volume() < 1e-6, (i, j)
        print("Validated independent pivot through +/-18 degrees", i)
    mesh(whole).export("Snowcap.stl")
    json.dump(
        {
            n: [c, mesh(v).vertices.tolist(), mesh(v).faces.tolist()]
            for n, (c, v) in parts.items()
        },
        open("snow-mesh.json", "w"),
    )
