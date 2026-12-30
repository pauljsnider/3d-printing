"""Check each individual nail against the actual pink extrusion centerlines."""

import json, zipfile, tempfile
from pathlib import Path
import trimesh as tm
import numpy as np
from scipy.spatial import cKDTree
from qa_paths import paths

_, v, f = json.load(open("qa.json"))["Sakura"]
nails = tm.Trimesh(v, f, process=False).split()
assert len(nails) == 20
with tempfile.TemporaryDirectory() as d:
    with zipfile.ZipFile("Yeti V5 Full Color QA.gcode.3mf") as p:
        code = Path(p.extract("Metadata/plate_1.gcode", d))
    pts = []
    for z, lines in paths(code):
        for line, w, c, _ in lines:
            if c != 2:
                continue
            for a, b in zip(line, line[1:]):
                pts.extend(
                    [
                        (x - 128, y - 133.503458, z - 0.1)
                        for x, y in np.linspace(a, b, 9)
                    ]
                )
tree = cKDTree(pts)
for n in nails:
    dist, index = tree.query(n.center_mass)
    print(n.center_mass.round(2), round(dist, 3))
    assert dist < 0.83
print("Pink paths at all 20 nails")
