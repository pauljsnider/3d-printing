import numpy as np, trimesh as tm, json
from pathlib import Path
from scipy.spatial.transform import Rotation

base = Path("../Yeti V5") if Path("../Yeti V5").exists() else Path("../yeti-v5")


def pose(t):
    a = t.copy()
    x, y, z = a.bounds.mean(0)

    def turn(p, angle):
        r = Rotation.from_euler("x", angle, degrees=True).as_matrix()
        c = np.array([0, p, 3.62])
        a.vertices = (a.vertices - c) @ r.T + c

    if y < 0:
        if abs(x) > 21:
            if y < -18:
                turn(-15.1, -10)
            turn(4.6, -16)
        else:
            if y < -39:
                turn(-36.6, 12)
            if y < -26:
                turn(-24.72, -10)
            turn(0.2, -16)
    turn(0.2, 18)
    a.apply_translation([0, 0, 14.36])
    return a


if __name__ == "__main__":
    for m in tm.load(base / "Yeti V5.stl").split():
        if m.bounds.mean(0)[0] < -0.1:
            continue
        t = pose(m)
        print(t.bounds.round(1))
        print(
            [
                (y, round(float(p[:, 2].min()), 2))
                for y in range(-70, 55, 5)
                if len(p := t.vertices[abs(t.vertices[:, 1] - y) < 2.5])
            ]
        )


def world(m):
    t = m.copy()
    t.vertices = t.vertices[:, [2, 0, 1]] - [t.extents[2] / 2, 0, 0]
    return t


if __name__ == "__main__":
    import itertools

    chair = world(tm.load("Beach lounger.stl"))
    pieces = tm.load(base / "Yeti V5.stl").split()
    posed = [pose(t) for t in pieces]
    for a, b in itertools.combinations(posed, 2):
        assert a.intersection(b).volume < 0.0001
    for m in posed:
        vol = m.intersection(chair).volume
        print(m.bounds.mean(0).round(2), "overlap", vol)
        assert vol < 1e-6
    print("COM", tm.util.concatenate([chair] + posed).center_mass)
    data = {"Lounger": [2, chair.vertices.tolist(), chair.faces.tolist()]}
    for name, (c, v, f) in json.load(open(base / "yeti.json")).items():
        t = tm.Trimesh(v, f, process=False)
        if name in ("Coat", "Feet", "Hands", "Cuffs", "Nails"):
            t = tm.util.concatenate([pose(o) for o in t.split()])
        else:
            t = pose(t)
        data[name] = [c, t.vertices.tolist(), t.faces.tolist()]
    json.dump(data, open("scene.json", "w"))
