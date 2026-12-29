# Glacier Yeti

Original face-up articulated sculpt. The head and chest move together. Transverse captive hinges at the shoulders, wrists, waist, hips and knees connect ten pieces. The back is flat for bed contact. Fur covers the front of each joint, with visible gaps for movement. The projected footprint is 74.6 × 110.1 mm and the nose reaches 23.0 mm above the plate.

## Build and check

Use Python 3.12 with manifold3d 4.0.0, trimesh 5.2.6, numpy, scipy and networkx. Run in this folder.

1. Run `python glacier.py` to generate the STL and color meshes in glacier.json.
2. Run `python test_motion.py` to sample collisions at 5 degree steps on adjacent pairs. It checks 20 degrees in both directions and looks for initial contact farther on. Pairs on the other side are mirrored.
3. Run `python pose.py` to check a combined pose for intersections across all ten pieces and write bent.json.
4. Use `blender -b --factory-startup -P render.py` with Blender 4.5 for the printable pose, editable scene, GLB and two images. Use `POSE=bent blender -b --factory-startup -P render.py` for the flex view.

## Prototype

Keep original scale, print on the back, 0.4 mm nozzle, 0.2 mm layers, two walls, 15% infill, no supports or brim. The transverse openings bridge above the pins. The shaft radius is 1.72 mm and the bore radius is 2.28 mm. Each side of the middle knuckle has 0.525 mm clearance. Inspect the bridges and tapered hair before printing. A physical test is still needed for free movement and durability.

Bambu Studio P1S estimates include preparation. The single white STL project sliced at 1 h 28 min 35 s and 28.56 g. The white, dark blue and black multipart version sliced at 5 h 23 min 56 s and 97.21 g, including purge and tower material. Color IDs 1, 3 and 4 represent blue, black and white. The local slicer profile and generated outputs are kept separate from this source.
