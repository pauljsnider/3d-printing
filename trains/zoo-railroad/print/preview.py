import json
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.unit_settings.system = "METRIC"
s.unit_settings.length_unit = "MILLIMETERS"
s.world = bpy.data.worlds.new("Studio")
s.world.color = (0.34, 0.36, 0.42)
s.render.engine = "CYCLES"
s.cycles.samples = 12
s.cycles.use_denoising = True
s.render.resolution_x = 1520
s.render.resolution_y = 830
s.render.resolution_percentage = 100
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = -0.45


def mat(n, rgb):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = m.diffuse_color
    bs.inputs["Roughness"].default_value = 0.42
    return m


import sys

root = Path(sys.argv[-1]).absolute()
white = mat("White", (0.89, 0.9, 0.94))
red = mat("Vermilion", (0.56, 0.026, 0.015))
rail = mat("Black", (0.013, 0.017, 0.024))
objects = {}
for n, (v, f) in json.loads((root / "scene.json").read_text()).items():
    m = bpy.data.meshes.new(n)
    m.from_pydata([tuple(c * 0.001 for c in p) for p in v], [], f)
    m.update()
    o = bpy.data.objects.new(n, m)
    s.collection.objects.link(o)
    objects[n] = o
    m.materials.append(
        rail
        if n == "Track"
        else white
        if n.startswith(("Seats", "Wreath", "Sign"))
        else red
    )
    for p in m.polygons:
        p.use_smooth = True
    m.set_sharp_from_angle(angle=0.54)
    o.select_set(n != "Track")
bpy.ops.export_scene.gltf(filepath=str(root / "Holiday kit.glb"), use_selection=True)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, -0.00281))
bpy.context.object.data.materials.append(mat("Slate", (0.13, 0.17, 0.22)))


def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


for xyz, power, size in [
    ((-0.095, -0.11, 0.23), 0.92, 0.17),
    ((0.12, 0.12, 0.14), 0.67, 0.125),
    ((0.13, -0.18, 0.065), 0.42, 0.1),
]:
    bpy.ops.object.light_add(type="AREA", location=xyz)
    l = bpy.context.object
    l.data.energy = power
    l.data.shape = "DISK"
    l.data.size = size
    aim(l, (0, 0, 0.02))
bpy.ops.object.camera_add()
cam = bpy.context.object
s.camera = cam
cam.data.type = "ORTHO"
cam.data.clip_start = 0.001
cam.data.clip_end = 5


def shot(name, position, target, width):
    cam.location = position
    aim(cam, target)
    cam.data.ortho_scale = width
    s.render.filepath = str(root / (name + ".png"))
    bpy.ops.render.render(write_still=True)


bpy.context.preferences.filepaths.save_version = 0
shot("Holiday kit", (0.122, -0.36, 0.133), (0, 0, 0.033), 0.18)
bpy.ops.wm.save_as_mainfile(filepath=str(root / "Holiday kit.blend"))
objects["Track"].hide_render = True
s.render.resolution_x = 1000
s.render.resolution_y = 700
s.cycles.samples = 8
for name, side in [("Fork", -1), ("Hex", 1)]:
    objects[name].location.x = side * 0.012
    shot(name + " inlet", (side * 0.26, -0.153, 0.084), (side * 0.079, 0, 0.012), 0.053)
    objects[name].location.x = 0
objects["Sign A"].location = (0, -0.044, 0.049)
objects["Sign B"].location = (0, 0.044, 0.049)
objects["Canopy"].location.z = 0.067
objects["Left"].location = (0, -0.032, 0.049)
objects["Right"].location = (0, 0.032, 0.049)
objects["Clips"].location.z = 0.018
objects["Seats"].location.z = 0.044
objects["Fork"].location.x = -0.012
objects["Hex"].location.x = 0.012
for j in range(6):
    objects["Wreath " + str(j)].location = (0, -0.048 if j < 3 else 0.048, 0.049)
s.render.resolution_x = 1440
s.render.resolution_y = 1320
shot("Assembly", (-0.16, -0.34, 0.252), (0, 0, 0.068), 0.21)
