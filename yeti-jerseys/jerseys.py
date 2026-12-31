"""Two snap-on fan tops for the 115.19 mm Yeti V5. Coordinates in mm, +Z toward face."""

import json
from pathlib import Path

import manifold3d as md
import numpy as np
import trimesh as tm
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union as union

M = md.Manifold
here = Path(__file__).resolve().parent
base = here.parent / "yeti-v5"
FRONT = 18.6
BACK = -2.6
LATCH_X = 16.1
HOOK = 0.95
THICK = 1.35
SLOT_X = 15.8
WINDOW = (-15.8, -9.6)
TONGUE = (-15.45, -9.95)
names = ["Pasquatch 9", "Kelce 87"]


def mesh(obj):
    a = obj.to_mesh()
    return tm.Trimesh(a.vert_properties[:, :3], a.tri_verts, process=False)


def solid(t):
    return M(
        md.Mesh(np.asarray(t.vertices, dtype="f"), np.asarray(t.faces, dtype="uint32"))
    )


def cs(g):
    g = g.buffer(0)
    parts = [g] if g.geom_type == "Polygon" else g.geoms
    return md.CrossSection(
        [
            np.asarray(r.coords)[:-1]
            for p in parts
            for r in [orient(p, 1).exterior, *orient(p, 1).interiors]
        ]
    )


def slab(g, z0, z1):
    return cs(g).extrude(z1 - z0).translate([0, 0, z0])


def rect(x0, x1, y0, y1, z0, z1):
    return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate([x0, y0, z0])


def rail(xz, y0, y1):
    return slab(Polygon(xz), -y1, -y0).rotate((90, 0, 0))


def both(m):
    return m + m.mirror((1, 0, 0))


def line(coords, w):
    return LineString(coords).buffer(w / 2, cap_style="flat", join_style="mitre")


def reflect(p):
    return scale(p, -1, 1, origin=(0, 0))


def mirrored(p):
    return p.union(reflect(p))


def rounded(p, r):
    return p.buffer(-r, quad_segs=5).buffer(r, quad_segs=5)


# Angular collegiate lettering, on a six by ten grid. No external font files.
strokes = {
    "A": ["00 2a 4a 60", "14 54"],
    "C": ["67 69 5a 1a 09 01 10 50 61 63"],
    "E": ["6a 0a 00 60", "05 55"],
    "F": ["6a 0a 00", "05 55"],
    "H": ["00 0a", "60 6a", "05 65"],
    "I": ["0a 6a", "3a 30", "00 60"],
    "K": ["00 0a", "04 6a", "25 60"],
    "L": ["0a 00 60"],
    "N": ["00 0a 60 6a"],
    "P": ["00 0a 5a 69 66 55 05"],
    "Q": ["1a 5a 69 61 50 10 01 09 1a 2a", "33 70"],
    "R": ["00 0a 5a 69 66 55 05", "35 60"],
    "S": ["67 69 5a 1a 09 06 15 55 64 61 50 10 01 03"],
    "T": ["0a 6a", "3a 30"],
    "U": ["0a 01 10 50 61 6a"],
    "Y": ["0a 35 6a", "35 30"],
}


def letters(s, x, y, w, h, arc=0, ink=0.67):
    pitch = w / (len(s) + s.count(" ") * (-0.45))
    glyphs = []
    u = -w / 2
    for ch in s:
        if ch == " ":
            u += pitch * 0.55
            continue
        cx = u + pitch / 2
        u += pitch
        cy = y - arc * (cx / (w / 2)) ** 2
        glyph = union(
            [
                line(
                    [
                        (
                            int(k[0], 16) / 6 * (pitch - ink - 0.53),
                            int(k[1], 16) / 10 * (h - ink),
                        )
                        for k in part.split()
                    ],
                    ink,
                )
                for part in strokes[ch]
            ]
        )
        left, b, right, t = glyph.bounds
        glyph = scale(
            glyph,
            min(1, (pitch - 0.47) / (right - left)),
            h / (t - b),
            origin=(left, b),
        )
        left, b, right, t = glyph.bounds
        glyph = translate(glyph, -(left + right) / 2, -(b + t) / 2)
        glyph = rotate(
            glyph, np.degrees(np.arctan(-8 * arc * cx / w**2)), origin=(0, 0)
        )
        glyphs.append(translate(glyph, cx + x, cy))
    return union(glyphs)


def jersey_number(s, x, y, w, h):
    # Bevelled varsity numerals with open counters and a slab foot on the seven.
    n8 = Polygon(
        [
            (1.5, 0),
            (8.5, 0),
            (10, 1.5),
            (10, 7),
            (9, 8),
            (10, 9),
            (10, 14.5),
            (8.5, 16),
            (1.5, 16),
            (0, 14.5),
            (0, 9),
            (1, 8),
            (0, 7),
            (0, 1.5),
        ],
        [[(2.7, k), (7.3, k), (7.3, k + 3.7), (2.7, k + 3.7)] for k in [2.45, 9.85]],
    )
    n7 = Polygon(
        [
            (0, 16),
            (10, 16),
            (10, 13.7),
            (4.8, 2.4),
            (6, 2.4),
            (6, 0),
            (0.6, 0),
            (0.6, 2.4),
            (1.7, 2.4),
            (6.85, 13.4),
            (2.65, 13.4),
            (2.65, 11.85),
            (0, 11.85),
        ]
    )
    n9 = Polygon(
        [
            (0, 14.4),
            (1.6, 16),
            (8.4, 16),
            (10, 14.4),
            (10, 1.6),
            (8.4, 0),
            (1.6, 0),
            (0, 1.6),
            (0, 4),
            (2.8, 4),
            (2.8, 2.6),
            (7.2, 2.6),
            (7.2, 6.6),
            (1.6, 6.6),
            (0, 8.2),
        ],
        [[(2.8, 9.2), (7.2, 9.2), (7.2, 13.4), (2.8, 13.4)]],
    )
    shape = n9 if s == "9" else n8.union(translate(n7, 11.65, 0))
    return translate(
        scale(shape, w / shape.bounds[2], h / 16, origin=(0, 0)), x - w / 2, y - h / 2
    )


def pattern(front, fb):
    # Wide sleeve tops sweep above the hinge caps. Collar drops below the beard.
    top = (
        [(0, 2.9), (9.3, 9.4), (15.5, 11.7)]
        if front
        else [(0, 8.0), (6, 8.4), (11, 9.9), (16, 12.4)]
    )
    side = [
        (21.75, 17.55),
        (25.3, 16.77),
        (28.9, 13.94),
        (31.25, 9.75),
        (33.9, -1.8),
        (21, -5.9),
        (18.5, -3.1),
        (17.55, -4.25),
        (17.55, -17.5),
    ]
    hem = (
        [(16.6, -20.4), (0, -20.4)]
        if fb
        else [(16.4, -19.5), (12, -21.2), (6, -21.95), (0, -22.2)]
    )
    outline = top + side + hem
    p = Polygon(outline + [(-x, y) for x, y in outline[-2:0:-1]])
    return rounded(p.buffer(1.1).buffer(-1.1), 1.0)


def artwork(front, fb):
    collar = (
        [(-15, 11.5), (-9.3, 9.4), (0, 2.9), (9.3, 9.4), (15, 11.5)]
        if front
        else [(-15, 12), (-11, 9.9), (-6, 8.4), (0, 8), (6, 8.4), (11, 9.9), (15, 12)]
    )
    deco = [translate(line(collar, 1.16), 0, -1.52)]
    # The stripes cross the full width of each sleeve.
    stripe = line([(18, -4.56), (36, 1.16)], 1.12 if not fb else 1.85)
    deco.append(mirrored(stripe))
    if fb:
        deco += [
            rotate(
                jersey_number("87", sign * 25.2, 6.5, 8.1, 6.4),
                16 * sign,
                origin=(sign * 25.2, 6.5),
            )
            for sign in (-1, 1)
        ]
        if front:
            deco += [
                jersey_number("87", 0, -9, 23.8, 18.2),
                letters("KC", 12.7, 4.13, 5.18, 3.32, 0, 0.64),
            ]
        else:
            deco += [
                jersey_number("87", 0, -9.15, 23.8, 18.25),
                letters("KELCE", 0, 3.18, 20, 4.38, 0, 0.88),
            ]
    else:
        deco += [
            rotate(
                jersey_number("9", sign * 25.4, 6.6, 5.3, 7.8),
                16 * sign,
                origin=(sign * 25.4, 6.6),
            )
            for sign in (-1, 1)
        ]
        if front:
            deco += [
                letters("KANSAS CITY", 0, -2.34, 31.5, 4.7, 2.25, 0.70),
                jersey_number("9", 8.35, -12, 7.1, 10.3),
            ]
            deco += [
                Point(0, y).buffer(0.82, quad_segs=10)
                for y in [-6.35, -10.65, -14.95, -19.25]
            ]
        else:
            deco += [
                letters("PASQUATCH", 0, 3.02, 31.1, 4.35, 1.77, 0.74),
                jersey_number("9", 0, -10.43, 12.35, 17.95),
            ]
    d = union(deco)
    return d if front else reflect(d)


def latch():
    # Taper along insertion direction. The steeper return ramp catches under the lintel.
    a = LATCH_X
    b = a + THICK
    hook = rail(
        [
            (a, 17.3),
            (b, 17.3),
            (b, 2.0),
            (a + 0.18, 2.0),
            (a - HOOK, 3.38),
            (a - HOOK, 3.71),
            (a, 4.28),
        ],
        *TONGUE,
    )
    foot = rail(
        [(a - 0.98, 17.15), (b, 17.15), (b, 15.4), (a, 15.4), (a - 0.98, 16.45)],
        *TONGUE,
    )
    return hook + foot


def socket():
    a = rect(14.42, SLOT_X, -17.65, -7.65, -1.2, 7.6)
    a -= rect(14, 16, *WINDOW, 1.12, 4.57)
    return a


def make(front, fb):
    p = pattern(front, fb)
    # Slight chamfer washed into the garment edge. Broad flat first layer for inlays.
    z = FRONT if front else BACK
    basepanel = slab(p.buffer(-0.36), 0, 0.44) + slab(p, 0.4, 2)
    basepanel = (
        basepanel.mirror((0, 0, 1)).translate((0, 0, z))
        if front
        else basepanel.translate((0, 0, z))
    )
    low, high = (8.0, 17.3) if front else (-1.3, 7.6)
    cap = p.difference(p.buffer(-1.62)).intersection(box(22.4, 1.5, 36, 19))
    # Short shoulder bridges and two bearing lands on either side of the latch.
    sleeve = slab(cap, low, high)
    rails = rect(14.42, 17.33, -17.6, -15.95, low, high) + rect(
        14.42, 17.33, -9.45, -7.65, low, high
    )
    edge = rect(14.42, 17.3, -19.12, -17.22, low, high) + rect(
        12.68, 17.30, -7.92, -5.42, low, high
    )
    edge = edge ^ slab(p, low - 0.5, high + 0.5)
    body = basepanel + both(sleeve + rails + edge + (latch() if front else socket()))
    if front:
        # Side webs slope over the belly, keeping the latches free to move.
        brace = rail(
            [(14.42, 10.35), (14.42, 17.1), (9.8, 17.1), (9.8, 15.3)], -18.3, -16.32
        )
        body += both(brace)
    art = artwork(front, fb).intersection(p.buffer(-0.8))
    ink = slab(art, 18, 18.8) if front else slab(art, -2.8, -2)
    white = body ^ ink
    main = body - ink
    return body, main, white


def bed(m, front):
    return (
        m.rotate((0, 180, 0)).translate((0, 0, FRONT))
        if front
        else m.translate((0, 0, -BACK))
    )


def export():
    data = {}
    for fb in [False, True]:
        for front in [True, False]:
            name = names[fb] + (" Front" if front else " Back")
            whole, main, white = make(front, fb)
            print(
                name,
                whole.status(),
                len(whole.decompose()),
                "white areas",
                len(white.decompose()),
            )
            assert (
                len(whole.decompose()) == 1
                and abs(whole.volume() - main.volume() - white.volume()) < 1e-4
            )
            for m in (whole, main, white):
                assert mesh(m).is_volume
            t = mesh(bed(whole, front))
            t.export(name + ".stl")
            for m, c, ext in [(main, 1 + fb, " Shell"), (white, 4, " Inlay")]:
                tr = mesh(m)
                data[name + ext] = [c, tr.vertices.tolist(), tr.faces.tolist()]
    for front in [True, False]:
        test = make(front, False)[0] ^ rect(-18, 18, -19.32, -5.24, -3, 19)
        name = "Waist check " + ("Front" if front else "Back")
        assert len(test.decompose()) == 1
        mesh(bed(test, front)).export(name + ".stl")
        tr = mesh(test)
        data[name] = [1, tr.vertices.tolist(), tr.faces.tolist()]
    Path("parts.json").write_text(json.dumps(data))


if __name__ == "__main__":
    export()
