"""Re-import the printed solids and exercise the straight, unloaded V5 assembly."""

import json

from jerseys import (
    BACK,
    FRONT,
    HOOK,
    LATCH_X,
    SLOT_X,
    THICK,
    TONGUE,
    base,
    make,
    mesh,
    names,
    np,
    solid,
    tm,
)


def get(n, face):
    t = tm.load(n + (" Front.stl" if face else " Back.stl"))
    assert t.is_volume and t.body_count == 1 and abs(t.bounds[0, 2]) < 1e-4
    m = solid(t)
    return (
        m.rotate((0, 180, 0)).translate([0, 0, FRONT])
        if face
        else m.translate([0, 0, BACK])
    )


def flex(m, delta):
    # Small-deflection cantilever approximation at the leading tip, in the outward direction.
    t = mesh(m)
    v = t.vertices
    x, y, z = v.T
    mask = (
        (abs(x) > 14.8) & (y >= TONGUE[0] - 0.01) & (y <= TONGUE[1] + 0.01) & (z < 15.4)
    )
    u = np.minimum(1, np.maximum(0, (15.4 - z) / (15.4 - 3.71)))
    v[mask, 0] += np.sign(x[mask]) * delta * (u * u * (3 - u) / 2)[mask]
    return solid(t)


def audit():
    t = tm.load(base / "Yeti V5.stl")
    assert len(t.split()) == 10 and abs(t.extents[1] - 115.193) < 0.01
    toy = solid(t)
    middle = next(
        p for p in t.split() if abs(p.centroid[0]) < 2 and -23 < p.centroid[1] < -5
    )
    results = {"figure_mm": t.extents.tolist(), "belly_mm": middle.extents.tolist()}
    for n in [*names, "Waist check"]:
        front, back = get(n, True), get(n, False)
        assert abs((front ^ back).volume()) < 1e-6
        fit = {"shell_separation_mm": front.min_gap(back, 2)}
        for key, sgn, part in [("front", 1, front), ("back", -1, back)]:
            assert part.status().name == "NoError" and (part ^ toy).volume() < 1e-6
            # 0.5 mm samples along the assembly path. Between samples, translation is at most 0.25 mm.
            gap = min(
                part.translate((0, 0, sgn * d)).min_gap(toy, 1.0)
                for d in np.arange(0, 20.1, 0.5)
            )
            assert gap > 0.5, (n, key, gap)
            fit[key + "_path_min_sample_mm"] = gap
            if n != "Waist check":
                a, b, c = make(sgn == 1, n == names[1])
                assert abs(a.volume() - part.volume()) < 0.02
                assert (b ^ c).volume() < 1e-5
                assert abs(b.volume() + c.volume() - part.volume()) < 0.02
        # A rigid hook must catch under the lip. Both expanded hooks must fit through it.
        assert (front.translate([0, 0, 2]) ^ back).volume() > 1.0
        spread = flex(front, 0.82)
        assert (spread ^ toy).volume() < 1e-6
        for step in np.linspace(0, 6, 31):
            q = spread.translate((0, 0, step))
            assert (q ^ back).volume() < 1e-6 and (q ^ toy).volume() < 1e-6
        # Test an independent waist and one shoulder with the shell fixed to the upper body.
        if n != "Waist check":
            suit = front + back
            arm = next(
                p for p in t.split() if p.centroid[0] > 20 and p.centroid[1] > -11
            )
            for label, p, x, y in [
                ("waist", middle, 0, 0.2),
                ("right_shoulder", arm, 21.7, 4.6),
            ]:
                q = solid(p).translate((-x, -y, -3.62))
                samples = []
                for direction in [-1, 1]:
                    for angle in range(1, 46):
                        if (
                            suit
                            ^ q.rotate((angle * direction, 0, 0)).translate(
                                (x, y, 3.62)
                            )
                        ).volume() > 1e-5:
                            samples.append(direction * angle)
                            break
                    else:
                        samples.append(None)
                fit[label + "_first_contact_degrees"] = samples
        results[n] = fit
    results["latch_overlap_mm"] = SLOT_X - (LATCH_X - HOOK)
    results["swept_latch_travel_mm"] = 0.82
    results["estimated_nominal_outer_fiber_strain"] = (
        1.5 * THICK * results["latch_overlap_mm"] / (15.4 - 3.71) ** 2
    )
    return results


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
