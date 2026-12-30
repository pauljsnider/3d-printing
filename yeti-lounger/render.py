"""Render chair and fit study using Blender, with Z up."""

import bpy as b, json, math
from mathutils import Vector
from pathlib import Path

b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 12
s.cycles.use_denoising = True
s.render.resolution_x = 1280
s.render.resolution_y = 850
s.render.resolution_percentage = 100
s.world = b.data.worlds.new("Day")
s.world.color = (0.32, 0.39, 0.46)
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"


def mat(name, color):
    m = b.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    return m


palette = [
    mat("Sea", (0.056, 0.255, 0.29)),
    mat("Blue", (0.005, 0.025, 0.28)),
    mat("Sakura", (0.81, 0.43, 0.63)),
    mat("Black", (0.003, 0.004, 0.006)),
    mat("Frost", (0.92, 0.95, 1)),
]
fig = []
for n, (c, v, f) in json.load(open("scene.json")).items():
    m = b.data.meshes.new(n)
    m.from_pydata([[x * 0.001 for x in p] for p in v], [], f)
    m.update()
    ob = b.data.objects.new(n, m)
    s.collection.objects.link(ob)
    m.materials.append(palette[c])
    for p in m.polygons:
        p.use_smooth = True
    m.set_sharp_from_angle(angle=0.48)
    if n == "Lounger":
        b.ops.export_scene.gltf(filepath=str(Path("Lounger.glb").resolve()))
    else:
        fig.append(ob)
b.ops.mesh.primitive_plane_add(size=3, location=(0, 0, -0.00001))
b.context.object.data.materials.append(palette[0])


def aim(ob, loc):
    ob.location = loc
    ob.rotation_euler = (
        (Vector((0, -0.009, 0.017)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    )


for p, energy, size in [
    ((0.09, -0.07, 0.17), 0.63, 0.098),
    ((-0.09, 0.11, 0.14), 0.46, 0.08),
]:
    b.ops.object.light_add(type="AREA")
    o = b.context.object
    aim(o, p)
    o.data.energy = energy
    o.data.size = size
b.ops.object.camera_add()
s.camera = cam = b.context.object
cam.data.type = "ORTHO"
cam.data.clip_start = 0.001
cam.data.ortho_scale = 0.178
aim(cam, (0.21, -0.141, 0.145))
b.ops.wm.save_as_mainfile(filepath=str(Path("Beach lounger.blend").resolve()))
for name in ["Fit", "Lounger"]:
    s.render.filepath = str(Path(name + ".png").resolve())
    b.ops.render.render(write_still=True)
    for t in fig:
        t.hide_render = True
for t in fig:
    t.hide_render = False
aim(cam, (0.24, 0.03, 0.046))
s.render.filepath = str(Path("Side.png").resolve())
b.ops.render.render(write_still=True)
