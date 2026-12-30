"""One continuous side extrusion, dimensions in mm. Local X runs heel to crown."""

from shapely.geometry import LineString
from shapely.ops import unary_union
import numpy as np
import trimesh as tm
import json

width = 58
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
profile = [bed.buffer(0.62)]


# Slightly raised edges at the toes and beyond the crown.
def rail(points, r):
    profile.append(LineString(points).buffer(r))


rail([(-71, 12), (-72.4, 12.6), (-73, 14), (-73, 17.6)], 0.83)
rail([(51.3, 29.45), (53.4, 31.1), (55.7, 31.9)], 1.83)
for i in np.arange(4, bed.length - 5, 7.75):
    a, b = [bed.interpolate(i + j) for j in [-3.32, 3.32]]
    rail([(a.x, a.y + 0.33), (b.x, b.y + 0.33)], 0.50)
# Swept pedestal legs with a return at each foot.
for y, h, d in [(-40, 13, -1), (22, 19.55, 1)]:
    rail(
        [(y, h - 0.3), (y + 9 * d, 2.1), (y + 10.6 * d, 0.83), (y + 15 * d, 0.83)], 0.83
    )
p = unary_union(profile).buffer(0.38).buffer(-0.38).simplify(0.024)
part = tm.creation.extrude_polygon(p, width, engine="earcut")
assert part.is_volume and len(part.split()) == 1
part.export("Beach lounger.stl")
print(part.extents, part.volume * 0.00126)
json.dump(
    {"Coat": [2, part.vertices.tolist(), part.faces.tolist()]}, open("qa.json", "w")
)
