# Building the train parts

From this directory, use Python 3.12 in a virtual environment.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python generate.py
python verify.py
```

The default run builds the two snap plates in millimeters. The older cargo STLs are separate freestanding pieces without clips. Use the original scale to retain the clip spacing.

## Optional flatcars and couplers

Place your copies of the following source meshes under `inputs/`. The source STLs and their derived wagon and coupler meshes stay local. The generator checks the SHA-256 digests before applying mesh-specific changes.

| File | Expected SHA-256 |
|---|---|
| Wagon-flatcar.stl | `629b72d6574945deb6b56774bdfd169ef96a9cb9aa2ca21c8a5320c648743987` |
| locomotive-couplers-v2.stl | `c66f1b92bfea54263b49811d7415e3da3a4f4811805c02fd1d1ed658e5c3b07c` |

Run `python generate.py --cars` with assertions enabled. It scales the inputs to 75%, cuts the slots, adjusts the coupler stud by 0.15 mm per side and tests the seated and lifted clips. Each generated car file already includes a separate nameplate beside the wagon. Arrange the two car files and the coupler set in your slicer. Check clearance and print a fit sample before a full run. Digital geometry checks do not measure physical clip strength.

## Design history

The 34 scripts in [history](history/) preserve earlier flatbeds, lettering, fit studies, wheel rotation checks and assembly previews. They are development records. Some read previous local project files or slicer output, modify other scripts or write to the current directory. Use generate.py for the current revision. Machine profiles, downloaded models and printer credentials are excluded.
