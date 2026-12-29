"""Trim the same mesh to one hand and the neighboring cuff."""

from yeti import arm, hand, mesh, U

result = U(arm, hand).trim_by_plane((0, -1, 0), 7.2)
pieces = result.decompose()
assert len(pieces) == 2
m = mesh(result)
assert m.is_volume
m.apply_translation([-m.centroid[0], -m.centroid[1], 0])
m.export("V3 Wrist.stl")
print("Wrist test size in mm", m.extents)
