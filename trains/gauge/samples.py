"""Make labeled width gauges. All distances in mm. No printer communication."""

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import trimesh as tr
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely import Polygon, affinity, box, union_all

SIZES = {"E": 30.5, "F": 30.2, "G": 29.9}
WIDTH, HEIGHT, BASE = 1.8, 3.0, 1.4
PAD, PITCH = 50.8, 73.5
NAMES = ["Single end - E F G", "Both ends - E F G"]


def letters(text):
    outline = Polygon()
    font = FontProperties(family="DejaVu Sans", weight="bold")
    for path in TextPath((0, 0), text, size=7, prop=font).to_polygons():
        outline = outline.symmetric_difference(Polygon(path))
    x, y, X, Y = outline.bounds
    assert X - x < 36 and Y - y < 7
    return affinity.translate(outline, -(x + X) / 2, -(y + Y) / 2)


def prism(p, z, h):
    return tr.creation.extrude_polygon(p, h, engine="earcut").apply_translation(
        [0, 0, z]
    )


def pads(paired):
    return [-PITCH / 2, PITCH / 2] if paired else [0.0]


def make(letter, paired):
    gauge = SIZES[letter]
    deck, raised = [], []
    for center in pads(paired):
        l, r = center - PAD / 2, center + PAD / 2
        for sign in [-1, 1]:
            y = sign * gauge / 2
            deck.append(box(l, y - 1.8, r, y + 1.8))
            raised.append(
                prism(box(l, y - WIDTH / 2, r, y + WIDTH / 2), BASE - 0.2, HEIGHT + 0.2)
            )
        for x in [l + 1.8, r - 1.8]:
            deck.append(box(x - 1.8, -19, x + 1.8, 19))
    if paired:
        # Tie the two inside sleepers to the label with two short webs.
        for y in [-10, 10]:
            deck.append(box(-13, y - 1.7, 13, y + 1.7))
        deck.append(box(-4, -13, 4, 13))
    else:
        deck.append(box(-1.8, -15, 1.8, 15))
    deck.append(box(-19, -5, 19, 5))
    floor = union_all(deck).simplify(0.001)
    assert floor.geom_type == "Polygon" and floor.is_valid
    for p in letters(f"{letter}  {gauge:.1f}").geoms:
        raised.append(prism(p, BASE - 0.2, 0.8))
    mesh = tr.boolean.union([prism(floor, 0, BASE), *raised], engine="manifold")
    assert mesh.is_volume and mesh.body_count == 1 and mesh.area_faces.min() > 1e-8
    np.testing.assert_allclose(
        mesh.extents, [PAD + paired * PITCH, 38, BASE + HEIGHT], atol=1e-5
    )
    return mesh


def project(template, folder, paired):
    """Reuse the local four-object Mini plate's print profile and replace its geometry."""
    name = NAMES[paired]
    main = "3D/3dmodel.model"
    settings = "Metadata/model_settings.config"
    rel = "3D/_rels/3dmodel.model.rels"
    with (
        zipfile.ZipFile(template) as old,
        zipfile.ZipFile(folder / (name + ".3mf"), "w", 8) as out,
    ):
        text = old.read(main).decode()
        assert text.count("<item ") == 4 and "Mini - E to H" in text
        text = re.sub(
            r'<object id="8".*?</object>|<item objectid="8".*?/>',
            "",
            text,
            flags=re.DOTALL,
        )
        text = re.sub(
            r'<metadata name="Title">.*?</metadata>',
            f'<metadata name="Title">{name}</metadata>',
            text,
        )
        out.writestr(
            rel,
            re.sub(
                r'<Relationship Target="/3D/Objects/object_4.model".*?/>',
                "",
                old.read(rel).decode(),
            ),
        )
        cfg = ET.fromstring(old.read(settings))
        for parent, child in [
            (cfg, "object"),
            (cfg.find("plate"), "model_instance"),
            (cfg.find("assemble"), "assemble_item"),
        ]:
            assert len(parent.findall(child)) == 4
            parent.remove(parent.findall(child)[-1])
        cfg.find('plate/metadata[@key="plater_name"]').set(
            "value", name + " - 3 mm rails"
        )
        for i, letter in enumerate(SIZES, 1):
            m = make(letter, paired)
            mid = m.bounds.mean(0)
            path = f"3D/Objects/object_{i}.model"
            vert = "".join(
                f'<vertex x="{v[0]:.8f}" y="{v[1]:.8f}" z="{v[2]:.8f}"/>'
                for v in m.vertices - mid
            )
            tri = "".join(
                f'<triangle v1="{t[0]}" v2="{t[1]}" v3="{t[2]}"/>' for t in m.faces
            )
            xml = (
                f"<mesh><vertices>{vert}</vertices><triangles>{tri}</triangles></mesh>"
            )
            out.writestr(
                path,
                re.sub(
                    "<mesh>.*?</mesh>", xml, old.read(path).decode(), flags=re.DOTALL
                ),
            )
            trans = f"1 0 0 0 1 0 0 0 1 128 {128 + (2 - i) * 49} {mid[2]:.8f}"
            text = re.sub(
                rf'(<item objectid="{2 * i}" [^>]*?transform=")[^"]*"',
                r"\g<1>" + trans + '"',
                text,
            )
            cfg.find(f'assemble/assemble_item[@object_id="{2 * i}"]').set(
                "transform", trans
            )
            obj = cfg.find(f'object[@id="{2 * i}"]')
            for node in obj.iter():
                if "face_count" in node.attrib:
                    node.set("face_count", str(len(m.faces)))
                key = node.get("key", "")
                if key == "name":
                    node.set(
                        "value", f"{letter} - {SIZES[letter]} mm centers - 3 mm high"
                    )
                if key == "source_file":
                    node.set("value", name + ".3mf")
                if key.startswith("source_offset_"):
                    node.set("value", str(mid["xyz".index(key[-1])]))
            if paired:
                m.export(folder / f"{letter} - {SIZES[letter]} mm - paired.stl")
        out.writestr(settings, ET.tostring(cfg))
        out.writestr(main, text)
        for p in [
            "[Content_Types].xml",
            "_rels/.rels",
            "Metadata/project_settings.config",
            "Metadata/filament_settings_1.config",
        ]:
            out.writestr(p, old.read(p))


if __name__ == "__main__":
    import sys

    for paired in [False, True]:
        if len(sys.argv) == 2:
            project(Path(sys.argv[1]), Path("."), paired)
        else:
            for k in SIZES:
                make(k, paired).export(f"{NAMES[paired]} - {k}.stl")
