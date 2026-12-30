"""Offline extrusion connectivity check for the Bambu Studio P1S project."""

import re, math, sys
from collections import defaultdict
import cv2 as cv, numpy as np, networkx as nx

S = 20  # 0.05 mm sampling


def paths(file):
    feat = None
    x = y = z = 0
    width = 0.42
    material = 1
    lines = []
    for raw in open(file):
        line = raw.strip()
        if line.startswith("; Z_HEIGHT:"):
            if lines:
                yield z, lines
            z = float(line.split()[-1])
            lines = []
        if line.startswith("; FEATURE:"):
            feat = line.split(": ")[1]
        if line.startswith("; LINE_WIDTH:"):
            width = float(line.split()[-1])
        if re.fullmatch("T[0-3]", line):
            material = int(line[1]) + 1
        if not line.startswith(("G1 ", "G2 ", "G3 ", "G0 ")):
            continue
        p = {
            a: float(b)
            for a, b in re.findall(r"([XYEIJ])(-?[\d.]+)", line.split(";")[0])
        }
        x0, y0 = x, y
        x, y = p.get("X", x), p.get("Y", y)
        if (
            not z
            or feat in ("Custom", "Prime tower")
            or p.get("E", 0) <= 0
            or (x, y) == (x0, y0)
        ):
            continue
        pts = [(x0, y0)]
        if line.startswith(("G2 ", "G3 ")):
            cx, cy = x0 + p.get("I", 0), y0 + p.get("J", 0)
            r = math.hypot(x0 - cx, y0 - cy)
            a = math.atan2(y0 - cy, x0 - cx)
            sign = 1 if line.startswith("G3 ") else -1
            angle = ((math.atan2(y - cy, x - cx) - a) * sign % (2 * math.pi)) * sign
            count = math.ceil(abs(angle) * math.sqrt(r / 0.08))
            for i in range(1, count):
                t = a + i * angle / count
                pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
        pts.append((x, y))
        lines.append((pts, width, material, feat))
    if lines:
        yield z, lines


def check(file, extra):
    graph = nx.Graph()
    sections = defaultdict(list)
    pivots = [(0, 0.2)] + [
        (s * x, y)
        for s in (-1, 1)
        for x, y in [(21.7, 4.6), (29.25, -15.1), (7.55, -24.72), (7.55, -36.6)]
    ]
    prev = None
    first = []
    floats = []
    layers = []
    colors = set()
    for i, (z, lines) in enumerate(paths(file)):
        img = np.zeros((122 * S, 80 * S), np.uint8)
        batches = defaultdict(list)
        for pts, w, c, feature in lines:
            arr = np.rint((np.array(pts) - [88, 68]) * S).astype(np.int32)
            assert (
                arr.min() >= 0
                and arr[:, 0].max() < img.shape[1]
                and arr[:, 1].max() < img.shape[0]
            ), (z, pts, feature)
            batches[max(1, round((w / 2 + extra) * S) * 2)].append(arr)
            colors.add(c)
        for d, arrs in batches.items():
            cv.polylines(img, arrs, False, 1, d)
        n, labels, stats, cent = cv.connectedComponentsWithStats(img, 8, cv.CV_16U)
        for k in range(1, n):
            graph.add_node((i, k), area=stats[k, -1] / S**2)
        if i == 0:
            first = sorted(round(float(x) / S**2, 2) for x in stats[1:, -1])
        else:
            both = (prev > 0) & (labels > 0)
            keys = np.unique(prev[both].astype("i") * n + labels[both])
            for key in keys:
                graph.add_edge((i - 1, key // n), (i, key % n))
            for k in range(1, n):
                if graph.degree((i, k)) == 0:
                    floats.append(
                        (
                            z,
                            round(stats[k, -1] / S**2, 3),
                            np.round(cent[k] / S + [88, 68], 2).tolist(),
                        )
                    )
        if z <= 9:
            for x, y in pivots:
                a = round((128 + x - 88) * S)
                b = round((133.503458 + y - 68) * S)
                sections[x, y].append(bool(img[b - 1 : b + 2, a - 1 : a + 2].any()))
        prev = labels
        layers.append(n - 1)
    groups = list(nx.connected_components(graph))
    sizes = sorted(
        round(0.2 * float(sum(graph.nodes[u]["area"] for u in g)), 3) for g in groups
    )
    if extra == 0:
        for pivot, section in sections.items():
            occupied = np.where(section)[0]
            edges = np.diff(occupied)
            gaps = [
                (
                    round(float(occupied[k] + 1) * 0.2, 2),
                    round(float(occupied[k + 1]) * 0.2, 2),
                )
                for k in np.where(edges > 1)[0]
            ]
            assert gaps == [(1.6, 2.2), (5.0, 5.6), (7.6, 8.2)], (pivot, gaps)
            print("Axis", pivot, "vertical voids at center", gaps)
    print(
        "Expansion per edge",
        extra,
        "layers",
        len(layers),
        "colors",
        colors,
        "first layer areas",
        first,
        "volumes",
        sizes,
        "unsupported starts",
        len(floats),
        sorted(floats, key=lambda q: -q[1])[:10],
        flush=True,
    )
    assert (
        not floats
        and len(first) >= 10
        and min(first) > 2
        and all(any(i == 0 for i, k in g) for g in groups)
        and len(layers) == 123
        and colors == {1, 2, 3, 4}
    )
    return sizes


if __name__ == "__main__":
    for extra in (0, 0.05, 0.10):
        check(sys.argv[1], extra)
