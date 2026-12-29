# Reinforced Pink Reel

A two-piece closed-face spool for 1 kg refill rolls with an approximately 82 mm cardboard bore. The 80.8 mm shoulders center the tube. A continuous right-hand thread clamps it between the two faces without a key or separate latch. Use both reinforced halves together. The earlier lightweight threads are incompatible. The continuous 3.2 mm faces have only four pairs of small filament parking holes at the perimeter. They do not mate with factory spool halves.

## Build

Run these commands from this folder with Python 3.14.

```sh
python3 -m venv .venv
.venv/bin/pip install numpy==2.6.0 trimesh==5.2.6 manifold3d==4.0.0 scipy
.venv/bin/python spool.py
```

The generator checks connected solids, diameter and seated clearances for 59, 60, 61 and 61.5 mm core widths. Overall width is the core width plus 6.4 mm. At 60 mm the two sleeves overlap by 13.6 mm. The outside diameter is 200 mm. Check your actual core and [AMS limits](https://bambulab-us.myshopify.com/products/ams-multicolor-printing) before printing.

Print one STL per plate as generated, flat face down, 100% scale. The test slice used a P1S, textured PEI, 0.4 mm nozzle, PLA Basic, 0.20 mm layers, four walls, four top and bottom layers, 15% gyroid infill, no brim or supports. Estimated combined use is 216 g over 4 h 11 min plus handling and machine preparation. This prototype has been checked digitally only.

## Fit and load

1. Try the empty halves first. Hold the tall hub still and gently turn the socket clockwise as viewed from above. Back off if it binds. Undo after checking.
2. Keep the coil flat, restrained and the free end secured. Remove any zip ties blocking the bore while the coil is held by flat bands. Keep the RFID label on the core.
3. Slide the tube over the tall hub and turn the socket clockwise until the faces sit snug against the cardboard. Do not force it or crush the core. Remove temporary restraints one at a time, checking tightness again. Keep the end under control and clear of other loops.
4. Check for gaps that could catch a strand, loose threads, wobble or rim rubbing. Check free rolling and observe the first feed and rewind. Stop if either side loosens. Keep the PLA reel out of heated dryers.
