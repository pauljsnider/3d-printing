"""Evaluate local 3MF wheelsets in their printed scale. Inputs are never distributed."""

import xml.etree.ElementTree as ET
import zipfile
from functools import lru_cache

import manifold3d as mm
import numpy as np
import trimesh as tr


def matrix(node):
    m = np.eye(4)
    if "transform" in node.attrib:
        m[:3, :] = np.fromstring(node.get("transform"), sep=" ").reshape(4, 3).T
    return m


def placed(filename):
    """Resolve both component and build transforms in split Bambu 3MF projects."""
    with zipfile.ZipFile(filename) as z:

        @lru_cache(None)
        def doc(path):
            d = ET.fromstring(z.read(path))
            assert d.get("unit", "millimeter") == "millimeter"
            return d

        def expand(n, path, parent):
            path = n.get(
                "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path",
                path,
            ).lstrip("/")
            obj = doc(path).find(f".//{{*}}object[@id='{n.get('objectid')}']")
            transform = parent @ matrix(n)
            for child in obj.findall("./{*}components/{*}component"):
                yield from expand(child, path, transform)
            for mesh in obj.findall("./{*}mesh"):
                v = [[float(v.get(k)) for k in "xyz"] for v in mesh[0]]
                f = [[int(p.get(k)) for k in ("v1", "v2", "v3")] for p in mesh[1]]
                yield tr.Trimesh(v, f, process=False).apply_transform(transform)

        root = "3D/3dmodel.model"
        for item in doc(root).findall("./{*}build/{*}item"):
            if item.get("printable", "1") != "0":
                yield from expand(item, root, np.eye(4))


def rotate(mesh, axis, angle):
    return mesh.copy().apply_transform(
        tr.transformations.rotation_matrix(np.deg2rad(angle), axis)
    )


def solid(m):
    body = mm.Manifold(
        mm.Mesh64(
            vert_properties=np.ascontiguousarray(m.vertices, dtype=np.float64),
            tri_verts=np.ascontiguousarray(m.faces, dtype=np.uint64),
        )
    )
    assert body.status() == mm.Error.NoError and not body.is_empty()
    return body


def ctr(m):
    return m.bounds.mean(axis=0)


def center(m):
    return m.copy().apply_translation(-ctr(m))


def vehicles(files):
    engines, beds, pair = [list(placed(f)) for f in files]
    assert (len(engines), len(beds), len(pair)) == (22, 4, 5)
    # Normalize the orientations of these three print layouts, preserving actual scale.
    for idx in range(3):
        if idx < 2:
            m = tr.util.concatenate(engines[idx * 11 : idx * 11 + 10])
            m = rotate(m, [0, 0, 1], 180)
        else:
            m = pair[2]
        for kind, p, angle, pivot in [
            ("engine", m, 90, 0.75),
            ("flatbed", beds[2 + idx] if idx < 2 else pair[4], -90, 3.0),
        ]:
            p = rotate(center(p), [1, 0, 0], angle)
            p.apply_translation([-pivot, 0, -p.bounds[0, 2]])
            yield kind, p.split(only_watertight=False)


def bound(collides, hi):
    lo = 0.0
    assert not collides(lo) and collides(hi)
    for _ in range(16):
        mid = (lo + hi) / 2
        if collides(mid):
            hi = mid
        else:
            lo = mid
    return lo


def profile(axle):
    # Fit the common center of the flange crest rings; a polygon's bbox is not
    # necessarily concentric with its circumscribed circle.
    x, y, z = center(axle).vertices.T
    ring = (abs(y) > 11) & (abs(y) < 12.5)
    u, v = x[ring], z[ring]
    a, b, _ = np.linalg.lstsq(
        np.c_[2 * u, 2 * v, np.ones_like(u)], u * u + v * v, rcond=None
    )[0]
    r = np.hypot(x - a, z - b)
    out = []
    for sign in [-1, 1]:
        t = sign * y
        flange = t[(t > 10) & (r > r.max() - 0.0001)]
        rim = t[t > flange.max() + 0.001]
        top = r[t > flange.max() + 0.001].max()
        tread = t[(t > flange.max() + 0.001) & (r > top - 0.0001)]
        assert len(flange) and len(tread) and abs(tread.min() - rim.min()) < 0.0001
        out.append([tread.min(), tread.max(), top, flange.min(), flange.max(), r.max()])
    return out


def inspect(files):
    shapes = []
    play = []
    yaw = []
    heights = []
    stations = {}
    for k, (kind, ps) in enumerate(vehicles(files)):
        motor = kind == "engine"
        trucks = [2, 7] if motor else [4, 0]
        frames = [solid(ps[j]) for j in trucks]
        wheels = [p for p in ps if p.bounds[0, 2] < 0.1]
        assert len(wheels) == (6 if motor else 4)
        assert all(p.is_volume for p in ps)
        xx = np.sort([ctr(p)[0] for p in wheels])
        if kind in stations:
            np.testing.assert_allclose(stations[kind], xx, atol=0.0001)
        stations[kind] = xx
        print(k, kind, "axles from pin", xx.round(4))
        for p in wheels:
            shapes.extend(profile(p))
            axle = solid(p)
            frame = frames[int(ctr(p)[0] < 0)]

            def hit(y, z, axle=axle, frame=frame):
                return (axle.translate([0, y, z]) ^ frame).volume() > 1.0e-8

            lift = bound(lambda z: hit(0, z), 1.2)
            for sign in [-1, 1]:
                travel = [
                    bound(lambda y, sign=sign, z=z: hit(sign * y, z), 1.5)
                    for z in (0, 0.70)
                ]
                play.append([lift, *travel])
        if k < 2:
            # Hold the common pivot fixed. Turn both halves toward a shared circle.
            # Include the body and check the two truck halves against one another.
            body = solid(
                tr.util.concatenate(
                    [
                        p
                        for i, p in enumerate(ps)
                        if i not in trucks and p.bounds[0, 2] > 0.1
                    ]
                )
            )
            halves = [
                solid(
                    tr.util.concatenate(
                        [ps[j]] + [p for p in wheels if (ctr(p)[0] > 0) == (i == 0)]
                    )
                )
                for i, j in enumerate(trucks)
            ]

            def clash(d, halves=halves, body=body):
                f = halves[0].rotate([0, 0, -d])
                r = halves[1].rotate([0, 0, d])
                return any(
                    (a ^ b).volume() > 1e-7 for a, b in [(f, body), (r, body), (f, r)]
                )

            yaw.append(
                [bound(lambda d, sign=sign: clash(sign * d), 5) for sign in [-1, 1]]
            )
            heights.append(min(p.bounds[0, 2] for p in ps if p.bounds[0, 2] > 0.1))
    for name, vals in [
        ("tread start/end/R, flange start/end/R", shapes),
        ("lift, axial slide at 0 and 0.70 lift", play),
        ("yaw +/-", yaw),
    ]:
        print(name, len(vals), np.min(vals, 0).round(6), np.max(vals, 0).round(6))
    print("yaw limits by type", yaw, "frame minima", heights)
    np.testing.assert_allclose(
        np.array(shapes),
        np.tile([13.875, 16.125, 5.625, 11.1857, 12.375, 7.125], (60, 1)),
        atol=0.0001,
    )
    return stations, np.min(play, 0), np.array(yaw)


if __name__ == "__main__":
    import sys

    inspect(sys.argv[1:])


def check_original(file):
    with zipfile.ZipFile(file) as z:
        doc = ET.fromstring(z.read("3D/3dmodel.model"))
        for item in doc.findall("./{*}build/{*}item"):
            np.testing.assert_allclose(
                np.linalg.svd(matrix(item)[:3, :3], compute_uv=False), 0.75
            )
    wheels = [
        profile(rotate(p, [1, 0, 0], 90)) for p in placed(file) if len(p.faces) == 1524
    ]
    assert len(wheels) == 12
    np.testing.assert_allclose(
        wheels,
        np.tile([13.875, 16.125, 5.625, 11.18566, 12.375, 7.125], (12, 2, 1)),
        atol=0.0001,
    )
    print("Original project: 2 engines, 75 percent scale, 24 wheel profiles matched")


def check_radius(file):
    # The four concentric edge bands each have equal numbers of vertices
    # on this model. Fit their shared center with a rough initial guess.
    m = center(next(placed(file)))
    v = m.vertices[m.vertices[:, 2] > 1.39, :2]
    c = np.array([0.0, -270.0])
    from scipy.optimize import least_squares

    def error(vec):
        r = np.linalg.norm(v - vec[:2], axis=1)
        groups = np.sort(r).reshape(4, -1)
        return (groups - groups.mean(1, keepdims=True)).ravel()

    c = least_squares(error, c).x
    radii = np.sort(np.linalg.norm(v - c, axis=1)).reshape(4, -1)
    print("Curve: fitted edge radii", radii.mean(1).round(4))
    assert np.max(np.ptp(radii, axis=1)) < 0.001
    np.testing.assert_allclose(radii.mean(1), [274.3, 276.1, 285.5, 287.3], atol=0.001)
