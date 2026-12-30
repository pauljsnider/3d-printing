"""One continuous side extrusion, dimensions in mm. Local X runs heel to crown."""

from shapely.geometry import LineString
from shapely.ops import unary_union
import numpy as np
import trimesh as tm
import json

width = 86
bed = LineString(
    [
        (-71, 12.02),
        (-60, 12.02),
        (-46, 12.78),
        (-39, 13.23),
        (-34, 13.01),
        (-25, 12.10),
        (-3, 12.85),
        (1, 12.87),
        (49, 28.46),
        (54, 30.05),
    ]
)
profile = [bed.buffer(0.82)]


# Slightly raised edges at the toes and beyond the crown.
def rail(points, r):
    profile.append(LineString(points).buffer(r))


rail([(-71, 12), (-72.4, 12.6), (-73, 14), (-73, 17.6)], 0.83)
rail([(51.3, 29.45), (53.4, 31.1), (55.7, 31.9)], 1.83)
# Swept pedestal legs with a return at each foot.
for y, h, d in [(-40, 13, -1), (22, 19.55, 1)]:
    rail(
        [(y, h - 0.3), (y + 9 * d, 2.1), (y + 10.6 * d, 0.83), (y + 15 * d, 0.83)], 0.83
    )
p = unary_union(profile).buffer(0.38).buffer(-0.38).simplify(0.024)
part = tm.creation.extrude_polygon(p, width, engine="earcut")


# Round-ended openings down the sling and through the pedestals.
def section(shape, z, h):
    return tm.creation.extrude_polygon(shape, h, engine="earcut").apply_translation(
        [0, 0, z]
    )


arms = (
    LineString([(-38, 13), (-33, 26), (-30, 27.6), (6, 27.6), (10, 26), (16, 17.7)])
    .buffer(1.75)
    .simplify(0.05)
)
part = tm.boolean.union([part, section(arms, 0, 4.4), section(arms, width - 4.4, 4.4)])
holes = []
for u in [-64, -55, -46, -34, -23, -13, -3, 7, 15, 29, 37, 47]:
    for z in (23, 63):
        hole = LineString([(u, z - 14), (u, z + 14)]).buffer(2.52, quad_segs=5)
        holes.append(
            section(
                hole, -38, 38 - (9.94 if u < 0 else 9.0 + 0.32 * u)
            ).apply_transform(tm.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        )
from shapely.geometry import box

for z in [6, 26, 46, 66]:
    for rect in [box(-60, -2, -37, 9.4), box(20, -2, 40, 15.6)]:
        part = part.difference(section(rect, z, 14))
part = part.difference(tm.util.concatenate(holes))
assert part.is_volume and len(part.split()) == 1
part.export("Beach chair.stl")
print(part.extents, part.volume * 0.00126)
json.dump(
    {"Coat": [2, part.vertices.tolist(), part.faces.tolist()]}, open("qa.json", "w")
)
