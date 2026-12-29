# Snowcap Yeti

A 97.7 × 79.4 × 9.8 mm face-up print with two pivoting arms and two pivoting legs. Each C-shaped bearing captures a barrel pin with 0.52 mm nominal radial clearance. The test sweeps one limb at a time with the other three centered. The pivots turn in the plane of the bed. This is a digital prototype. No physical fit test yet.

Run `python snow.py` with Python 3.12, manifold3d 4.0.0, trimesh 5.2.6, scipy and numpy. It checks the five closed bodies and independent motion, and writes a monochrome STL and color geometry JSON. From the same directory run `blender -b --factory-startup -P render.py` with Blender 4.5 to generate the editable scene, GLB and two views.

Print flat at 100%, 0.4 mm nozzle, 0.20 mm layers including first layer, 2 walls, 15% infill, no brim or supports. Keep the five bodies together. For a three-color STL set white through Z 8.0 mm, blue from layer 41, white from layer 44 and black from layer 47. Check the slice before printing. Watch the small teeth and tapered pad edges.

Bambu Studio P1S estimate for the multipart project with prime tower and three filament changes was 52m 55s including setup, 18.63 g total with 15.94 g in the model. An STL with manual changes may differ.
