# Trail Four • prototype 1

**No glue needed.** Two axles, four pivot bolts and a lift-off canopy. This original, unpowered model takes its proportions from the [four-seat RZR photo on page 3 of Polaris's brochure](https://cdn-gen.polaris.com/crp/2015/documents/brochures/2014-orv-brochure.pdf#page=3). Approximately 173 × 92 × 83 mm over the tires and roof, excluding hardware. The four wheels turn independently. There is no drivetrain, steering linkage or door latch.

Run the preview script below to generate Closed.png and Open.png locally.

## Print

Open each STL separately in Bambu Studio at **100% in millimeters**. These are unsliced layouts. The hardware fits depend on scale. For a first P1S trial, try PLA, 0.4 mm nozzle, 0.20 mm layers, four walls and 15% infill. Split to objects to adjust supports independently, keeping the supplied orientations.

- **01 Chassis.stl** has the upright tub, inverted roof cage and four wheels with the detailed faces up. Support the fenders, bumpers, hinge ears, steering wheel and seat overhangs. Inspect the slices for trapped material in the horizontal axle channels. Keep the bores clear. Check the inverted cage braces and tread edges for unsupported islands.
- **02 Doors.stl** has two of each hand, standing on their sills. Use a small outer brim and support the raised trim as needed. Keep the vertical pivot bores clear.

These settings are starting points. Review the layer preview before printing. Fits, strength and support removal have not been physically tested.

## Hardware and assembly

Gather two M3 × 100 mm bolts, four M3 × 35 mm socket head bolts, six M3 nylon locknuts and twelve M3 flat washers about 0.5 mm thick. Prefer smooth shanks where the wheels turn. Hardware in the views is simplified.

1. Remove supports and brims. Check that a 3 mm shaft passes freely through each wheel and axle tunnel. Clear stray filament from the canopy sockets and hinge barrels.
2. Match each door with the relief facing out and its hinge toward the grille. Set the barrel between the two ears and drop a 35 mm bolt in from above. Install a locknut below with a thin wrench. Leave the door free to swing. Repeat for the other three doors.
3. For each axle, thread a 100 mm bolt through one washer, a wheel with the spokes facing out, two washers, the tub, two washers, the opposite wheel and one washer. Fit the locknut. Leave a little end play and check that both wheels coast and the threads engage the nylon.
4. With the sloping windshield posts toward the grille, lower the six roof pins evenly into the sockets. The canopy lifts off. If loose, shim the pins with thin tape. Lift the model by the tub.
5. Open each door and spin each wheel again. Stop if anything binds. Small loose parts and exposed hardware make this an adult-assembled prototype.

## Rebuild and test

Use Python 3.12 with trimesh, manifold3d, numpy, scipy, shapely and mapbox-earcut. Run `python trail.py` to generate both layouts and check the solids, hardware clearance, full tire envelopes and each door from 0° to 90° in 3° steps with its neighbor closed. Install vtk and run `python preview.py` to render both views. Generated files stay local.
