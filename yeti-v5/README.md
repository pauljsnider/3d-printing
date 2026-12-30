# Yeti V5

Original 115.19 mm print-in-place articulated figure with nine captive hinges. No glue needed. Print on the back. Forward-facing toes rise to 24.62 mm on the plate. The back has sculpted relief with flat contact ridges. The exact rear profile was inferred.

Use Python 3.12, manifold3d 4, numpy, scipy, trimesh, networkx, rtree and opencv-python-headless. Run yeti.py and prep_qa.py, then test_motion.py and pose.py. Run orbit.py from Blender 4.5 in this folder with PROOF=1 for four views plus the GLB and editable scene. Use PAIR=1 with proof.py for a two-view render.

Assign the four volumes in qa.json to the indicated slots in one multipart model. Use marine blue, Sakura pink, black and white PLA in that order. The machine-specific packaging script and profiles stay local. The Bambu P1S slice used a 0.4 mm nozzle, 0.2 mm layers, three walls, 15% infill, textured PEI, no supports or brim. Estimated 8 h 21 min and 139.5 g including 34.23 g in the figure.

Run qa_project.py . and check_nails.py against Yeti V5 Full Color QA.gcode.3mf in the project folder. These checks depend on the tested plate placement, 123 layers and tool numbering. The sampled toolpaths produced ten separate groups at nominal width and with each edge expanded by up to 0.10 mm. No isolated starts were detected. Motion sweeps check adjacent bodies from -20 to +45 degrees. Thin strands and steep overhangs remain. Physical adhesion, joint release and surface quality are unverified.
