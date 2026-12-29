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

## Full-color digital QA revision

The full-color revision supersedes the original two-wall color settings above. Use three walls with the same nozzle, layer height, infill and orientation. The white-only version is unchanged. The sliced color revision estimated 5 h 49 min 46 s and about 106 g.

Run `python prep_qa.py` to consolidate same-material regions into qa.json. This removes two disconnected internal loops found in the initial slice. Package the three regions in the order Coat, Blue, Black with filament IDs 4, 1, 3 respectively. The local packaging helper and printer profiles are kept outside this repository.

To check the local export, install opencv-python-headless in addition to the geometry dependencies. Run `python qa_project.py .` from the project directory with qa.json, Yeti V3.stl and Yeti V3 Full Color QA.gcode.3mf. The check reads the embedded toolpaths without modifying them. It is specific to this centered single-plate project, the 113-layer profile, Bambu Studio 02.09.02.65 and the recorded XY placement. A different arrangement needs its own coordinate checks.

The path check samples the model at 0.05 mm XY pitch, connects overlapping regions on neighboring layers and repeats with 0.05 and 0.10 mm per-side expansion. It checks the three air gaps at each of nine hinge centerlines and requires ten distinct printed bodies. Connectivity does not predict sag, heat effects or actual mechanical strength.
