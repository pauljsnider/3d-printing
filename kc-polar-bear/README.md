# KC Polar Bear

## Blue scarf, 127 mm, v4

Print v4 in white PLA (body and head) and v4.1 in blue PLA (collar and scarf ends). Both projects are in the 127 mm/Blue folder. Both use a P1S, 0.4 mm nozzle, textured PEI, PLA Basic, 0.20 mm Standard, Arachne, two walls, 5% adaptive cubic infill, four top and three bottom layers, rear seam, no brim and no prime tower. White uses automatic tree supports from the bed only at a 20° threshold with one support wall and 2° branch diameter angle. Blue needs no supports.

Bambu Studio 02.09.02.65 estimated 60 min 32 s for white and 13 min 41 s for blue. Allow about 74 minutes and 23.64 g combined, 66% less total filament than v3. Both plates sliced without warnings and with zero in-print filament changes. Allow for normal startup purge, the plate swap and assembly. A support-free white trial flagged floating regions. Both meshes passed closure and intersection checks with thin edges and overhangs flagged. Keep at full size and check the lettering, fringe and support contacts before printing. No physical test yet.

Dry-fit all four pieces. The collar sits wider side down with its flat facing forward. Center the head on top and face the nose toward the label. Align the scarf knot on the collar flat with the longer end on the viewer’s left. Use PLA-compatible glue on the flat contacts. The black areas shown in Blue.png are a paint guide. Use a fine black paint pen on the raised letters, eyes, nose and mouth.

To rebuild in a fresh scratch directory, put the original GLB beside balanced.py, plaque.py, blue.py and preview_blue.py. Use the dependencies listed below. Run python blue.py to produce the two plate meshes White.stl and Blue.stl. Keep the plate layouts at 100% scale. Render the assembled parts with Blender 4.5 in background mode using preview_blue.py.

## Earlier Kansas City Zoo edition

Use the v3 bear with the same v2.1 red scarf described below. The 127 mm bear has a white beveled ledge on the front of the base with raised black lettering. The footprint is 51.9 × 46.9 mm. The labeled bear sliced at 2 h 58 min 37 s and 67.40 g. Including the scarf, allow 3 h 10 min 20 s and 69.11 g before assembly. The estimate is from Bambu Studio, with no physical test.

Run plaque.py after balanced.py and before importing the bear parts. Install fonttools alongside the mesh dependencies. The default font is the local macOS Arial Bold. An optional first argument selects another TrueType font. Verify lettering again if changing fonts. Use the Snow, Scarlet and Onyx meshes from the labeled folder together at their original coordinates. Use Arachne walls to preserve thin strokes. Check black lettering at 4.4 and 4.6 mm in Preview. Use the original flat.stl for the red accessory.

## 127 mm three-color edition

The assembled model measures 51.9 × 42.3 × 127 mm. Both prints use a P1S with a 0.4 mm nozzle, textured PEI, Bambu PLA Basic, two walls, 10% adaptive cubic infill, five top layers and three bottom layers.

1. Print the upright bear in white, red and black with AMS. Use 0.20 mm Standard, rear seam, automatic tree supports on the bed only with a 28° threshold and a prime tower. Verify spool mapping and flushing volumes for the actual PLA. The red collar spans 95.6 to 105.2 mm. The eyes, nose and mouth are black. The estimated time is 2 h 52 min 20 s and the material estimate is 65.25 g.
2. Print the scarf knot and tails together in matching red, flat side down, at 0.16 mm Optimal without supports. Allow 11 min 43 s and 1.71 g.
3. Remove supports. Dry-fit the scarf between the paws with the long end on the viewer’s left. Align the knot with the flat on the red collar. Use a little PLA-compatible adhesive on the flat mating surfaces.

Bambu Studio 02.09.02.65 sliced both without warnings. The combined estimate is 3 h 04 min and 66.96 g before assembly. No physical test has been performed.

### Rebuilding the parts

Generate the original GLB using bear.py as described below. Work in a scratch folder with the GLB, numpy, trimesh and manifold3d. Run balanced.py and then accessory.py. Import Snow.stl, Scarlet.stl and Onyx.stl simultaneously as parts of one object, preserving their shared origin. Assign white, red and black respectively. Print flat.stl on its own plate. Tails.stl is the assembled scarf position and Ivory.stl is the combined reference shape. Neither is an extra component.

## Earlier 90 mm draft

Print upright as one 90 mm figure. Use white PLA and color the scarf red and the eyes and nose black after printing. The raised paws, sloped undersides and integrated scarf replace the original pose and loose fringe. The stone base is thinner and smaller. Check the short bridge between the legs and the underside of the muzzle on the first print.

## P1S settings

Use a 0.4 mm nozzle, textured PEI and Bambu PLA Basic. Start from 0.28 mm Extra Draft with a 0.20 mm first layer, two walls, three top and bottom layers, 6% adaptive cubic infill and a rear seam. Leave supports and brim off. Keep normal startup and priming enabled.

Bambu Studio 02.09.02.65 estimated 34 min 03 s and 9.02 g, compared with 45 min 35 s and 11.87 g for 0.20 mm Standard on the same geometry. Both include estimated startup time. Actual time and startup waste vary. The model passed a digital slice check only.

## Rebuild

Run bear.py in a fresh Blender background process from this folder to regenerate the original GLB and renders. This replaces the scene and writes files in the working directory. With Python 3.12 install numpy, scipy, trimesh, networkx, scikit-image, manifold3d and fast-simplification, then run `python fast.py` beside the GLB. Import the resulting STL at 100% in millimeters. The flat base sits at Z zero.
