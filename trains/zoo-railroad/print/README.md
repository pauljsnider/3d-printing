# Holiday passenger car

Choose one project at 100% scale. The Full car folder has the chassis, two V2 forks and two V2 hex ends for two joints, and the removable coach. The Reuse flatcar folder has the coach alone. It needs the matching twin-slot flatcar and an existing V2 connector pair. Installing a car between two others takes two pairs.

| Project | Red PLA · 2 | White PLA · 4 | Total | Studio time |
|---|---:|---:|---:|---:|
| Full car | 77.36 g | 15.43 g | 92.79 g | 3 h 20 min |
| Reuse flatcar | 27.06 g | 15.43 g | 42.49 g | 1 h 34 min |

Totals use unrounded Bambu Studio 2.9.2.65 estimates. Allow extra material for loading and startup. Both projects print white first and red second with one filament change. Studio reports about 0.31 g outside the parts per project. Physical purge and start-up waste can differ. Keep the saved by-object order and positions. The two groups have 72.57 mm of horizontal clearance. Use the P1S, 0.4 mm nozzle, textured PEI, 0.20 mm layers, three walls and 10% infill. Leave supports, brim and prime tower off. Confirm the spool mapping before printing.

## Assembly

1. Let the bed cool. Check that the four axle units roll and both trucks pivot. If reusing a name car, remove its name insert without twisting the deck. Check that the red mount has two flexible clips on 46 mm centers. Test the clips gently in the empty deck and release them from below. Stop if they bind.
2. Dry-fit the upper body first. Center the flat face of the 64 mm red mount under the white floor with the spring tips pointing down. Leave 30 mm of floor beyond each end and 3.6 mm along each side. The clips sit along one long edge. Point that edge toward the matching slots.
3. Use small amounts of PLA-compatible adhesive on the fixed upper body joints only. Bond the mount to the floor. Attach the two identical side frames along the floor edges with the lower rails flush with the underside. Line the narrow posts up with the seat backs. The wider open end bay should match on both sides.
4. Center a white KANSAS CITY ZOO sign on the broad red panel below each roof edge. Check that each reads correctly from outside before bonding. Dab adhesive on the solid border only to keep the letters clear. Bond the six white wreaths, bows down, to the second, fourth and sixth bench guards on each side counting from the end nearest a seat back. Center the roof, raised tier up, with 7.5 mm of overhang at each end. Let all joints cure off the chassis. Keep glue off the latches, deck, wheels and connectors.
5. Support the deck and seat the clips at the mount, pressing through the open bays instead of pushing on the roof. Carry the car by its chassis. Find the shaped opening in the center of each end beam below the deck. These are separate from the two top slots for the coach body. Fit the fork to the rear of the leading car and the hex to the front of the trailing car, ridges up. Lower the hex into the fork. For a middle car, insert the second fork into the coach’s rear socket and the second hex into the following car’s front socket. Leave unused end sockets empty.
6. Roll slowly by hand in both directions over a straight, seam and curve before adding more cars. Stop for rubbing, wheel lift or stressed clips. Small loose parts require adult handling.

## Checks and limitations

The car measures 141.75 × 32.25 × 69.72 mm before the projecting connector. The exported chassis, including both inlet profiles, matched both original flatcar meshes within 0.0001 mm. All four connector meshes matched the V2 originals. The model cleared 50 tabletop curve positions with 0.03 mm contact relief. Both ends cleared a locomotive and a flatcar on the modeled tabletop turns, straight and 1 m radius turns. This is a static clearance study. Clip force, adhesion, tipping and running fit need a physical trial.

Both mesh checks passed with thin-edge and overhang warnings. The complete plate has 24 closed solids and the reuse plate has 13. Inspect the clips, bridges, wheels and fine wreath edges after printing. The sliced extrusion check found no disconnected layer islands at 1/12 mm sampling. The printed version simplifies the original sign, paint, hardware and canopy details to keep color changes low.

## Rebuild

Use the train repository Python dependencies plus Pillow. Supply your own matching four-component flatcar project as the template. Its components must be name inserts, V2 pairs and the two flatcars, in that order. The original meshes and Studio profiles stay local.

```sh
python kit.py "$TEMPLATE" full
python kit.py "$TEMPLATE" reuse reuse
python verify.py "$REFERENCE_DIR" full
python verify.py "$REFERENCE_DIR" reuse
blender -b --factory-startup --python-exit-code 1 -P preview.py -- full
```

The reference directory for verification needs the matching pink locomotive and flatbed project with the white name and the original twin flatcar project with white names and both tabletop full-rail plates in their saved orientations. Slice each project separately without rearrangement. Run `python paths.py path/to/plate_1.gcode` on each Bambu Studio slice. The path check assumes the saved coordinates, object IDs and white-first order.
