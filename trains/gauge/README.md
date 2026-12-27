# Straight rail fit for a 75% print-in-place train

Start with **F** on the paired plate. Use the same black PLA, orientation, printer and profile as C. Test the three pieces individually. The two 50.8 mm rail sections on each paired piece keep the front and rear wheel groups level. The middle gap and the end of each rail limit the useful rolling stroke. These gauges are for straight fit only.

| Mark | Centers (mm) | Between inside faces (mm) | Each rail moved in from C | Gap to taper per side | Flat tread supported | Gap after 0.15 mm loss |
|---|---:|---:|---:|---:|---:|---:|
| C, existing | 31.0 | 29.2 | 0 | 0.725 | 1.525 | 0.575 |
| E, more room | 30.5 | 28.7 | 0.25 | 0.475 | 1.775 | 0.325 |
| **F, first choice** | **30.2** | **28.4** | **0.40** | **0.325** | **1.800** | **0.175** |
| G, close fit | 29.9 | 28.1 | 0.55 | 0.175 | 1.800 | 0.025 |
| H, omitted | 29.6 | 27.8 | 0.70 | 0.025 | 1.800 | −0.125 |

All dimensions are in millimeters. The last column is an illustrative adverse shift at one wheel. It could come from positioning, print error or both. It is not a measured printer tolerance. At 0.20 mm total loss G would overlap the slope by 0.025 mm. Measure before treating a small difference as meaningful.

## Physical test

1. Print either the paired set (124.3 × 38 mm each) or the single set (50.8 × 38 mm each) at 100%. Let the pieces cool flat. Check for lifted ends, strings, blobs or a ridge on top. If calipers are available, measure the inside gap at both ends and the middle of each pad, just below the top corners. Record the spread. The label is the nominal center spacing.
2. Set an uncoupled vehicle on F with the axle groups centered over the two pads. On a single pad, support the other end at matching height and check only the supported group. Do not press down. Look along each rail from the end. The narrow outer tread should sit flat. A small horizontal gap to the taper and visible air under the deep rim are intentional.
3. Roll about 8 mm in each direction, reverse the vehicle and repeat. Look for rocking, a wheel lifting onto its slope, a stuck axle, dragging or a tread falling off the far rail. Watch the wheel itself as you gently move the body sideways. The body can move even if the wheels stay put. If only one vehicle fails, check its wheel rotation and pivots before changing gauge.
4. Test E and G the same way with all three locomotives and all three flatbeds, including their usual loads. Fit the most demanding vehicle. If F binds, try E. If F has excess wheel play, try G. If F and G both roll equally well, F leaves more tolerance with the same centered tread support. If all bind, stop and measure the actual printed wheelsets and rails.
5. Confirm the winner on a continuous straight before committing to curves. Test the intended curve radius and both transitions with a loose locomotive, then a pair, then a longer train. The original tabletop curves cannot be used as a direct rolling transition to these samples.

| Vehicle | E | F | G |
|---|---|---|---|
| Engine 1 | | | |
| Engine 2 | | | |
| Engine 3 | | | |
| Loaded flatbed 1 | | | |
| Loaded flatbed 2 | | | |
| Loaded flatbed 3 | | | |

## Wheel geometry

The three saved fleet projects contain 30 axles and 60 wheels. After applying the 3MF component and build transforms, all treads run from 13.875 to 16.125 mm from the axle midpoint. They are 2.25 mm wide and 11.25 mm in diameter. The flange crest is 14.25 mm in diameter, from about 11.186 to 12.375 mm off center. The 45° shoulder runs from 12.375 to 13.875 mm. The two creases are 27.75 mm apart. The tread centers are 30 mm apart. Both sides of the original two-engine project agree at its saved 0.75 scale.

For center spacing S and rail width 1.8, the inside edge is (S − 1.8) / 2 from center. Its distance to the crease is (S − 29.55) / 2. The flat support width is the overlap of [13.875, 16.125] with [(S − 1.8) / 2, (S + 1.8) / 2]. Exact crease contact at 29.55 leaves zero free lateral movement. The full rail top is supported at centered spacings from 29.55 to 30.45. The rail height stays at C’s 3.0 mm above the base. The flange projects (14.25 − 11.25) / 2 = 1.5 mm, so the nominal gap underneath is 1.5 mm. This vertical gap is independent of spacing.

The six-axle engine has two 30 mm wheelbases and the four-axle flatbed two 15 mm wheelbases. Both span 103.5 mm between extreme axles. A common 73.5 mm pad pitch puts every axle within 15 mm of a pad center. Each 25.4 mm half pad leaves 10.4 mm before the furthest axle reaches an end. The 8 mm test stroke retains at least 2.4 mm.

## Why the loop needs its own test

The previous 24-inch outer diameter layout has a 280.8 mm centerline radius. The fitted rail edge radii of the old curves are 274.3, 276.1, 285.5 and 287.3 mm. The curve calculation substitutes new rails at that centerline radius. The original guide strips were only 11.2 mm apart.

The saved meshes allow about 0.75 mm upward axle travel. With the axle centered vertically in the housing, axial travel is about 1.02 mm each way. Raising it 0.70 mm in the housing reduces axial travel to about 0.32 mm each way. This is a sensitivity test for a vehicle resting on its wheels. The actual loaded position is unknown. With fixed pin centers and symmetric truck rotation, sampled body contact starts around 3.29° per engine half and 3.42° per flatbed half.

The numerical search varies heading, pivot radius and bend. At each axle it intersects the ranges of lateral travel allowed by tread support and shoulder clearance on the two wheels. It samples 441 fore/aft positions across the part of the flange that can reach rail height. A negative margin means the search could not find enough clearance. The result depends on the assumed axle seating and articulation. It is not a mathematical proof or a dynamic simulation.

| Engine spacing | 280.8 mm radius, ±0.322 slide | 280.8 mm radius, ±1.019 slide | 1,000 mm radius, ±0.322 slide |
|---|---:|---:|---:|
| E | −0.320 | +0.377 | +0.475 |
| F | −0.470 | +0.227 | +0.325 |
| G | −0.621 | +0.076 | +0.175 |

An independent mesh intersection test used a synthetic curved rail pair with a 0.02 mm vertical allowance. All three engine poses on the tight radius showed clashes at the smaller slide allowance. The clashes disappeared when full free slide was allowed. With smaller slide the flatbed also had negative margins on F and G. These results make the tight curve a poor candidate for copying the straight dimensions without testing. A wider curved gauge or a larger radius merits a separate trial. The rigid model omits play in the center pin, wheel tilt, fore/aft axle motion, rolling friction, coupler loads and the transitions. One-piece axles also require some slip because inner and outer wheels travel different distances.

## Reproduction

Use Python 3.12 and the train project's requirements one directory above, including NumPy, SciPy, trimesh, networkx, manifold3d, Shapely, mapbox-earcut and Matplotlib. Run with assertions enabled. The scripts operate on local files and never start a printer.

- Run `python samples.py` in a scratch directory using the path to the script to export six original STL gauges. Run `python chart.py` to draw the wheel contact comparison and paired geometry. Run `python -m unittest` from the source directory for tests without any train assets.
- The optional packaging path `python samples.py TEMPLATE.3mf` uses the local four-object E–H Mini project as a Bambu Studio preset container. It replaces the geometry and removes the fourth object. The local projects use a P1S, 0.4 mm nozzle, 0.20 mm layers, three walls, textured PEI, black PLA and no supports.
- `python validate.py ENGINES.3mf FLATBEDS.3mf PAIR.3mf SLICE_ROOT [ORIGINAL.3mf CURVE.3mf]` is specific to the three local layouts, their transforms and component ordering. Use the two-engine project, two-flatbed project and single engine/bed pair, in that order. Operate in the generated project directory. Supply Bambu Studio 2.9.2.65 CLI output directories Fleet, Mini, Single and Both under SLICE_ROOT with result.json and plate_1.gcode. The first two are the earlier A–D and E–H controls. The optional last two files are the original two-engine project at 75% scale and one full-rail 45° plate.
- Original vehicle reference models by jdormer9 are the [US Diesel Locomotive](https://www.printables.com/model/837590-us-diesel-locomotive-print-in-place) and [Flatcar Wagon](https://www.printables.com/model/1016848-flatcar-wagon-with-container-print-in-place). Use your own local copies and layouts for any equivalent study. The vehicle meshes, personalized projects, local Bambu profiles and generated outputs are excluded from the source backup.

The slice checks cover straight outer wall placement, declared extrusion widths, layer counts, label extrusion and filament selection. The mesh checks use 0.02 mm vertical separation to avoid coincident faces. A separate sweep checks 30 axles at four angular phases in both directions with a 0.01 mm allowance. Neither the nominal slice nor a photograph establishes physical print error. Confirm the fit on the actual vehicles.
