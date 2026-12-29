# Yeti V3

An original articulated snow creature with swept hair, an inset smile, curved fingers and a broad stance. The back and hidden bearing geometry are inferred. The head and chest move together. The shoulder, wrist, waist, hip and knee hinges connect ten separate shells. Finished envelope is 74.0 × 110.5 × 22.6 mm.

## Rebuild

Use Python 3.12 with manifold3d 4.0.0, trimesh 5.2.6, numpy, scipy, rtree and networkx. Run the commands from this directory.

1. Run `python yeti.py` for the whole STL and the separate color regions in yeti.json. The color indices 1, 3 and 4 correspond to blue, black and white.
2. Run `python wrist.py` to crop the right hand and cuff from the design for a small fit test.
3. Run `python test_motion.py` to check the exported shells, sample the pin, gap and bearing ring, and sweep adjacent pieces in one-degree steps from 20 degrees forward to 45 degrees backward.
4. Run `python pose.py` for a collision check between all ten pieces in the example pose. This writes bent.json.
5. Use Blender 4.5 with `blender -b --factory-startup -P render.py` for an editable scene, GLB and two renders. Set the environment variable POSE to bent for the flex view.

## Printing

Keep the back on the bed at 100% scale. The test slices used a 0.4 mm nozzle, 0.20 mm layers, two walls, 15% infill, no brim and no supports. The pin radius is 1.49 mm and the bore radius is 2.02 mm. Small bridges cross the pivots. Tapered hair and facial features include thin tips and steep overhangs. Physical movement and strength remain untested.

| P1S project | Total time including preparation | PLA |
| --- | --- | --- |
| Wrist in white | 13 min 31 s | 2.11 g |
| Full figure in white | 1 h 25 min 48 s | 27.23 g |
| Three colors | 5 h 40 min 39 s | 101.71 g |

The full color slice uses 123 filament changes. Its figure uses 27.71 g and the rest includes flushing and the prime tower. Generated files and local printer settings stay separate from the source.
