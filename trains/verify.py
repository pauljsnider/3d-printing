"""Check the four original printable parts. Run from the trains directory."""
from pathlib import Path
import numpy as np
import trimesh

for name in ("WILL", "MAX"):
    for style, width in (("snap", 124), ("cargo", 74)):
        path = Path("models") / f"{name}-{style}.stl"
        mesh = trimesh.load(path)
        if not mesh.is_volume or len(mesh.split()) != 1:
            raise ValueError(f"{path} needs a single closed solid")
        if not np.isclose(mesh.extents[0], width):
            raise ValueError(f"Unexpected width for {path}")
        print(path, mesh.extents.round(3))
