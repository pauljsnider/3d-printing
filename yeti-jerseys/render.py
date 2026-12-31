"""Yeti jersey assembly proof from the same split volumes as the print."""

import json
import math
import os
from pathlib import Path

import bpy as b
from mathutils import Vector

b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 5
s.cycles.max_bounces = 3
s.cycles.use_denoising = True
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.world = b.data.worlds.new("Studio")
s.world.color = (0.23, 0.25, 0.33)
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"


def mat(n, rgb):
    m = b.data.materials.new(n)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = 0.51
    return m


colors = {
    1: mat("Royal blue", (0.006, 0.054, 0.43)),
    2: mat("Sakura pink", (0.89, 0.198, 0.435)),
    3: mat("Ink", (0.004, 0.004, 0.009)),
    4: mat("Ice", (0.92, 0.94, 0.97)),
}
yeti = json.loads(Path("../yeti-v5/qa.json").read_text())
jerseys = json.loads(Path("parts.json").read_text())


def assemble(style, x=0, back=False, toy=True):
    root = b.data.objects.new(style, None)
    s.collection.objects.link(root)
    for n, (c, v, f) in {**(yeti if toy else {}), **jerseys}.items():
        if n not in yeti and not n.startswith(style):
            continue
        m = b.data.meshes.new(n)
        m.from_pydata([tuple(t * 0.001 for t in pt) for pt in v], [], f)
        m.update()
        o = b.data.objects.new(n, m)
        s.collection.objects.link(o)
        m.materials.append(colors[c])
        if n in yeti:
            for poly in m.polygons:
                poly.use_smooth = True
            m.set_sharp_from_angle(angle=0.6)
        o.parent = root
        o.location = (0, 0.0075, -0.008)
    root.location.x = x * 0.001
    root.rotation_euler.y = math.pi if back else 0
    return root


def aim(o, p, target=(0, 0, 0)):
    o.location = p
    o.rotation_euler = (Vector(target) - Vector(p)).to_track_quat("-Z", "Y").to_euler()


for pos, pow, size in [
    ((-0.095, 0.13, 0.19), 0.49, 0.11),
    ((0.15, 0.035, 0.125), 0.24, 0.085),
    ((0.015, -0.115, 0.13), 0.15, 0.12),
]:
    b.ops.object.light_add(type="AREA")
    ob = b.context.object
    aim(ob, pos)
    ob.data.energy = pow
    ob.data.size = size
b.ops.object.camera_add()
cam = b.context.object
s.camera = cam
cam.data.type = "ORTHO"
aim(cam, (0, -0.018, 0.42))
b.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.029))
ground = b.context.object
ground.data.materials.append(mat("Backdrop", (0.081, 0.122, 0.19)))


def snap(n, w, h, size):
    s.render.resolution_x = w
    s.render.resolution_y = h
    cam.data.ortho_scale = size / 1000
    s.render.filepath = os.path.abspath(n + ".png")
    b.ops.render.render(write_still=True)


a = assemble("Pasquatch", -42)
q = assemble("Kelce", 42)
s.render.resolution_x = 1700
s.render.resolution_y = 1400
cam.data.ortho_scale = 0.173
s.unit_settings.system = "METRIC"
s.unit_settings.length_unit = "MILLIMETERS"
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath("Jerseys.blend"))
for root in [a, q]:
    b.ops.object.select_all(action="DESELECT")
    for child in [root] + list(root.children):
        child.select_set(True)
    root.location.x, old = 0, root.location.x
    root.rotation_euler.x = math.pi / 2
    b.ops.export_scene.gltf(
        filepath=os.path.abspath(root.name + ".glb"), use_selection=True
    )
    root.rotation_euler.x = 0
    root.location.x = old
snap("Front", 1480, 1160, 170)
a.rotation_euler.y = q.rotation_euler.y = math.pi
snap("Back", 1480, 1160, 170)
a.rotation_euler.y = 0.98
q.rotation_euler.y = math.pi - 0.95
ground.location.z = -0.055
snap("Sides", 1300, 960, 180)
# A single overview with readable fronts and backs. No figure meshes go onto the print plates.
a.rotation_euler.y = q.rotation_euler.y = 0
a.location.x = -0.12
q.location.x = 0.04
assemble("Pasquatch", -40, True)
assemble("Kelce", 120, True)
ground.location.z = -0.029
snap("Lineup", 2400, 965, 325)
