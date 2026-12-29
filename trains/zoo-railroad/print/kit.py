import json
import sys
import uuid
import xml.etree.ElementTree as E
import zipfile
from pathlib import Path

import numpy as np
import shapely as s
import trimesh as t


def at(m, *v):
    return m.copy().apply_translation(v)


def read_mesh(obj):
    return t.Trimesh(
        [[float(v.get(k)) for k in "xyz"] for v in obj.findall(".//{*}vertex")],
        [
            [int(r.get(k)) for k in ["v1", "v2", "v3"]]
            for r in obj.findall(".//{*}triangle")
        ],
        process=False,
    )


def placed(file):
    z = zipfile.ZipFile(file)
    root = E.fromstring(z.read("3D/3dmodel.model"))
    cache = {}
    a = []

    def trans(m, e):
        tx = np.fromstring(e.get("transform"), sep=" ").reshape(4, 3)
        out = m.copy()
        out.vertices = m.vertices @ tx[:3] + tx[3]
        return out

    for inst in root.findall(".//{*}item"):
        obj = root.find('.//{*}object[@id="%s"]' % inst.get("objectid"))
        for c in obj.findall(".//{*}component"):
            path = list(v for k, v in c.items() if k.endswith("path"))[0].lstrip("/")
            if path not in cache:
                cache[path] = E.fromstring(z.read(path))
            p = read_mesh(
                cache[path].find('.//{*}object[@id="%s"]' % c.get("objectid"))
            )
            a.append(trans(trans(p, c), inst))
    return a


def intersect(m, n):
    return t.boolean.intersection([m, n], check_volume=False).volume


def up(m, angle):
    return m.copy().apply_transform(
        t.transformations.rotation_matrix(np.radians(angle), [1, 0, 0])
    )


def block(x, y, z, dx, dy, dz):
    return t.creation.box([dx, dy, dz]).apply_translation([x, y, z])


def snap(m, x):
    # Each spring extends up into the base. Radius at the root blends into the crossbar.
    cut = block(x, 2.25, 1.65, 6.8, 6.5, 3.7)
    m = t.boolean.difference([m, cut])
    arc = [
        (0.40 + 0.5 * np.cos(u), 5 + 0.5 * np.sin(u))
        for u in np.linspace(0, np.pi / 2, 10)
    ]
    outer = [
        (2.62 + 0.5 * np.cos(u), 5 + 0.5 * np.sin(u))
        for u in np.linspace(np.pi / 2, np.pi, 10)
    ]
    poly = s.Polygon(
        arc
        + [(0.40, 5.85), (3.12, 5.85)]
        + outer
        + [(2.12, -3.48), (2.70, -3.77), (2.70, -3.93), (1.85, -4.65), (0.90, -4.65)]
    )
    arm = t.creation.extrude_polygon(poly, 2.6, engine="earcut")
    other = (
        arm.copy()
        .apply_transform(t.transformations.rotation_matrix(np.pi, [0, 1, 0]))
        .apply_translation([0, 0, 2.6])
    )

    return t.boolean.union([m] + [a.apply_translation([x, 0, 0]) for a in [arm, other]])


def turn(m, a=180):
    return m.copy().apply_transform(
        t.transformations.rotation_matrix(np.radians(a), [0, 0, 1])
    )


def put(m, x, y, z=0):
    return at(m, *(np.array([x, y, z]) - np.r_[m.bounds.mean(0)[:2], m.bounds[0, 2]]))


def extr(p, h, z=0):
    return at(t.creation.extrude_polygon(p, h, engine="earcut"), 0, 0, z)


def rect(x, y, w, d):
    return s.box(x - w / 2, y - d / 2, x + w / 2, y + d / 2)


def rounded(x, y, w, d, r):
    return rect(x, y, w - r * 2, d - r * 2).buffer(r, quad_segs=6)


union = t.boolean.union


def zoo_sign():
    """Cut a connected single-color stencil. Gaps retain the A and O centers."""
    strokes = {
        "K": [[(0, 0), (0, 4)], [(3, 4), (0, 1.8)], [(1.3, 2.7), (3, 0)]],
        "A": [
            [(0, -0.35), (0.38, 1.42)],
            [(0.66, 2.52), (1.12, 4), (1.88, 4), (3, -0.35)],
            [(0.1, 1.24), (2.8, 1.24)],
        ],
        "N": [[(0, 0), (0, 4), (3, 0), (3, 4)]],
        "S": [
            [
                (3, 3.7),
                (2.55, 4),
                (0.6, 4),
                (0, 3.4),
                (0, 2.6),
                (0.6, 2),
                (2.4, 2),
                (3, 1.4),
                (3, 0.6),
                (2.4, 0),
                (0.45, 0),
                (0, 0.3),
            ]
        ],
        "C": [
            [
                (3, 3.5),
                (2.45, 4),
                (0.7, 4),
                (0, 3.3),
                (0, 0.7),
                (0.7, 0),
                (2.45, 0),
                (3, 0.5),
            ]
        ],
        "I": [[(0, 0), (0, 4)]],
        "T": [[(0, 4), (3, 4)], [(1.5, 4), (1.5, 0)]],
        "Y": [[(0, 4), (1.5, 2), (3, 4)], [(1.5, 2), (1.5, 0)]],
        "Z": [[(0, 4), (3, 4), (0, 0), (3, 0)]],
        "O": [
            [
                (3, 2.55),
                (3, 0.72),
                (2.28, 0),
                (0.72, 0),
                (0, 0.72),
                (0, 3.28),
                (0.72, 4),
                (2.28, 4),
                (2.87, 3.41),
            ]
        ],
    }
    # Retain stencil centers with a tie on the sloping A and upper right O.
    cuts = []
    x = 0
    for c in "KANSAS CITY ZOO":
        if c == " ":
            x += 2.5
            continue
        for line in strokes[c]:
            cuts.append(
                s.LineString([(x + a, b) for a, b in line]).buffer(
                    0.48, quad_segs=4, cap_style="flat" if c in "AO" else "round"
                )
            )
        x += 2.25 if c == "I" else 5.25
    sign = rounded((x - 2.25) / 2, 2, 74, 7.6, 1.3).difference(s.union_all(cuts))
    assert sign.geom_type == "Polygon"
    return extr(s.set_precision(sign, 0.005).simplify(0.012), 0.8)


def make():
    # Spring plate, printed on edge like the original name inserts.
    carrier = block(0, 3.4, 9.2, 64, 6.8, 18.4)
    for x in (-23, 23):
        carrier = snap(carrier, x)
    # Flat decorative frames, including guard rails and full length eaves.
    frame = [
        rect(0, 1.75, 124, 3.5),
        rect(0, 32.9, 124, 2.2),
        rounded(0, 30.1, 74.4, 7.8, 1.3),
    ]
    row = np.arange(-55, 56, 21)
    for x in row:
        frame.extend(
            [
                rect(x - 5, 17, 2.4, 34),
                rounded(x, 9.8, 12.4, 11.6, 1.8).difference(rect(x, 10.3, 9.2, 7.4)),
                rect(x, 4.1, 12.4, 2.4),
            ]
        )
        for j in [-2.3, 0, 2.3]:
            frame.append(rect(x + j, 10.3, 1.1, 8))
    frame.extend([rect(61, 7, 2, 14), rect(61, 23.5, 2, 19)])
    side = extr(s.set_precision(s.union_all(frame), 0.001).simplify(0.008), 2)
    # Single floor with six grooved seats and backs. Short chamfers under the lip.
    seats = [block(0, 0, 0.8, 124, 25.6, 1.6)]
    for x in row:
        outline = [
            (-6, 1),
            (-6, 15),
            (-3.9, 15),
            (-3.9, 5.2),
            (5.9, 5.2),
            (5.9, 3.9),
            (3.4, 1.4),
            (3.4, 1),
        ]
        poly = s.Polygon([(x + a, b) for a, b in outline])
        for z in [7.5, 10, 12.5]:
            poly = poly.difference(rect(x - 3.9, z, 1, 0.65))
        for a in [-1.8, 0.6, 3]:
            poly = poly.difference(rect(x + a, 5.2, 0.66, 0.84))
        seats.append(at(up(extr(poly, 25.6), 90), 0, 12.8, 0))
    bench = union(seats)
    # Low clerestory with seven recessed lights on each side.
    roof = union(
        [
            extr(rounded(0, 0, 139, 32.2, 5), 1.8),
            extr(rounded(0, 0, 123, 23, 4), 2.2, 1.6),
        ]
    )
    roof = t.boolean.difference(
        [roof]
        + [
            block(x, y, 2.83, 11, 2.4, 1.05)
            for x in range(-51, 52, 17)
            for y in [-11.5, 11.5]
        ]
    )
    garland = s.union_all(
        [
            s.Point(3.89 * np.cos(a), 3.89 * np.sin(a)).buffer(1.04, quad_segs=4)
            for a in np.arange(18) * np.pi / 9
        ]
        + [
            s.Polygon(
                [
                    (-2.5, -3.2),
                    (0, -4.1),
                    (2.5, -3.2),
                    (2.5, -5.8),
                    (0, -4.9),
                    (-2.5, -5.8),
                ]
            ).buffer(0),
            rect(0, -4.2, 4, 1.45),
        ]
    )
    wreath = extr(garland, 1.2)
    return carrier, side, bench, roof, wreath


if __name__ == "__main__":
    source = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(exist_ok=True, parents=True)
    template = zipfile.ZipFile(source)
    cfg = json.loads(template.read("Metadata/project_settings.config"))
    cfg.update(
        enable_support="0",
        enable_prime_tower="0",
        brim_type="no_brim",
        print_sequence="by object",
        wall_loops="3",
        layer_height="0.2",
        detect_narrow_internal_solid_infill="0",
        sparse_infill_density="10%",
    )
    cfg["filament_colour"] = cfg["filament_multi_colour"] = [
        "#0A2989",
        "#C12E1F",
        "#000000",
        "#FFFFFF",
    ]
    cfg["different_settings_to_system"][0] += (
        ";print_sequence;enable_prime_tower;brim_type;enable_support;detect_narrow_internal_solid_infill;sparse_infill_density"
    )
    _, links, bed, _ = placed(source)
    clip, panel, seats, roof, wreath = make()
    models = {
        "Six benches": put(turn(seats, 90), 233, 113),
        "Snap base": put(clip, 72, 162),
        "Left frame": put(panel, 74, 65),
        "Right frame": put(panel, 74, 110),
        "Roof": put(roof, 78, 234),
    }
    for j in range(6):
        models["Wreath " + str(j + 1)] = put(
            wreath, 225 + j % 2 * 15, 14 + 14 * (j // 2)
        )
    for j in range(2):
        models["Zoo sign " + str(j + 1)] = put(turn(zoo_sign(), 90), 226 + 14 * j, 214)
    if "reuse" not in sys.argv:
        models["Flatcar"] = put(bed, 76, 193)
        models["Two V2 fork and hex pairs"] = put(
            turn(t.util.concatenate(links.split()[:4]), 90), 76, 22
        )
    filename = "Kansas City Zoo Railroad passenger cars.3mf"
    groups = []
    for lab, col in [("White seats, wreaths and zoo signs", 4), ("Red coach", 2)]:
        parts = [
            (n, col)
            for n in models
            if (n.startswith(("Six", "Wreath", "Zoo sign"))) == (col == 4)
        ]
        group = t.util.concatenate([models[n] for n, c in parts])
        print(lab, group.bounds, group.is_volume)
        groups.append((lab, parts, group.bounds.mean(0)[:2]))
    for n, m in models.items():
        assert m.is_volume and m.area_faces.min() > 0, n
    import xml.etree.ElementTree as E

    uid = lambda s: str(uuid.uuid5(uuid.NAMESPACE_OID, "Holiday coach " + s))
    fmt = lambda a: " ".join(f"{x:.9g}" for x in a)
    tf = lambda a: "1 0 0 0 1 0 0 0 1 " + fmt(a)
    meta = lambda node, k, v: E.SubElement(node, "metadata", key=str(k), value=str(v))
    xml = lambda node: E.tostring(node, encoding="utf-8", xml_declaration=True)
    hdr = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">'
    )
    version = '<metadata name="BambuStudio:3mfVersion">1</metadata>'
    main = (
        hdr
        + '<metadata name="Application">BambuStudio-02.09.02.65</metadata>'
        + version
    )
    main += '<metadata name="Title">Holiday coach</metadata><resources>'
    conf = E.Element("config")
    plate = E.Element("plate")
    ass = E.Element("assemble")
    for k, v in [
        ("plater_id", 1),
        ("plater_name", "Holiday"),
        ("locked", "false"),
        ("filament_map_mode", "Auto For Flush"),
        ("filament_maps", "1 1 1 1"),
        ("filament_volume_maps", "0 0 0 0"),
    ]:
        meta(plate, k, v)
    rels = E.Element(
        "Relationships",
        xmlns="http://schemas.openxmlformats.org/package/2006/relationships",
    )
    build = '<build p:UUID="' + uid("build") + '">'
    num = 0
    with zipfile.ZipFile(out / filename, "w", zipfile.ZIP_DEFLATED) as z:
        for ix, (label, parts, xy) in enumerate(groups, 1):
            meshes = [models[n] for n, c in parts]
            bounds = np.array(
                [
                    np.min([m.bounds[0] for m in meshes], axis=0),
                    np.max([m.bounds[1] for m in meshes], axis=0),
                ]
            )
            center = bounds.mean(axis=0)
            shift = np.array([xy[0] - center[0], xy[1] - center[1], -bounds[0, 2]])
            ident = str(num + len(parts) + 1)
            obj = E.SubElement(conf, "object", id=ident)
            meta(obj, "name", label)
            meta(obj, "detect_narrow_internal_solid_infill", "0")
            meta(obj, "extruder", parts[0][1])
            E.SubElement(
                obj, "metadata", face_count=str(sum(len(m.faces) for m in meshes))
            )
            path = f"3D/Objects/object_{ix}.model"
            E.SubElement(
                rels,
                "Relationship",
                Target="/" + path,
                Id=f"rel-{ix}",
                Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel",
            )
            main += f'<object id="{ident}" p:UUID="{uid("obj" + ident)}" type="model"><components>'
            sub = hdr + version + "<resources>"
            for j, ((name, col), m) in enumerate(zip(parts, meshes)):
                num += 1
                pos = m.bounds.mean(axis=0)
                p = E.SubElement(
                    obj,
                    "part",
                    id=str(num),
                    subtype="normal_part",
                    uuid=uid("part" + str(num)),
                )
                meta(p, "name", name)
                meta(p, "matrix", "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
                meta(p, "extruder", col)
                E.SubElement(
                    p,
                    "mesh_stat",
                    face_count=str(len(m.faces)),
                    edges_fixed="0",
                    degenerate_facets="0",
                    facets_removed="0",
                    facets_reversed="0",
                    backwards_edges="0",
                )
                main += f'<component p:path="/{path}" objectid="{num}" p:UUID="{uid("co" + str(num))}" transform="{tf(pos - center)}"/>'
                sub += f'<object id="{num}" p:UUID="{uid("vol" + str(num))}" type="model"><mesh><vertices>'
                sub += "".join(
                    '<vertex x="%.8f" y="%.8f" z="%.8f"/>' % tuple(v)
                    for v in m.vertices - pos
                )
                sub += "</vertices><triangles>" + "".join(
                    '<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(f) for f in m.faces
                )
                sub += "</triangles></mesh></object>"
            z.writestr(path, sub + "</resources></model>")
            main += "</components></object>"
            build += f'<item objectid="{ident}" p:UUID="{uid("it" + str(ix))}" transform="{tf(center + shift)}" printable="1"/>'
            inst = E.SubElement(plate, "model_instance")
            for k, v in [
                ("object_id", ident),
                ("instance_id", 0),
                ("identify_id", 100 + ix),
            ]:
                meta(inst, k, v)
            E.SubElement(
                ass,
                "assemble_item",
                object_id=ident,
                instance_id="0",
                transform=tf(center + shift),
                offset="0 0 0",
            )
            num += 1
        conf.extend([plate, ass])
        z.writestr("[Content_Types].xml", template.read("[Content_Types].xml"))
        z.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        )
        z.writestr(
            "3D/3dmodel.model", main + "</resources>" + build + "</build></model>"
        )
        z.writestr("3D/_rels/3dmodel.model.rels", xml(rels))
        z.writestr("Metadata/model_settings.config", xml(conf))
        z.writestr("Metadata/project_settings.config", json.dumps(cfg, indent=2))
        z.writestr(
            "Metadata/filament_settings_1.config",
            template.read("Metadata/filament_settings_1.config"),
        )
