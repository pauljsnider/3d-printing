"""Freestanding New Year sign. All STL files share the same print coordinates."""

import argparse
from pathlib import Path

import numpy as np
import shapely as s
import trimesh
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely import affinity


def lettering(word, height, aspect=1):
    ink = s.Polygon()
    font = FontProperties(family="DejaVu Sans", weight="bold")
    for ring in TextPath((0, 0), word, size=200, prop=font).to_polygons():
        ink = ink.symmetric_difference(s.Polygon(ring))
    x, y, _X, Y = ink.bounds
    scale = height / (Y - y)
    return affinity.scale(
        affinity.translate(ink, -x, -y), scale * aspect, scale, origin=(0, 0)
    )


def star(x, y, r, n=5):
    a = np.arange(2 * n) * np.pi / n + np.pi / 2
    radii = np.tile([r, r * (0.46 if n == 5 else 0.30)], n)
    return s.Polygon(
        np.column_stack((x + radii * np.cos(a), y + radii * np.sin(a)))
    ).buffer(0.14)


def mirror(x, y):
    # Project a latitude/longitude grid, leaving dark grout between mirrors.
    glints = s.union_all(
        [star(x - 4.6, y + 5.6, 4.1, 4), star(x + 5.3, y - 3.1, 3.2, 4)]
    )
    groups = [[], [glints], []]
    for i in range(-3, 4):
        for j in range(-3, 4):
            grid = []
            for u, v, du, dv in [
                (i, j, 1, 0),
                (i + 1, j, 0, 1),
                (i + 1, j + 1, -1, 0),
                (i, j + 1, 0, -1),
            ]:
                for t in np.arange(6) / 6:
                    a, b = np.array([u + t * du, v + t * dv]) - 0.5
                    a, b = a / 7, b / 7
                    grid.append(
                        (
                            x + 13.35 * np.cos(b * np.pi) * np.sin(a * np.pi),
                            y + 13.35 * np.sin(b * np.pi),
                        )
                    )
            cell = (
                s.Polygon(grid)
                .buffer(0)
                .buffer(-0.28)
                .buffer(-0.13)
                .buffer(0.13, quad_segs=3)
            )
            cell = (
                cell.difference(glints.buffer(0.56))
                .buffer(-0.32)
                .buffer(0.32, quad_segs=3)
            )
            if cell.area > 1.4:
                groups[
                    [0, 1, 0, 2, 1, 0, 1, 2, 0, 1, 0][(i * 7 + j * 3 + i * j) % 11]
                ].append(cell)
    return [s.union_all(g) for g in groups]


def design(name, year):
    if (
        not name.isascii()
        or not name.isupper()
        or not name.isalpha()
        or "O" not in name
        or len(name) > 10
    ):
        raise ValueError("Use uppercase A-Z with an O, up to ten letters")
    body = []
    faces = []
    cursor = 0
    for i, ch in enumerate(name):
        if i == name.index("O"):
            x = cursor + 17
            disc = s.Point(x, 28).buffer(17, quad_segs=64)
            body.append(disc)
            rim = disc.difference(disc.buffer(-3.4))
            silver, white, gold = mirror(x, 28)
            cursor += 34
        else:
            letter = lettering(ch, 32, 0.65)
            letter = affinity.translate(letter, cursor, 11)
            body.append(letter)
            faces.append(letter.intersection(s.box(-1, 12, 300, 50)))
            cursor = letter.bounds[2]
        cursor += 1.65
    center = (cursor - 1.65) / 2
    half = max(52, center + 5)
    if half > 112:
        raise ValueError("Name exceeds 224 mm")
    base = s.box(center - half + 1, 1, center + half - 1, 11).buffer(1)
    outline = s.union_all([base, *body])
    assert outline.geom_type == "Polygon"
    date = lettering(str(year), 8.4, 0.87)
    date = affinity.translate(date, center - date.bounds[2] / 2, 1.8)
    decor = [date, rim, gold]
    for side in [-1, 1]:
        count = max(3, int((half - 17) / 10))
        if count % 2 == 0:
            count -= 1
        for k, d in enumerate(np.linspace(21, half - 6, count)):
            decor.append(star(center + side * d, 5.85, 4.25 if k % 2 == 0 else 2.65))
    layers = [
        ("Midnight", outline, 0, 18.4),
        ("Pearl", s.union_all([white, *faces]), 18.4, 19.2),
        ("Gold", s.union_all(decor), 18.4, 19.2),
        ("Silver", silver, 18.4, 19.2),
    ]
    return extrude_layers(layers, center)


def extrude_layers(layers, center):
    """Build a connected backing and coplanar, non-overlapping relief colors."""
    _, outline, bottom, top = layers[0]
    if outline.geom_type != "Polygon" or bottom != 0 or top <= bottom:
        raise ValueError("Expected one connected backing starting at zero")
    meshes = {}
    for i, (label, region, z, end) in enumerate(layers):
        if label in meshes or region.is_empty or not region.is_valid:
            raise ValueError(f"Invalid or duplicate layer {label}")
        if i and (z != top or end <= z or region.difference(outline).area >= 1e-6):
            raise ValueError(f"Unsupported relief in {label}")
        for _, other, _, _ in layers[1:i]:
            if other.intersection(region).area >= 1e-6:
                raise ValueError(f"Overlapping relief in {label}")
        parts = []
        for polygon in s.get_parts(region):
            m = trimesh.creation.extrude_polygon(polygon, end - z, engine="earcut")
            assert m.is_volume
            parts.append(m.apply_translation([-center, 0, z]))
        meshes[label] = trimesh.util.concatenate(parts)
    return meshes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", type=str.upper)
    parser.add_argument(
        "--year", type=int, default=2027, choices=range(1000, 10000), metavar="YYYY"
    )
    parser.add_argument("--output", type=Path, default=Path("parts"))
    args = parser.parse_args()
    parts = design(args.name, args.year)
    args.output.mkdir(parents=True, exist_ok=True)
    for label, mesh in parts.items():
        mesh.export(args.output / (label + ".stl"))
