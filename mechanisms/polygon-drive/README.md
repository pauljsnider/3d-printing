# Polygon drive • bench prototype

This is an experimental hand-powered transmission with 16 tangent axes. All lengths are millimetres. The power path uses two 16-tooth spur gears and a 26-tooth idler on 31.65 centres. Both meshes are 1.5 module at 20 degrees. The idler reverses the input and the second mesh restores the direction with a net ratio of 1. Short silicone sleeves carry rotation across the polygon corners. Leave the joint just counterclockwise of the highest station open when seen from the front, so the two paths can wind up independently. Fit the longest path with eight couplings and the other with seven. A full cycle can have phase error from tube twist, fit and friction. The design has no powered input.

## Generate

Use Python with the pinned dependencies and run in a fresh directory. The script replaces previous generated STLs under Parts. Each profile prints flat. Each gear has a 3.15 bore for bonding to a nominal 3 shaft. Fork holes are 6.10 for 3 × 6 × 2.5 shielded bearings. Test actual fit before building the whole assembly. The gauge's large holes are 6.00, 6.10 and 6.20, followed by 3.05, 3.15 and 3.25. The test bracket accepts eight forks on four shaft lines, three parallel and one at 22.5 degrees. Use both removable combs to align the parallel axles during setup.

```sh
python3 -m pip install -r requirements.txt
python3 drive.py
```

## Assembly interfaces

Use 36 identical forks and one outboard support. Allow 37 bearings. Seat the chassis in the long rear base opening. Its two lowest pairs of mortises align behind the gear train. Bond the outboard support into the right opening with the 100 input shaft inserted to maintain alignment. Locate its left end 12.5 from the gear midplane. The crank occupies the last 8 on the right. Use an M3 × 35 screw through the off-axis crank hole, two thin washers, a free sleeve and a locking nut. Use 17 short 25 shafts for the remaining axes. Centre each moving component between the fork faces with a 0.6 gap per side. Bond the hubs to the pins while keeping bearings clean. Each output payload is balanced about its shaft, no more than 6 thick, with a maximum sweep radius of 45.4. Payload models are outside this package. The bore axis is normal to the print bed.

For each joint start with 19 of elastic tube, 2.5 ID and 5 OD, gripping about 5 on each shaft. Prototype one corner first. Deburr the pins, reject tubes that kink, slip or drag and keep fingers clear of the pinch points. Turn slowly by hand. Seat fork shoulders flush and secure the tabs from the rear only after dry testing. Use 0.20 layers and four walls with a 0.4 nozzle. Keep bores vertical and scale at 100 percent.

## Validation limits

The generator checks exported mesh volumes and samples both identical tooth profiles through a pitch in 0.05 degree steps. It tests unloaded centered geometry. The minimum nominal surface separation of about 0.16 closes on the driven flank as torque is applied. The model does not predict friction, torque, fatigue, shaft retention or fit after printing. No physical validation has been performed.
