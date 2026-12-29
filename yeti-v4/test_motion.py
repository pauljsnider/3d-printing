"""Check the printed shells, the shafts and their clearance rings."""

import itertools
import numpy as np
import trimesh as tm
import manifold3d as md
from yeti import H, shoulder, wrist, waist, hip, knee


def solid(m):
    return md.Manifold(md.Mesh(m.vertices.astype("f"), m.faces.astype("uint32")))


def classify(t):
    x, y, z = t.bounds.mean(axis=0)
    if y > 0:
        return "upper"
    side = "L" if x < 0 else "R"
    if abs(x) > 21:
        return ("forearm" if y > -18 else "hand") + side
    if y < -39:
        return "foot" + side
    if y < -26:
        return "leg" + side
    return "middle"


mesh = tm.load("Yeti V4.stl")
parts = mesh.split(only_watertight=False)
assert len(parts) == 10 and all(m.is_volume for m in parts)
shells = {classify(m): m for m in parts}
assert len(shells) == 10
links = {n: solid(m) for n, m in shells.items()}
for a, b in itertools.combinations(links.values(), 2):
    assert (a ^ b).volume() < 1e-6
axes = [("upper", "middle", waist)]
for side, sign in [("L", -1), ("R", 1)]:
    for a, b, (x, y) in [
        ("upper", "forearm" + side, shoulder),
        ("forearm" + side, "hand" + side, wrist),
        ("middle", "leg" + side, hip),
        ("leg" + side, "foot" + side, knee),
    ]:
        axes.append((a, b, (sign * x, y)))
for a, b, (x, y) in axes:
    center = np.array([x, y, H])
    # Sample the pin and the enclosing ring, including the free space in between.
    theta = np.arange(24) * np.pi / 12
    rays = np.c_[np.zeros_like(theta), np.sin(theta), np.cos(theta)]
    assert shells[a].contains(center + rays * 1.2).all()
    assert shells[b].contains(center + rays * 2.8).all()
    for n in (a, b):
        assert not shells[n].contains(center + rays * 1.76).any()
    for angle in range(-20, 46):
        rotated = links[b].translate(-center).rotate((angle, 0, 0)).translate(center)
        assert (links[a] ^ rotated).volume() < 1e-5, (a, b, angle)
    print(a, b, "clear from -20 to +45 degrees")
