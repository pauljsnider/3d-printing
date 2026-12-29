import bpy as b, json, os
from mathutils import Vector

b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 10
s.cycles.use_denoising = True
s.render.resolution_x = 1120
s.render.resolution_y = 1280
s.render.resolution_percentage = 100
s.world = b.data.worlds.new("Sky")
s.world.color = (0.24, 0.3, 0.39)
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
    3: mat("Ink", (0.004, 0.004, 0.007)),
    4: mat("Snow", (0.86, 0.89, 0.93)),
}
bent = os.environ.get("POSE") == "bent"
for n, (c, v, f) in json.load(open("bent.json" if bent else "glacier.json")).items():
    m = b.data.meshes.new(n)
    m.from_pydata([tuple(x * 0.001 for x in pt) for pt in v], [], f)
    m.update()
    ob = b.data.objects.new(n, m)
    s.collection.objects.link(ob)
    m.materials.append(colors[c])
    for poly in m.polygons:
        poly.use_smooth = True
    m.set_sharp_from_angle(angle=0.6)
path = lambda n: os.path.abspath("Glacier" + n)
if not bent:
    b.ops.export_scene.gltf(filepath=path(".glb"))
b.ops.mesh.primitive_plane_add(size=2, location=(0, 0, -0.00006))
b.context.object.data.materials.append(mat("Slate", (0.043, 0.128, 0.165)))


def aim(o, p):
    o.location = p
    o.rotation_euler = (
        (Vector((0, -0.004, 0.006)) - o.location).to_track_quat("-Z", "Y").to_euler()
    )


for pos, power, size in [
    ((-0.07, 0.07, 0.13), 0.24, 0.065),
    ((0.08, -0.03, 0.12), 0.086, 0.07),
]:
    b.ops.object.light_add(type="AREA")
    l = b.context.object
    aim(l, pos)
    l.data.energy = power
    l.data.size = size
b.ops.object.camera_add()
cam = b.context.object
s.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = 0.131
cam.data.clip_start = 0.001


def draw(n, p):
    aim(cam, p)
    s.render.filepath = path(n + ".png")
    b.ops.render.render(write_still=True)


if bent:
    cam.data.ortho_scale = 0.126
    draw(" flex", (0.285, -0.055, 0.138))
else:
    draw("", (0.001, -0.043, 0.32))
    b.ops.wm.save_as_mainfile(filepath=path(".blend"))
    draw(" side", (-0.16, -0.18, 0.23))
