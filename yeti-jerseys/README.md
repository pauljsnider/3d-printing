# V5 snap jerseys

**No glue needed.** Each jersey uses a front shell with two spring hooks and a back shell with two catch windows. The waist check is a separate, shorter pair cut from the same geometry. The figure is shown for scale and is not included on any plate.

Designed around the [115.19 mm V5](../yeti-v5/README.md) with the waist straight and arms down. The hard shell restricts those joints. Take the jersey off before bending the figure or using the lounger. The fit and snap durability still need a physical test.

## Printing and fitting

1. Keep the original orientation and 100% scale for a full-size V5. Both decorated faces print against the plate. The snaps point up. The single-color waist test takes about 18½ minutes on a P1S. Start with that pair. The taller tabs belong at the front.
2. Once cool, check that the little rectangular windows are clear. First try the two pieces together off the figure. The hooks should ride over the lips and catch in the windows. Release one side at a time by gently lifting the hook outward with a fingernail. Stop for stress whitening, tightness or cracking.
3. For the test, place the rear band across the belly with the narrower spacing between the inner guides toward the head. Align the front band and press the two sides gently and evenly. The band checks the waist and latches only.
4. For a jersey, lay the back shell lettering down. Set the Yeti on it face up, with shoulders inside the curved caps. Set the V-neck below the beard and bring the front straight down. The shoulder caps meet with a small gap. Press at the waist beside the clips. Do not squeeze the face or pull on the arms.

Use PLA with a 0.4 mm nozzle, 0.20 mm layers, Arachne, three walls, 15% infill and no supports. The latches print upright. They are more vulnerable to layer separation than an in-plane flexure. Allow for the 6.2 mm bridges over the catch windows. The outer 0.6 mm contains the white printing. Bare STLs only carry the structural shape. Use the split color geometry for the lettering.

## What was checked

The original torso envelope is 27.70 mm wide and 15.94 mm deep. The inner socket faces sit 28.84 mm apart, leaving 0.57 mm on each side at maximum width. The front and rear inner faces span 17.20 mm. Both snaps use a 1.35 mm spring, 0.30 mm running gap, 0.65 mm engagement and 0.35 mm clearance at each end of the window along the body. The return ramp allows removal.

The rigid mesh check uses the full face-up model and the two exported shells. It samples insertion every 0.5 mm. Minimum sampled front and rear clearances are 0.66 and 0.57 mm. The hook would block separation if rigid. An assumed 0.82 mm outward spread clears the lip in the simulated insertion. This displacement check does not predict spring force or fatigue. With the shell fixed, the waist touches within a few degrees of straight. No fit to another Yeti version is assumed.

## Rebuild

Use Python 3.12, manifold3d 4.0.0, numpy, trimesh, shapely, scipy and networkx. Build the V5 STL and qa.json as described in the sibling project. From this directory run:

```sh
python jerseys.py
python fit.py > Fit.json
blender -b --factory-startup --python-exit-code 1 --python render.py
```

This produces six structural STLs in millimeters, split color meshes in parts.json, a fit report, an editable Blender scene, GLB previews and front, back, side and lineup renders. For multicolor printing, import each shell and matching inlay together as one multipart object. The coordinates in parts.json are the assembled pose. Rotate the front 180 degrees around Y and place both halves on the bed. The inlays use white. Keep local printer profiles and sliced projects separate.

## Design references

The [Royals royal alternate](https://www.mlbshop.com/kansas-city-royals/mens-kansas-city-royals-nike-royal-alternate-replica-team-jersey/t-47333165%2Bp-377018469063%2Bz-8-3611062739) inspired the city arch, white sleeve trim and button row. The [Kelce Bubble Gum jersey](https://shop.chiefs.com/youth-girls-travis-kelce-pink-kansas-city-chiefs-bubble-gum-jersey/p-13526267120218%2Bz-9896-2035826101) inspired the block numerals, cuff bands and V-neck. Small crests are simplified for the nozzle. All geometry and lettering are drawn procedurally.

[Wilko’s fit tests](https://www.printables.com/model/9185-snap-fit-test-press-fit-test) illustrate why a printer-specific trial matters. The [Thingiverse discussion of fitted cases](https://forum.thingiverse.com/t/reich-mover-remote-control-protection-cover-case/379) informed the separate latch check. No downloaded meshes or logos are used.
