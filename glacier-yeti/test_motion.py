from glacier import *

links = dict(
    chest=bed(chest + head),
    arm=arm,
    hand=hand,
    belly=belly,
    thigh=thigh,
    shin=shin + foot,
)
for a, b, (x, y) in [
    ("chest", "arm", shoulder),
    ("arm", "hand", wrist),
    ("chest", "belly", waist),
    ("belly", "thigh", hip),
    ("thigh", "shin", knee),
]:
    A = links[a]
    L = links[b]
    for sign in [-1, 1]:
        for step in range(0, 65, 5):
            q = (
                L.translate((-x, -y, -4.15))
                .rotate((step * sign, 0, 0))
                .translate((x, y, 4.15))
            )
            cut = A ^ q
            if cut.volume() > 0.0001:
                assert step > 20, (a, b, sign, step)
                print(
                    a,
                    b,
                    "hits at",
                    step * sign,
                    round(cut.volume(), 4),
                    np.round(cut.bounding_box(), 2),
                    flush=True,
                )
                break
        else:
            print(a, b, "clear to", 60 * sign)
