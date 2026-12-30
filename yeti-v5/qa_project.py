"""Validate the final Bambu Studio export against the tested geometry and paths."""

import json, zipfile, sys, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np, trimesh as tm
from qa_paths import check

root = Path(sys.argv[1])
with zipfile.ZipFile(root / "Yeti V5 Full Color QA.gcode.3mf") as package:
    assert package.testzip() is None
    import tempfile

    work = tempfile.TemporaryDirectory()
    code = Path(work.name) / "plate_1.gcode"
    code.write_bytes(package.read("Metadata/plate_1.gcode"))
    plate = json.loads(package.read("Metadata/plate_1.json"))
    assert plate["filament_colors"] == ["#0A2989", "#E8AFCF", "#000000", "#FFFFFF"]
    assert plate["filament_ids"] == [0, 1, 2, 3]
    assert min(plate["bbox_all"][:2]) > 0 and max(plate["bbox_all"][2:]) < 256
    assert abs(plate["nozzle_diameter"] - 0.4) < 0.001
    assert plate["bed_type"] == "textured_plate"
    ident = ET.fromstring(package.read("3D/3dmodel.model"))
    objs = ET.fromstring(package.read("3D/Objects/object_1.model"))
    model = ET.fromstring(package.read("Metadata/model_settings.config"))
    settings = json.loads(package.read("Metadata/project_settings.config"))
    assert (
        settings["printer_model"] == "Bambu Lab P1S"
        and settings["enable_support"] == "0"
    )
    original = tm.load(root / "Yeti V5.stl")
    total = 0
    for obj, comp, part, (name, (color, vertices, faces)) in zip(
        objs.findall(".//{*}object"),
        ident.findall(".//{*}component"),
        model.findall(".//part"),
        json.load(open(root / "qa.json")).items(),
        strict=True,
    ):
        assert obj.get("id") == comp.get("objectid") == part.get("id")
        attrs = {p.get("key"): p.get("value") for p in part.findall("metadata")}
        assert attrs["name"] == name and int(attrs["extruder"]) == color
        pts = np.array(
            [[float(p.get(k)) for k in "xyz"] for p in obj.findall(".//{*}vertex")]
        )
        tri = np.array(
            [
                [int(p.get(k)) for k in ["v1", "v2", "v3"]]
                for p in obj.findall(".//{*}triangle")
            ]
        )
        offset = np.fromstring(comp.get("transform"), sep=" ")[
            -3:
        ] + original.bounds.mean(axis=0)
        m = tm.Trimesh(pts + offset, tri, process=False)
        print(
            name,
            m.is_volume,
            m.volume,
            len(tri),
            len(faces),
            np.max(abs(m.vertices - vertices)),
            flush=True,
        )
        assert (
            m.is_volume
            and np.max(abs(m.vertices - vertices)) < 0.001
            and np.array_equal(m.faces, faces)
        )
        total += m.volume
    assert abs(total - original.volume) < 0.1
    print("Total volume delta in cubic mm", total - original.volume)
    info = ET.fromstring(package.read("Metadata/slice_info.config"))
    print(
        [
            (f.get("id"), f.get("color"), f.get("used_g"))
            for f in info.findall(".//filament")
        ]
    )
    assert all(
        p.get("value") == "false" for p in info.findall(".//metadata[@key='outside']")
    )
    assert settings["wall_loops"] == "3" and settings["layer_height"] == "0.2"
for margin in (0, 0.05, 0.1):
    assert len(check(code, margin)) == 10
