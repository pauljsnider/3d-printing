from itertools import combinations
from math import cos, radians

from kit import Path, at, intersect, json, np, placed, put, s, sys, t, turn, up

sky = Path(sys.argv[1])
out = Path(sys.argv[2])
mad = next(sky.glob("*Pink locomotive and flatbed*white name.3mf"))
k, sg, en, le, fc = placed(mad)
eng = at(up(at(en, -122, -166, -16.125), 90), 0, 0, 21.798785)
wag = at(up(at(fc, -126, -224, -16.125), -90), 0, 0, 13.310814)


def fix(m):
    return at(m, *-m.bounds.mean(0))


def clear(p, q, tol=0.0001):
    if (
        np.minimum(p.bounds[1], q.bounds[1]) - np.maximum(p.bounds[0], q.bounds[0])
        < 1.0e-6
    ).any():
        return 0
    v = abs(intersect(p, q))
    assert v < tol, (v, p.bounds, q.bounds)
    return v


parts = placed(next(out.glob("*.3mf")))
for m in parts:
    assert m.is_volume and m.area_faces.min() > 0 and abs(m.bounds[0, 2]) < 0.0001
    assert (m.bounds[0, :2] > 4).all() and (m.bounds[1, :2] < 252).all()
    assert s.box(*m.bounds[:, :2].flatten()).disjoint(s.box(0, 0, 18, 28))
for a1, b1 in combinations(parts, 2):
    clear(a1, b1)
gap = min(p.bounds[0, 0] for p in parts[:9]) - max(p.bounds[1, 0] for p in parts[9:])
print("closed solids", sum(len(p.split()) for p in parts), "sequential gap", gap)
assert gap > 68 and max(p.extents[2] for p in parts) < 34
t.util.concatenate(parts).export(out / "plate.stl")
if len(parts) == 13:
    sys.exit()
seats, *rest = parts
clip, left, right, roof, car1, keys1 = rest[8:]
keys1 = turn(keys1, -90)
for p, q in [(car1, fc), *zip(keys1.split(), k.split()[:4])]:
    assert sorted(map(tuple, np.sort(p.faces, axis=1))) == sorted(
        map(tuple, np.sort(q.faces, axis=1))
    )
    delta = abs(fix(p).vertices - fix(q).vertices).max()
    print("original part maximum vertex delta mm", delta)
    assert delta < 0.0001
deck = at(up(fix(car1), -90), 0, 0, 13.310814)
carrier = at(up(put(clip, 0, 1.075, 0), 90), 0, 9.2, 25.124814)
lift = intersect(deck, at(carrier, 0, 0, 0.65))
print("Latch interference on 0.65 mm lift", lift)
assert lift > 0
z = carrier.bounds[1, 2]
load = [
    carrier,
    put(turn(seats, -90), 0, 0, z),
    put(up(left, 90), 0, -13.8, z),
    put(up(right, 90), 0, 13.8, z),
    put(roof, 0, 0, z + 34),
]
for j, p in enumerate(rest[:6]):
    load.append(put(up(p, 90), [-34, 8, 50][j % 3], -15.4 if j < 3 else 15.4, z + 4.9))
for j, plaque in enumerate(rest[6:8]):
    front_sign = up(turn(plaque, -90), 90)
    load.append(put(turn(front_sign, 180 * j), 0, 15.2 if j else -15.2, z + 26.3))
for p, q in combinations([deck] + load, 2):
    clear(p, q)
print("size", t.util.concatenate([deck] + load).extents)
# Reconstruct the 24-inch layout with the full-rail revision from both plates.
track = []
for i in (1, 2):
    path = next(sky.glob("Tabletop*Plate " + str(i) + "*"))
    for j, m in enumerate(placed(path)):
        m = at(m, -129.52171706, 226.47284681 - j * 56.1, -1.4)
        rr = np.linalg.norm(m.vertices[m.vertices[:, 2] > 1.39, :2], axis=1)
        assert (
            max(
                np.min(
                    abs(rr[:, None] - np.array([274.3, 276.1, 285.5, 287.3])), axis=1
                )
            )
            < 0.0001
        )
        track.append(turn(m, -45 * len(track)))
print("Track seam overlaps", [clear(track[i - 1], track[i]) for i in range(8)])
fork, hexend = keys1.split()[:2]
a = at(fix(fork), 8.287 - 3.04 - 0.2199, 0, 11.02)
b = at(fix(turn(hexend)), -6.043 + 3.04 - 0.73355, 0, 11.02)


def flex(m, iscar, angle):
    parts = m.split()
    fore, aft, px = (
        ([4, 5, 6], [0, 2, 3], 3) if iscar else ([0, 1, 2, 8], [3, 4, 5, 7], 4.26372)
    )
    ms = [
        at(
            turn(at(p, -px, 0, 0), -angle if i in fore else angle if i in aft else 0),
            4.122,
            0,
            0,
        )
        for i, p in enumerate(parts)
    ]
    for p, q in combinations(ms, 2):
        clear(p, q, 0.0001 if iscar else 0.001)
    return t.util.concatenate(ms)


h = 15.509033
d = 2.85
r0 = 277.76 + d * 0.65
r = (r0 - 0.71639155 - d * 1.35) / cos(radians(h))
dx = 2.26937903
roll = -1.85068626
ph = 4.38243899
assembly = t.util.concatenate([deck] + load)
for sign in [-1, 1]:
    running = flex(assembly, True, sign * d)
    wheelpts = [
        p.vertices[p.vertices[:, 2] < 0.065]
        for p in running.split()
        if len(p.faces) == 1486
    ]
    assert len(wheelpts) == 4
    radial = abs(
        np.linalg.norm(np.vstack(wheelpts)[:, :2] + [0, r0 * sign], axis=1) - 280.8
    )
    print("Wheel rim distance from track center", sign, radial.min(), radial.max())
    assert radial.min() > 6.5 and radial.max() < 17.5

    def ride(q, ang):
        return turn(at(q, 0, r0 * sign, 0), ang * sign)

    c1 = at(turn(a, 180 + (roll + ph) * sign), dx, r * sign, 0)
    c2 = at(turn(b, 180 + (roll - ph) * sign), dx, r * sign, 0)
    for sample in [flex(eng, False, sign * d), flex(wag, True, sign * d)]:
        for first, second in [(running, sample), (sample, running)]:
            pair = [ride(first, -h), ride(second, h), c1, c2]
            for p, q in combinations(pair, 2):
                clear(p, q)
    print("Both ends coupled to engine and flatbed clear", sign)
    # Nominal contact is relieved 0.03 mm for the boolean clearance check.
    arc = t.util.concatenate([at(track[i], 0, 0, -0.03) for i in [7, 0, 1]])
    for angle in np.linspace(-22.5, 22.5, 25):
        clear(turn(at(running, 0, r0 * sign, 0), angle + (180 if sign < 0 else 0)), arc)
    print("25 full rail crossing positions clear", sign, flush=True)

viz = dict(
    zip(
        ["Flatcar", "Clips", "Seats", "Left", "Right", "Canopy"]
        + ["Wreath " + str(i) for i in range(6)]
        + ["Sign A", "Sign B"],
        [deck] + load,
    )
)
viz["Fork"] = at(fix(fork), -73.3849, 0, 11.02)
viz["Hex"] = at(fix(turn(hexend)), 72.43145, 0, 11.02)
_, stock, first, second = placed(next(sky.glob("*coupler fit*white names.3mf")))
for original in [first, second]:
    assert sorted(map(tuple, np.sort(original.faces, axis=1))) == sorted(
        map(tuple, np.sort(car1.faces, axis=1))
    )
    err = np.max(abs(fix(original).vertices - fix(car1).vertices))
    print("Full flatcar including both sockets, max vertex error mm", err)
    assert err < 0.0001
for p, q in zip(keys1.split(), stock.split()[:4], strict=True):
    assert np.max(abs(fix(p).vertices - fix(q).vertices)) < 0.0001
print("All four V2 connectors match")
for p, q in combinations(viz.values(), 2):
    clear(p, q)
viz["Track"] = at(turn(track[0], 180), 0, 280.8, -1.4)
(out / "scene.json").write_text(
    json.dumps({n: [m.vertices.tolist(), m.faces.tolist()] for n, m in viz.items()})
)
# Existing larger circle, 31.8 mm rail centers. Include the locomotive lettering.
radius = (1002.29**2 - 77.29**2) ** 0.5
delta = np.degrees(2 * np.arcsin(77.29 / 1002.29))
loco = t.util.concatenate(
    [eng, at(up(at(le, -122, -166, -16.125), 90), 0, 0, 21.798785)]
)
for sample, front, back in [(wag, 70.125, 70.125), (loco, 71.38872, 68.86128)]:
    for rev in [False, True]:
        pair = [(sample, front, back), (assembly, 70.125, 70.125)]
        if rev:
            pair.reverse()
        cars = []
        for i, (m, f, bk) in enumerate(pair):
            end = (
                at(fix(turn(hexend)), f + 3.04 - 0.73355, 0, 11.02)
                if i
                else at(fix(fork), -bk - 3.04 - 0.2199, 0, 11.02)
            )
            clear(m, end)
            cars.append(at(t.util.concatenate([m, end]), 77.29 - f - 6.043, 0, 0))
        for bend in [-1, 0, 1]:
            if bend:
                clear(
                    at(cars[0], 0, bend * radius, 0),
                    turn(at(cars[1], 0, bend * radius, 0), bend * delta),
                )
            else:
                clear(cars[0], at(cars[1], -154.58, 0, 0))
print("Straight and 1 m curves clear, both ends and directions")
