from pathlib import Path
import numpy as np, trimesh as t, shapely as s, hashlib
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties


def block(x, y, z, dx, dy, dz):
    return t.creation.box([dx, dy, dz]).apply_translation([x, y, z])


def slot(x):
    return t.boolean.union(
        [block(x, -10, 24.1, 4.8, 7, 3.5), block(x, -7.661, 24.025, 7, 2, 4.2)]
    )


def snap(m, x):
    # Each spring extends up into the base. Radius at the root blends into the crossbar.
    cut = block(x, 2.25, 1.65, 6.8, 6.5, 3.7)
    m = t.boolean.difference([m, cut])
    arc = [
        (0.40 + 0.5 * np.cos(u), 5 + 0.5 * np.sin(u))
        for u in np.linspace(0, np.pi / 2, 10)
    ]
    outer = [
        (2.62 + 0.5 * np.cos(u), 5 + 0.5 * np.sin(u))
        for u in np.linspace(np.pi / 2, np.pi, 10)
    ]
    global poly
    poly = s.Polygon(
        arc
        + [(0.40, 5.85), (3.12, 5.85)]
        + outer
        + [(2.12, -3.48), (2.70, -3.77), (2.70, -3.93), (1.85, -4.65), (0.90, -4.65)]
    )
    arm = t.creation.extrude_polygon(poly, 2.6, engine="earcut")
    other = (
        arm.copy()
        .apply_transform(t.transformations.rotation_matrix(np.pi, [0, 1, 0]))
        .apply_translation([0, 0, 2.6])
    )
    return t.boolean.union([m] + [a.apply_translation([x, 0, 0]) for a in [arm, other]])


def fit(m):
    return (
        m.copy()
        .apply_transform(t.transformations.rotation_matrix(np.pi, [1, 0, 0]))
        .apply_translation([0, -11.814, 25.325])
    )


def nameplate(name):
    p = s.Polygon()
    for path in TextPath(
        (0, 0), name, size=20, prop=FontProperties(family="DejaVu Sans", weight="bold")
    ).to_polygons():
        p = p.symmetric_difference(s.Polygon(path))
    x, y, u, v = p.bounds
    p = s.affinity.translate(p, -(x + u) / 2, -y + 2.8)
    p = s.affinity.scale(p, 96 / (u - x), 27 / (v - y), origin=(0, 2.8))
    p = p.union(s.box(-62, 0, 62, 3.6))
    assert p.geom_type == "Polygon"
    m = t.creation.extrude_polygon(p, 18.4, engine="earcut")
    m.apply_translation([0, 3.5, 0])
    m = t.boolean.union([m, block(0, 1.85, 9.2, 124, 3.7, 18.4)])
    for x in (-23, 23):
        m = snap(m, x)
    assert len(m.split()) == 1 and m.is_volume

    return m


def wagon():
    w = get("Wagon-flatcar").apply_transform(
        t.transformations.rotation_matrix(np.pi / 4, [0, 0, 1])
    )
    w.apply_translation([-w.bounds.mean(axis=0)[0], -w.bounds.mean(axis=0)[1], 0])
    deck = w.split()[1]
    original = w.split()
    deck = t.boolean.difference([deck, slot(-23), slot(23)])
    assert deck.is_volume and len(deck.split()) == 1
    original[1] = deck
    w = t.util.concatenate(original)

    return original, deck, w


def get(f):
    path = Path("inputs") / (f + ".stl")
    expected = {
        "Wagon-flatcar": "629b72d6574945deb6b56774bdfd169ef96a9cb9aa2ca21c8a5320c648743987",
        "locomotive-couplers-v2": "c66f1b92bfea54263b49811d7415e3da3a4f4811805c02fd1d1ed658e5c3b07c",
    }
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected[f]:
        raise ValueError("Unexpected input " + str(path))
    return center(t.load(path).apply_scale(0.75))


def center(a):
    a.apply_translation(-a.bounds.mean(axis=0))
    return a.apply_translation([0, 0, -a.bounds[0, 2]])


def couplers():
    # V2 fit revision shifts only the two rows of stud vertices.
    k = get("locomotive-couplers-v2")
    if len(k.vertices) != 378:
        raise ValueError("Unexpected coupler mesh. Check the STL hash in README.")
    for indices, delta in [
        ([207, 208, 209, 210, 217, 226, 229, 230, 231, 232, 233], 0.15),
        ([215, 218, 219, 220, 222, 223, 224, 225, 265, 267, 268], -0.15),
    ]:
        k.vertices[indices, 1] += delta
    assert k.is_volume
    return t.util.concatenate(
        [k.copy().apply_translation([0, 32 * i, 0]) for i in range(4)]
    )


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--cars", action="store_true", help="Build wagons with local STL inputs"
    )
    args = parser.parse_args()
    output = Path("models")
    output.mkdir(exist_ok=True)
    if args.cars:
        original, deck, w = wagon()
        couplers().export(output / "couplers.stl")
    for name in ("WILL", "MAX"):
        m = nameplate(name)
        m.export(output / (name + "-snap.stl"))
        if args.cars:
            test = fit(m)
            for obj in original:
                g = t.boolean.intersection([obj, test])
                assert abs(g.volume) < 0.001
            for d in [0.15, 0.65]:
                v = t.boolean.intersection(
                    [deck, test.copy().apply_translation([0, -d, 0])]
                ).volume
                print(name, d, v)
                assert (v > 0.001) == (d > 0.2)
            group = t.util.concatenate([w, m.copy().apply_translation([0, 25, 0])])
            group.export(output / (name + "-car.stl"))


if __name__ == "__main__":
    main()
