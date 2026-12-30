# Yeti beach lounger

A one-piece miniature chaise with an 18° back, a low heel stop and two splayed feet. Sized to the original 115 mm V5. The 58 mm wide deck leaves room for the arms to hang at the sides. The PLA strength, surface friction and actual toy pose have not been physically tested.

Use Python 3.12 with numpy, scipy, shapely, trimesh, manifold3d and mapbox-earcut. Run chair.py to export the STL in mm in its print orientation. Keep the broad side profile on the bed. Use a single PLA with two walls, 0.20 mm layers, 0.4 mm nozzle and 15% infill, no supports or brim. The tested P1S slice estimates 20.50 g and 62 minutes including preparation.

For the optional fit check, build the sibling yeti-v5 with yeti.py and place its Yeti V5.stl and yeti.json together in that directory. Run fit.py, then run render.py from this folder under Blender 4.5 in background mode. The Yeti uses rigid rotations at the original hinge axes. The code tests for solid overlap in one pose. The center of mass is an approximation using uniform density. The preview includes the figure for scale. Only the chair is in the print.
