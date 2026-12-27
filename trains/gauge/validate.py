"""Verify both finished plates against the complete local fleet and Bambu slices."""

import json
import re
import sys
from pathlib import Path

import numpy as np
import trimesh as tr

from crosscheck import straight_contact, validate_curve
from curve import BED, ENGINE, best
from fleet import check_original, check_radius, ctr, inspect, placed, solid, vehicles
from samples import NAMES, PAD, SIZES, WIDTH, pads


def margins(g):
    near = (g - WIDTH) / 2
    return near - 13.875, min(16.125, near + WIDTH) - max(near, 13.875)


def slices(path, gauges, paired=None):
    data = json.loads((path / "result.json").read_text())
    assert data["return_code"] == 0 and len(data["sliced_plates"]) == 1
    plate = data["sliced_plates"][0]
    assert not plate["warning_message"] and len(plate["objects"]) == len(gauges)
    assert [f["id"] for f in plate["filaments"]] == [3]
    lines = (path / "plate_1.gcode").read_text().splitlines()
    assert (
        "; printer_model = Bambu Lab P1S" in lines and "; layer_height = 0.2" in lines
    )
    print(path.name, lines[2], lines[6])
    # Measure the long parallel walls. A constant G-code origin offset
    # cancels in all rail widths, inside gaps and center spacings.
    obj = None
    z = x = y = 0
    width = 0.42
    mode = ""
    walls = {}
    letters = {}
    layers = set()
    for line in lines:
        if line.startswith("; start printing object"):
            obj = int(line.split()[-1]) - 31
        if line.startswith("; stop printing object"):
            obj = None
        if line.startswith("; Z_HEIGHT:"):
            z = float(line.split()[-1])
        if line.startswith("; FEATURE:"):
            mode = line.split(": ")[1]
        if line.startswith("; LINE_WIDTH:"):
            width = float(line.split()[-1])
        if not line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            continue
        w = {
            k: float(v)
            for k, v in re.findall(r"([XYE])([-+.0-9]+)", line.split(";")[0])
        }
        X, Y = w.get("X", x), w.get("Y", y)
        if obj is not None and w.get("E", 0) > 0 and (X, Y) != (x, y):
            layers.add((obj, z))
            if 1.4 < z <= 2:
                letters.setdefault((obj, z), []).append((x, y, X, Y))
            if (
                z > 1.4
                and mode == "Outer wall"
                and abs(X - x) > 2
                and y == Y
                and line.startswith("G1 ")
            ):
                assert abs(width - 0.42) < 0.001
                walls.setdefault((obj, z), []).append((min(x, X), max(x, X), y))
        x, y = X, Y
    count = 0
    for i, g in enumerate(gauges):
        top = round(plate["objects"][i]["bbox"]["height"], 1)
        for z in np.arange(1, round(top * 5) + 1) / 5:
            assert (i, z) in layers
            if z <= 1.4:
                continue
            # A perimeter may start at a mid-wall seam. Join collinear segments.
            combined = []
            for a, b, q in sorted(walls[i, z], key=lambda v: (v[2], v[0])):
                if combined and combined[-1][2] == q and a - combined[-1][1] < 0.1:
                    combined[-1][1] = b
                else:
                    combined.append([a, b, q])
            rows = np.array([v for v in combined if v[1] - v[0] > 36])
            assert len(rows) == (8 if paired else 4), (path, i, z, rows)
            for group in np.array_split(rows[rows[:, 0].argsort()], 2 if paired else 1):
                q = np.sort(group[:, 2])
                centers = (q[2] + q[3] - q[0] - q[1]) / 2
                np.testing.assert_allclose(
                    [
                        centers,
                        q[1] - q[0] + 0.42,
                        q[3] - q[2] + 0.42,
                        q[2] - q[1] - 0.42,
                    ],
                    [g, WIDTH, WIDTH, g - WIDTH],
                    atol=0.012,
                )
                if paired is not None:
                    assert np.all(group[:, 1] - group[:, 0] > PAD - 1)
                    if z <= 2:
                        label = np.array(letters[i, z])
                        assert (np.abs(label[:, 1] - q.mean()) < 5).sum() > 25
                count += 1
    print("  wall section checks", count, "layers by object", len(layers))


def road(filename, paired, fleet):
    parts = list(placed(filename))
    assert len(parts) == 3
    for (letter, gauge), m in zip(SIZES.items(), parts):
        assert m.is_volume and m.body_count == 1 and abs(m.bounds[0, 2]) < 0.0001
        assert (m.bounds[0, :2] > 20).all() and (m.bounds[1, :2] < 236).all()
        m.apply_translation([*(-ctr(m)[:2]), 0])
        np.testing.assert_allclose(
            m.extents, [124.3 if paired else PAD, 38, 4.4], atol=0.0001
        )
        tops = m.vertices[m.vertices[:, 2] > 4.39]
        np.testing.assert_allclose(
            np.unique(tops[:, 1]),
            np.array([-gauge, -gauge, gauge, gauge]) / 2
            + np.array([-0.9, 0.9, -0.9, 0.9]),
            atol=0.0001,
        )
        np.testing.assert_allclose(
            np.unique(tops[:, 0]),
            [q + v for q in pads(paired) for v in (-PAD / 2, PAD / 2)],
            atol=0.0001,
        )
        ground = solid(m)
        # Small air allowance avoids coincident triangle faces. Contact support
        # and axial overlap are separately required by station and tread checks.
        distances = []
        for typ, parts_car in fleet:
            wheels = [p for p in parts_car if p.bounds[0, 2] < 0.1]
            frame = [p for p in parts_car if p.bounds[0, 2] > 0.1]
            xs = np.array([ctr(p)[0] for p in wheels])
            midpoint = (min(xs) + max(xs)) / 2
            assert abs(midpoint + 2.625) < 0.0001
            frame = solid(tr.util.concatenate(frame))
            # Re-phase wheelsets around their axle. The .004 mm bound for
            # fitted axis vs. bounding-box center is below our .02 mm allowance.
            trucks = []
            for p in wheels:
                c = ctr(p)
                trucks.append(solid(p).translate(-c).rotate([0, 37, 0]).translate(c))
            # Support one truck for singles, both for paired. Place outermost
            # axles symmetrically, then test a controlled short rolling stroke.
            for which in [0] if paired else [-1, 1]:
                offset = -midpoint - which * 36.75
                mask = np.ones(len(xs), dtype=bool) if paired else xs * which > 0
                for dx in [-8, 0, 8]:
                    moved = xs[mask] + offset + dx
                    assert (
                        np.max(
                            np.min(abs(moved[:, None] - np.array(pads(paired))), axis=1)
                        )
                        < PAD / 2 - 2
                    )
                    for dy in [-0.15, 0, 0.15]:
                        pos = [offset + dx, dy, 4.4 - 1.5 + 0.02]
                        distances.append(
                            ground.min_gap(
                                frame.translate(pos).translate([0, 0, -0.70]), 10
                            )
                        )
                        for wheel in trucks:
                            distances.append(ground.min_gap(wheel.translate(pos), 10))
                        gap, overlap = margins(gauge)
                        assert gap > abs(dy) and overlap - abs(dy) > 1.5
        print(
            "  ", letter, len(distances), "mesh gaps, minimum", round(min(distances), 5)
        )
        assert min(distances) > 0.005


if __name__ == "__main__":
    files = sys.argv[1:4]
    folder = Path(sys.argv[4])
    if len(sys.argv) > 5:
        check_original(sys.argv[5])
        check_radius(sys.argv[6])
    stations, play, yaw = inspect(files)
    assert abs(play[2] - 0.320) < 0.003
    for typ, a in [("engine", ENGINE), ("flatbed", BED)]:
        np.testing.assert_allclose(stations[typ], a, atol=0.0001)
    fleet = list(vehicles(files))
    straight_contact(fleet)
    validate_curve(fleet[0][1])
    for name, gauges in [
        ("Fleet", [31, 31.8, 31, 31.8]),
        ("Mini", [30.5, 30.2, 29.9, 29.6]),
    ]:
        slices(folder / name, gauges)
    for paired in [False, True]:
        name = NAMES[paired]
        slices(folder / name.split()[0], list(SIZES.values()), paired)
        road(name + ".3mf", paired, fleet)
    print("Centers | shoulder gap | tread overlap | margin with 0.15 mm per-side loss")
    for g in [31.8, 31, 30.5, 30.2, 29.9, 29.6]:
        gap, land = margins(g)
        print(g, round(gap, 3), round(land, 3), round(gap - 0.15, 3))
    for i, xx in enumerate((ENGINE, BED)):
        for R in [280.8, 1000]:
            for g in [29.9, 30.2, 30.5, 31, 31.8]:
                pos, v = best(
                    xx, R, g, 0.322, np.ceil(yaw[i].max() * 1000) / 1000, sweep=True
                )
                print("curve", len(xx), "axles", R, g, "best margin", round(v, 3))
                if i == 0 and g in SIZES.values():
                    assert v < 0 if R == 280.8 else v > 0
