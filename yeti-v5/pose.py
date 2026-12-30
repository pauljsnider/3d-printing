"""Apply rotations only, to the separate parts of the print mesh."""

import trimesh as tm, json, numpy as np, itertools
import manifold3d as md

M = md.Manifold


def rotate(m, axis, degrees):
    return (
        m.translate((0, -axis, -3.62))
        .rotate((degrees, 0, 0))
        .translate((0, axis, 3.62))
    )


def bend(m):
    x, y, z = (np.array(m.bounding_box()).reshape(2, 3)).mean(axis=0)
    if y > 0:
        return m
    if abs(x) > 21 and y > -40:
        if y < -18:
            m = rotate(m, -15.1, -18)
        return rotate(m, 4.6, -19 if x < 0 else -8)
    if y < -39:
        m = rotate(m, -36.6, -18)
    if y < -26:
        m = rotate(m, -24.72, -18)
    return rotate(m, 0.2, -19)


def manifold(t):
    return M(md.Mesh(t.vertices.astype("f"), t.faces.astype("uint32")))


pieces = [bend(manifold(m)) for m in tm.load("Yeti V5.stl").split()]
assert len(pieces) == 10
for a, b in itertools.combinations(pieces, 2):
    assert (a ^ b).volume() < 1e-6
data = {}
for n, (c, v, f) in json.load(open("yeti.json")).items():
    m = manifold(tm.Trimesh(v, f, process=False))
    posed = (
        M.batch_boolean([bend(t) for t in m.decompose()], md.OpType.Add)
        if n in ["Coat", "Feet", "Hands", "Cuffs", "Nails"]
        else m
    )
    p = posed.to_mesh()
    data[n] = [c, p.vert_properties[:, :3].tolist(), p.tri_verts.tolist()]
json.dump(data, open("bent.json", "w"))
print("Ten parts, no collision in example pose.")
