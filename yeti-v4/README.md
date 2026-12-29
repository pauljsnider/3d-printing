# Yeti V4

The shorter, turned-out feet have offset toes, a narrow arch and a larger big toe. The back uses a curved crown, overlapping swept fur and flat contact ridges around nine working clearances. The exact rear pattern is inferred from side views. The bed-facing surface area dropped from 3,845 mm² to 1,527 mm² based on triangle area in the Z=0 plane.

## Build

Use Python 3.12 with manifold3d 4.0.0, numpy, scipy, trimesh, networkx and rtree. Run in this folder.

1. Run `python yeti.py` for the STL and separate color geometry. Run `python prep_qa.py` for three consolidated printable color regions.
2. Run `python test_motion.py` for the shaft, clearance, bearing and adjacent motion sweeps. Run `python pose.py` for all ten bodies in a single bent pose.
3. Use `blender -b --factory-startup -P orbit.py` in Blender 4.5 for a turntable, GLB and editable scene. Use `PAIR=1 blender -b --factory-startup -P proof.py` for front and back together. The upright view is for inspection. The figure prints on its back.
4. Run `bash make360.sh` with Pillow and FFmpeg for HTML, GIF and MP4. Run `python test_viewer.py` with Playwright and Chrome to check controls.

## Full-color print

Use the local P1S project at 100%, textured PEI, 0.4 mm nozzle, 0.20 mm layers, three walls and 15% infill. No supports or brim. The estimate is 6 h 00 min 26 s including preparation. About 105 g total includes 31.48 g blue PLA, 2.58 g black and 70.92 g white. There are 123 filament changes. The print has not been physically tested.

For the local Bambu Studio 02.09.02.65 slice, run `python qa_project.py .` with opencv-python-headless installed and the exported Yeti V4 Full Color QA.gcode.3mf in this folder. The checks use the original XY placement and the 113-layer slice. The 19 first-layer contact regions join into ten distinct shells. No isolated layer starts were found at 0.05 mm XY sampling. Even with 0.10 mm per-side trace expansion the ten bodies stay separate. The gap check samples the hinge centerlines. Adjacent motion was checked in one-degree steps from 20° forward to 45° back.

Small hair tips and overhangs remain. Bed adhesion, sag across bridges and joint release cannot be guaranteed by a digital check. The printer profile, sliced file, renders, and generated assets stay local.
