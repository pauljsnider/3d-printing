"""Two views of the QA meshes. Run from Blender in the project directory."""

from pathlib import Path
import bpy as b
from math import pi

base = Path("orbit.py").read_text().split("out = os.environ")[0]
exec(compile(base, "orbit.py", "exec"))
other = b.data.objects.new("Rear", None)
s.collection.objects.link(other)
for original in list(root.children):
    twin = original.copy()
    s.collection.objects.link(twin)
    twin.parent = other
root.location.x = -0.046
root.rotation_euler[1] = -0.135
other.location.x = 0.046
other.rotation_euler[1] = pi + 0.24
s.render.resolution_x = 1560
s.render.resolution_y = 1080
cam.data.ortho_scale = 0.199
s.cycles.samples = 12
s.render.filepath = str(Path("Yeti V4 front and back.png").resolve())
b.ops.render.render(write_still=True)
