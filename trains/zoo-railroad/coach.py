"""Blender 4.5 background script. Run with -- standard or -- access.
Dimensions in mm. Optional -- quick for proof views."""

import bpy as b, sys, random
from math import pi, sin, cos, copysign
from mathutils import Vector
from pathlib import Path

out = Path(__file__).parent
accessible = "access" in sys.argv
quick = "quick" in sys.argv
name = "Platform" if accessible else "Holiday"
b.ops.wm.read_factory_settings(use_empty=True)
scene = b.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "MILLIMETERS"
random.seed(88)


def mat(label, col, metal=0, rough=0.35):
    m = b.data.materials.new(label)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = tuple(
        (int(col[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)
    ) + (1,)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    return m


red = mat("Cherry enamel", "b8071c", 0.18, 0.23)
ruby = mat("Inset lacquer", "930d1c", 0.2, 0.29)
chrome = mat("Polished nickel", "e3e6e6", 0.87, 0.19)
steel = mat("Steel", "879297", 0.74)
black = mat("Cast iron", "242831", 0.48)
floor = mat("Tread plate", "42474b", 0.43)
cream = mat("Ivory", "fff2d7")
gold = mat("Safety yellow", "ffb620")
wood = [mat("Varnished maple", c, 0, 0.31) for c in ("e6ad70", "edb97e", "dca269")]
pine = [mat("Fir", c) for c in ("144234", "256046", "44775e", "e6eee4", "faf8ef")]
velvet = mat("Ribbon", "ec1b27")
groups = {}
part = "Chassis"


def mesh(m, v, f, bevel=0, smooth=False):
    vs, fs, sm = groups.setdefault((part, m, bevel), ([], [], []))
    n = len(vs)
    vs.extend([tuple(0.001 * t for t in pt) for pt in v])
    fs.extend([tuple(n + i for i in face) for face in f])
    sm.extend([smooth and len(face) == 4 for face in f])


def loft(m, rings, bevel=0, smooth=False):
    n = len(rings[0])
    k = len(rings) - 1
    f = [tuple(reversed(range(n))), tuple(range(k * n, (k + 1) * n))]
    for j in range(k):
        for i in range(n):
            a = j * n + i
            d = j * n + (i + 1) % n
            f.append((a, d, d + n, a + n))
    mesh(m, sum(rings, []), f, bevel, smooth)


def box(m, x, y, z, w, d, h, r=0.12):
    loft(
        m,
        [
            [
                (x + a * w / 2, y + c * d / 2, t)
                for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
            for t in (z - h / 2, z + h / 2)
        ],
        min(r, w * 0.41, d * 0.41, h * 0.41),
    )


def rod(m, a, bp, r, n=16, r2=None):
    a = Vector(a)
    bp = Vector(bp)
    t = (bp - a).normalized()
    u = t.orthogonal().normalized()
    v = t.cross(u)
    circle = [u * cos(i * 2 * pi / n) + v * sin(i * 2 * pi / n) for i in range(n)]
    loft(
        m,
        [
            [p + s * q for q in circle]
            for p, s in ((a, r), (bp, r if r2 is None else r2))
        ],
        0,
        True,
    )


def wire(m, pts, r, n=10):
    for a, c in zip(pts, pts[1:]):
        rod(m, a, c, r, n)


def loop(m, x, y, z, w, h, r):
    wire(
        m,
        [(x + w * cos(i * pi / 16), y, z + h * sin(i * pi / 16)) for i in range(33)],
        r,
    )


def side(m, outline, y, d, r=0.08):
    loft(m, [[(x, t, z) for x, z in outline] for t in (y + d / 2, y - d / 2)], r)


def label(txt, x, y, z, w, h, m, s):
    cu = b.data.curves.new(txt, "FONT")
    cu.body = txt
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    font = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
    if font.exists():
        cu.font = b.data.fonts.load(str(font))
    obj = b.data.objects.new(txt, cu)
    scene.collection.objects.link(obj)
    obj.location = (x * 0.001, y * 0.001, z * 0.001)
    obj.rotation_euler = (pi / 2, 0, pi if s > 0 else 0)
    cu.materials.append(m)
    b.context.view_layer.update()
    obj.scale = (w * 0.001 / obj.dimensions.x, h * 0.001 / obj.dimensions.y, 0.001)
    b.context.view_layer.objects.active = obj
    obj.select_set(True)
    b.ops.object.convert(target="MESH")
    obj.select_set(False)


# Running gear
box(red, 0, 0, 15.55, 132.75, 32.25, 2.6, 0.33)
box(floor, 0, 0, 16.96, 131, 30.7, 0.4)
box(black, 0, 0, 12.65, 119, 16, 3.2)
for s in (-1, 1):
    box(black, 65 * s, 0, 9.6, 11.75, 4.8, 2.5)
    rod(steel, (s * 68, 0, 8.3), (s * 68, 0, 11), 1.1)
    side(red, [(-34, 14.45), (-27, 8.1), (27, 8.1), (34, 14.45)], s * 15.25, 1.6)
    box(red, 0, s * 15.72, 15.95, 132, 0.7, 0.6)
    box(cream, -2, s * 16.055, 11.9, 41, 0.06, 3.96)
    label(
        "Kansas City Zoo Railroad presented by",
        -2 + 3.8 * s,
        s * 16.124,
        11.9,
        31,
        1.43,
        black,
        s,
    )
    label("CPKC", -2 - 15.84 * s, s * 16.124, 11.9, 6.6, 1.32, ruby, s)
    for x in (-21.9, 17.9):
        for z in (10.5, 13.3):
            rod(steel, (x, s * 16, z), (x, s * 16.125, z), 0.11)
    for x in (-62, 62):
        wire(
            red,
            [
                (x - 3, s * 14, 14.4),
                (x - 3, s * 14, 6),
                (x + 3, s * 14, 6),
                (x + 3, s * 14, 14.4),
            ],
            0.35,
        )
        box(floor, x, s * 14, 6.2, 5.9, 3, 0.45)
for mid in (-43.875, 44.625):
    box(black, mid, 0, 10.4, 27, 19, 5.8)
    for x in (mid - 7.5, mid + 7.5):
        rod(steel, (x, -15, 7.125), (x, 15, 7.125), 1.44)
        for s in (-1, 1):

            def disk(m, a, d, r):
                rod(m, (x, s * a, 7.125), (x, s * d, 7.125), r, 48)

            disk(black, 12, 13.875, 7.125)
            disk(steel, 13.875, 16.02, 5.615)
            disk(black, 15.9, 16.04, 5.22)
            disk(floor, 16, 16.06, 3.83)
            disk(black, 16, 16.08, 2.85)
            disk(steel, 16, 16.11, 1.58)
            disk(black, 16, 16.125, 0.84)
            for j in range(8):
                u = x + 3.43 * cos(j * pi / 4)
                v = 7.125 + 3.43 * sin(j * pi / 4)
                rod(chrome, (u, s * 16.05, v), (u, s * 16.12, v), 0.245, 6)
    for s in (-1, 1):
        box(black, mid, s * 11, 10, 27, 1.8, 4)
        box(black, mid, s * 14, 7.7, 4.4, 3.3, 8)
        for dx in (-1, 1):
            for i in range(6):
                rod(
                    steel,
                    (mid + dx, s * 15, 6 + i * 0.7),
                    (mid + dx, s * 15, 6.3 + i * 0.7),
                    0.77,
                )


# Slat seats and handrails
def wreath(x, s):
    y = s * 14.72
    for i in range(136):
        a = i * pi / 68
        u = cos(a)
        v = sin(a)
        p = Vector((x + 3.77 * u, y, 28.8 + 3.77 * v))
        for j in range(9):
            l = random.uniform(-1.09, 1.09)
            q = p + Vector(
                (l * u - v * 0.87, s * random.uniform(0.02, 1.16), l * v + u * 0.87)
            )
            rod(random.choice(pine[:3] if j < 4 else pine), p, q, 0.245, 5, 0.025)
    y = s * 15.48
    for d in (-1, 1):
        rod(velvet, (x, y, 25.2), (x + d * 1.13, y, 25.58), 0.22, 10, 0.62)
        rod(velvet, (x, y, 25.2), (x + d * 0.76, y, 23.46), 0.24, 8, 0.4)


def scroll(x, s):
    y = s * 15.07
    loop(cream, x, y, 21.6, 0.94, 0.94, 0.09)
    for d in (-1, 1):
        wire(
            cream,
            [
                (x + d * (1 + 3 * t / 24), y, 21.6 + j * 0.45 * sin(t * pi / 24))
                for t in range(25)
                for j in [d]
            ],
            0.08,
        )
        wire(
            cream,
            [
                (x + d * (1 + 3 * t / 24), y, 21.6 - d * 0.45 * sin(t * pi / 24))
                for t in range(25)
            ],
            0.08,
        )
        for j in (-1, 1):
            loop(cream, x + 1.03 * d, y, 21.6 + j * 0.77, 0.23, 0.22, 0.07)


for i in range(4 if accessible else 6):
    part = "Bench %02d" % (i + 1)
    x = -62 + 21 * i
    for j in range(5):
        box(wood[j % 3], x + 1.32 + j * 2.03, 0, 23.12, 1.85, 28, 0.88, 0.16)
    for j in range(4):
        box(wood[(j + 1) % 3], x + j * 0.27, 0, 25.13 + j * 2.43, 0.94, 28, 2.08, 0.13)
        for y in (-12, 0, 12):
            rod(
                chrome,
                (x - 0.56 + j * 0.27, y, 25.13 + j * 2.43),
                (x + 0.56 + j * 0.27, y, 25.13 + j * 2.43),
                0.165,
            )
    for y in (-12, 0, 12):
        box(black, x + 4.6, y, 22.27, 11.3, 0.87, 0.88)
        rod(black, (x - 0.75, y, 22.5), (x + 0.09, y, 32.9), 0.37)
        box(black, x + 4.8, y, 19.7, 1.5, 1.5, 5.1)
    for s in (-1, 1):
        y = 14.38 * s
        for dx in (0, 10.6):
            box(red, x + dx, y, 24.88, 1.31, 1.24, 15.7, 0.31)
        box(red, x + 5.3, y, 21.6, 11.8, 1.22, 3.8, 0.36)
        box(ruby, x + 5.3, s * 14.99, 21.6, 9.35, 0.13, 2.78)
        box(red, x + 5.3, y, 32.9, 9.25, 1.26, 1.26, 0.32)
        for dx in (2.65, 5.3, 7.95):
            rod(red, (x + dx, y, 23), (x + dx, y, 32.9), 0.38)
        for sign in (-1, 1):
            wire(
                red,
                [
                    (
                        x + 5.3 + sign * (4.1 + 1.2 * cos(a * pi / 20)),
                        y,
                        31.7 + 1.2 * sin(a * pi / 20),
                    )
                    for a in range(11)
                ],
                0.633,
            )
        scroll(x + 5.3, s)
        if i % 2 == 1:
            wreath(x + 5.3, s)
        rod(chrome, (x, y, 33), (x, y, 62.5), 0.5, 24)
        for z in (33.5, 61.3):
            rod(chrome, (x, y, z - 0.28), (x, y, z + 0.28), 0.79)
part = "End rails"


def barrier(x):
    for y in range(-14, 15, 2):
        rod(red, (x, y, 17), (x, y, 30), 0.57 if abs(y) == 14 else 0.3)
    for z in (18, 29.8):
        rod(red, (x, -14.4, z), (x, 14.4, z), 0.65)
    rod(chrome, (x, -14, z + 0.55), (x, 14, z + 0.55), 0.35)


barrier(65)
if accessible:
    barrier(38)
    for s in (-1, 1):
        for x in (38, 60):
            rod(chrome, (x, 14.33 * s, 17), (x, 14.33 * s, 62), 0.52)
    for z in (24, 31, 38):
        rod(chrome, (38, 14.3, z), (60, 14.3, z), 0.34)
    for i in range(13):
        for j in range(14):
            rod(
                steel,
                (39 + 2 * i, 2 * j - 13, 17.17),
                (39.79 + 2 * i, 2 * j - 12.3, 17.17),
                0.12,
                6,
            )
    for x in (40, 46.6, 53.3, 60):
        box(red, x, -14.8, 29, 1.17, 1.45, 24)
    for z in (17.6, 22.4, 41):
        box(red, 50, -14.8, z, 21, 1.52, 1.23)
    box(steel, 50, -14.8, 20.5, 19, 1.2, 4.7)
    box(gold, 50, -15.53, 22.8, 19, 0.3, 1.09)
    for slope in (-0.58, 0.58):
        for j in [i * 1.33 for i in range(-6, 21)]:
            a, c = sorted([(-j) / slope, (18 - j) / slope])
            a = max(-10, a)
            c = min(10, c)
            if c > a:
                rod(
                    red,
                    (50 + a, -14.97, 23 + j + a * slope),
                    (50 + c, -14.97, 23 + j + c * slope),
                    0.16,
                    7,
                )
    box(cream, 24, -16.055, 11.87, 4.91, 0.06, 5)
    loop(black, 23.7, -16.108, 11.35, 1.32, 1.32, 0.16)
    wire(
        black,
        [
            (23.51, -16.108, 13.5),
            (23.74, -16.108, 11.7),
            (25, -16.108, 11.7),
            (25.6, -16.108, 10.3),
            (26, -16.108, 10.5),
        ],
        0.18,
    )
    rod(black, (23.51, -16, 13.5), (23.51, -16.125, 13.5), 0.38)
part = "Canopy"


def roof(m, levels):
    def power(t):
        return copysign(abs(t) ** 0.18, t)

    loft(
        m,
        [
            [
                (l * power(cos(i * pi / 96)), w * power(sin(i * pi / 96)), z)
                for i in range(192)
            ]
            for z, l, w in levels
        ],
        0,
        True,
    )


roof(floor, [(61.33, 69.3, 15.91), (61.64, 69.8, 16)])
roof(chrome, [(61.55, 70, 16.085), (62.36, 70, 16.085)])
roof(
    red,
    [
        (
            62.32 + 3.75 * sin(i * pi / 32),
            65 + 5 * cos(i * pi / 32),
            12.16 + 3.91 * cos(i * pi / 32),
        )
        for i in range(17)
    ],
)
roof(
    red,
    [
        (
            65.8 + 3.69 * sin(i * pi / 32),
            57 + 6 * cos(i * pi / 32),
            8.4 + 2.58 * cos(i * pi / 32),
        )
        for i in range(17)
    ],
)
for s in (-1, 1):
    for x in range(-51, 52, 17):
        box(ruby, x, s * 10.88, 67.5, 12.4, 0.54, 2.75)
        box(chrome, x, s * 11.17, 67.51, 11.9, 0.19, 2.28)
    for x in range(-60, 61, 5):
        rod(steel, (x, s * 15.98, 61.96), (x, s * 16.125, 61.96), 0.131, 10)
    for x in range(-60, 61, 10):
        rod(chrome, (x, s * 15.45, 63.8), (x, s * 15.78, 63.8), 0.156, 10)


def assemble():
    for (title, m, r), (v, f, sm) in groups.items():
        if title == "End rails" and m == black:
            v = [(x, max(y, -0.016125), z) for x, y, z in v]
        me = b.data.meshes.new(title)
        me.from_pydata(v, [], f)
        me.update()
        me.polygons.foreach_set("use_smooth", sm)
        o = b.data.objects.new(title + " | " + m.name, me)
        scene.collection.objects.link(o)
        me.materials.append(m)
        if r:
            mod = o.modifiers.new("Edge radius", "BEVEL")
            mod.width = r * 0.001
            mod.segments = 4
            mod.harden_normals = True
    groups.clear()


assemble()
if not quick:
    b.ops.object.select_all(action="SELECT")
    b.ops.export_scene.gltf(
        filepath=str(out / (name + ".glb")), export_apply=True, use_selection=True
    )
    b.ops.object.select_all(action="DESELECT")
part = "Display track"
ground = mat("Slate", "535f6d", 0, 0.68)
tie = mat("Sleepers", "33313a", 0.06, 0.52)
box(ground, 0, 0, -7, 25000, 25000, 1, 0)
for x in range(-78, 79, 12):
    box(tie, x, 0, -5.12, 8, 44, 2.8, 0.42)
for s in (-1, 1):
    for z, w, h in ((-3.45, 3.42, 0.56), (-2.62, 0.95, 1.26), (-1.95, 1.8, 0.88)):
        box(steel, 0, 15.9 * s, z, 166, w, h)
    for x in range(-78, 79, 12):
        for y in (13.4, 18.4):
            rod(black, (x, y * s, -3.8), (x, y * s, -3.08), 0.66, 6)
assemble()


def aim(o, loc, at):
    o.location = Vector(loc) * 0.001
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def light(loc, size, w, power, color):
    l = b.data.lights.new("Softbox", "AREA")
    l.energy = power
    l.shape = "RECTANGLE"
    l.size = size * 0.001
    l.size_y = w * 0.001
    l.color = color
    o = b.data.objects.new("Softbox", l)
    scene.collection.objects.link(o)
    aim(o, loc, (0, 0, 28))


light((-64, -98, 182), 155, 95, 0.62, (1, 0.86, 0.72))
light((58, 88, 146), 176, 48, 0.87, (0.78, 0.89, 1))
light((120, -90, 61), 62, 94, 0.26, (1, 0.95, 0.92))
light((-125, 42, 55), 65, 106, 0.23, (1, 0.78, 0.61))
scene.world = b.data.worlds.new("Studio")
scene.world.color = (0.32, 0.37, 0.47)
cam = b.data.cameras.new("Catalogue")
camera = b.data.objects.new("Catalogue", cam)
scene.collection.objects.link(camera)
scene.camera = camera
cam.clip_start = 0.001
cam.lens = 57
scene.render.engine = "CYCLES"
scene.cycles.samples = 4 if quick else 28
scene.cycles.use_denoising = True
scene.view_settings.exposure = -0.68
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_percentage = 100
scene.render.resolution_x = 850 if quick else 2100
scene.render.resolution_y = 510 if quick else 1260
b.context.preferences.filepaths.save_version = 0
for i, pos in enumerate([(135, -242, 101), (-154, 230, 87)]):
    aim(camera, pos, (0, 0, 31))
    scene.render.filepath = str(
        out / (name + (" proof" if quick else "") + (" reverse" if i else "") + ".png")
    )
    if not i and not quick:
        b.ops.wm.save_as_mainfile(filepath=str(out / (name + ".blend")))
    b.ops.render.render(write_still=True)
