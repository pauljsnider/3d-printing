# KC Polar Bear

Print upright as one 90 mm figure. Use white PLA and color the scarf red and the eyes and nose black after printing. The raised paws, sloped undersides and integrated scarf replace the original pose and loose fringe. The stone base is thinner and smaller. Check the short bridge between the legs and the underside of the muzzle on the first print.

## P1S settings

Use a 0.4 mm nozzle, textured PEI and Bambu PLA Basic. Start from 0.28 mm Extra Draft with a 0.20 mm first layer, two walls, three top and bottom layers, 6% adaptive cubic infill and a rear seam. Leave supports and brim off. Keep normal startup and priming enabled.

Bambu Studio 02.09.02.65 estimated 34 min 03 s and 9.02 g, compared with 45 min 35 s and 11.87 g for 0.20 mm Standard on the same geometry. Both include estimated startup time. Actual time and startup waste vary. The model passed a digital slice check only.

## Rebuild

Run bear.py in a fresh Blender background process from this folder to regenerate the original GLB and renders. This replaces the scene and writes files in the working directory. With Python 3.12 install numpy, scipy, trimesh, networkx, scikit-image, manifold3d and fast-simplification, then run `python fast.py` beside the GLB. Import the resulting STL at 100% in millimeters. The flat base sits at Z zero.
