import collections
import re
import sys
from math import acos, atan2, ceil, cos, hypot, pi, sin

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label

rx = re.compile(r"([XYIJEZ])([-+\d.]+)")
scale = 12
layer = 0
obj = 0
z = x = y = 0.0
width = 0.42
origins = {101: (216, 13, 250, 196), 102: (0, 8, 152, 255)}
layers = collections.defaultdict(list)
paths = collections.defaultdict(list)
arcs = 0
filament = 3
usage = collections.defaultdict(set)
parents = {}


def find(k):
    if parents[k] != k:
        parents[k] = find(parents[k])
    return parents[k]


for line in open(sys.argv[1]):
    if line.strip() in ("T0", "T1", "T2", "T3"):
        filament = int(line.strip()[1])
    if line.startswith("; Z_HEIGHT:"):
        z = round(float(line.split()[-1]), 3)
    if line.startswith("; LINE_WIDTH:"):
        width = float(line.split()[-1])
    if line.startswith("; start printing object"):
        obj = int(line.split()[-1])
    if line.startswith("; stop printing object"):
        obj = 0
    if line[:3] not in ["G0 ", "G1 ", "G2 ", "G3 "]:
        continue
    w = {k: float(v) for k, v in rx.findall(line.split(";")[0])}
    X, Y = w.get("X", x), w.get("Y", y)
    if obj and w.get("E", 0) > 0 and (x, y) != (X, Y):
        ln = [(x, y + 2.0)]
        if line[1] in "23" and "I" in w:
            arcs += 1
            cx = x + w.get("I", 0)
            cy = y + w.get("J", 0)
            a = atan2(y - cy, x - cx)
            b = atan2(Y - cy, X - cx)
            r = hypot(x - cx, y - cy)
            sw = (b - a) % (2 * pi) if line[1] == "3" else -((a - b) % (2 * pi))
            cnt = max(
                1,
                ceil(
                    abs(sw) / max(0.0001, 2 * acos(max(-1, 1 - 0.012 / max(0.01, r))))
                ),
            )
            ln.extend(
                (cx + r * cos(a + sw * i / cnt), cy + 2 + r * sin(a + sw * i / cnt))
                for i in range(1, cnt)
            )
        ln.append((X, Y + 2.0))
        usage[obj].add(filament)
        layers[obj, z].append((ln, width))
    x, y = X, Y
lastlab = lastz = None
prev = None
last = None
unsupported = []
bounds = {}
ns = 0
for (o, z), lines in sorted(layers.items()):
    l, u, r, d = origins[o]
    im = Image.new("L", ((r - l) * scale, (d - u) * scale), 0)
    dr = ImageDraw.Draw(im)
    for path, w in lines:
        ns += 1
        pts = [(round((a - l) * scale), round((b - u) * scale)) for a, b in path]
        rad = max(1, round(w * scale / 2))
        dr.line(pts, fill=1, width=2 * rad + 1)
        for a, b in [pts[0], pts[-1]]:
            dr.ellipse((a - rad, b - rad, a + rad, b + rad), fill=1)
    q = np.asarray(im)
    lab, n = label(q, np.ones((3, 3)))
    for j in range(1, n + 1):
        parents[(o, z, j)] = (o, z, j)
    if last == o:
        both = (lab > 0) & (lastlab > 0)
        for val in np.unique(lab[both] + (n + 1) * lastlab[both]):
            a, b = divmod(int(val), n + 1)
            parents[find((o, z, b))] = find((o, lastz, a))
        supported = np.bincount(lab[prev != 0], minlength=n + 1)
        counts = np.bincount(lab.ravel())
        for index in np.flatnonzero(supported[1:] == 0) + 1:
            ys, xs = np.where(lab == index)
            unsupported.append(
                (
                    o,
                    z,
                    round(len(xs) / scale**2, 3),
                    round(l + xs.mean() / scale, 2),
                    round(u + ys.mean() / scale, 2),
                )
            )
    else:
        print("first", o, "contact", q.sum() / scale**2, "regions", n)
    if False:
        print("letter layer", z, n, round(supported[1:].sum() / q.sum(), 3))
    last = o
    prev = q
    lastlab = lab
    lastz = z
print(
    "Nominal path check 1/12mm",
    len(layers),
    "layers",
    ns,
    "extrusions",
    arcs,
    "arcs;",
    len(unsupported),
    "islands",
    unsupported[:18],
)

for o in origins:
    zs = sorted(z for k, z in layers if k == o)
    print(o, len(zs), min(zs), max(zs))
    assert np.max(np.diff(zs)) < 0.281
assert not unsupported

counts = collections.Counter(k[0] for k in set(find(k) for k in parents))
print("Approximate independent printed parts per group", counts)
print("Extruder numbers starting at zero", usage)
assert (
    usage[101] == {3}
    and usage[102] == {1}
    and counts[101] == 7
    and counts[102] in (4, 13)
)
