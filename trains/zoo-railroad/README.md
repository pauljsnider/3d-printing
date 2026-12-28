# Zoo Railroad coaches

Run each command from this directory in a fresh Blender 4.5 background process. The script resets the scene and replaces previous renders of that variant.

```sh
blender -b --factory-startup --python-exit-code 1 -P coach.py -- standard
blender -b --factory-startup --python-exit-code 1 -P coach.py -- access
```

Holiday has six benches. Platform uses four benches and a gated boarding area. Each build writes two PNG views, an editable Blender scene with a short display track, and a GLB of only the coach. Append `quick` for small preview images only. The script uses Arial Bold when available on macOS and otherwise uses Blender's built-in font.

Both visual models use the name train flatcar's 141.75 × 32.25 mm footprint, 132.75 mm deck length and four axle positions. The display rails are on 31.8 mm centers. The 69.49 mm overall height, seating, finishes, far side and mechanical details are estimates from two views. Wheelsets and coupler ends are fixed display geometry. The models include thin decorations and overlapping solids and have no printable joints or tested rolling fit.
