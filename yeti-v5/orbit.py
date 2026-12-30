import bpy as b, json, os
from mathutils import Vector

b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 4
s.cycles.use_denoising = True
s.render.resolution_x = 560
s.render.resolution_y = 700
s.render.resolution_percentage = 100
s.world = b.data.worlds.new("Sky")
s.world.color = (0.12, 0.16, 0.22)
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"


def mat(name, color):
    m = b.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = 0.44
    return m


colors = {
    1: mat("Marine", (0.003, 0.022, 0.28)),
    2: mat("Sakura", (0.81,0.43,0.63)),
    3: mat("Ink", (0.004, 0.004, 0.007)),
    4: mat("Snow", (0.81, 0.85, 0.90)),
}
for n, (c, v, f) in json.load(open("qa.json")).items():
    m = b.data.meshes.new(n)
    m.from_pydata([tuple(x * 0.001 for x in pt) for pt in v], [], f)
    m.update()
    ob = b.data.objects.new(n, m)
    s.collection.objects.link(ob)
    m.materials.append(colors[c])
    for poly in m.polygons:
        poly.use_smooth = True
    m.set_sharp_from_angle(angle=0.6)
if not os.environ.get("PAIR"):
    b.ops.export_scene.gltf(filepath=os.path.abspath("Yeti V5.glb"))
from math import pi, atan, sin, cos

s.render.use_persistent_data = True
s.cycles.max_bounces = 2
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.compression = 10
s.world.color = (0.20, 0.26, 0.37)
root = b.data.objects.new("Turntable", None)
s.collection.objects.link(root)
for ob in list(s.objects):
    if ob != root:
        ob.parent = root
        ob.location = (0, 0.00518, -0.008)
section = (
    [(-0.0602, 0.6)]
    + [
        (-0.0002 - 0.06 * cos(i * pi / 48), -0.045 - 0.06 * sin(i * pi / 48))
        for i in range(25)
    ]
    + [(0.5, -0.105)]
)
m = b.data.meshes.new("Cove")
m.from_pydata(
    [(x, y, z) for y, z in section for x in [-0.6, 0.6]],
    [],
    [(i, i + 1, i + 3, i + 2) for i in range(0, 2 * len(section) - 2, 2)],
)
ob = b.data.objects.new("Cove", m)
s.collection.objects.link(ob)
m.materials.append(mat("Lagoon", (0.042, 0.102, 0.135)))
for face in m.polygons:
    face.use_smooth = True


def aim(o, p):
    o.location = p
    o.rotation_euler = (-Vector(p)).to_track_quat("-Z", "Y").to_euler()


for p, power, size in [
    ((-0.125, 0.085, 0.10), 0.29, 0.060),
    ((0.11, 0.025, 0.1), 0.067, 0.10),
    ((0.015, 0.105, -0.047), 0.20, 0.065),
]:
    b.ops.object.light_add(type="AREA")
    o = b.context.object
    aim(o, p)
    o.data.energy = power
    o.data.size = size
b.ops.object.camera_add()
cam = b.context.object
s.camera = cam
cam.location = (0, 0.034, 0.35)
cam.rotation_euler = (-atan(0.034 / 0.35), 0, 0)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 0.135
cam.data.clip_start = 0.001
out = os.environ.get("FRAMES", "frames")
os.makedirs(out, exist_ok=True)
for i in [36, 0, 24, 18] if os.environ.get("PROOF") else range(72):
    root.rotation_euler[1] = -2 * pi * i / 72
    s.render.filepath = os.path.join(os.path.abspath(out), f"{i:03}.png")
    b.ops.render.render(write_still=True)

root.rotation_euler[1] = 0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath("Yeti V5.blend"))
