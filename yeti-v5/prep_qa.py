"""Consolidate adjacent same-PLA regions before slicing, retaining the exterior."""

import json
from yeti import parts, U, mesh

data = {}
for name, color in [("Coat", 4), ("Blue", 1), ("Black", 3), ("Sakura", 2)]:
    regions = [s for c, s in parts.values() if c == color]
    solid = U(*regions)
    assert abs(solid.volume() - sum(s.volume() for s in regions)) < 0.001
    t = mesh(solid)
    print(name, t.is_volume, solid.status(), len(solid.decompose()), t.volume)
    assert t.is_volume
    data[name] = [color, t.vertices.tolist(), t.faces.tolist()]
json.dump(data, open("qa.json", "w"))
