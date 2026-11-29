"""ESP32-S3 SuperMini for the hand-etched prototype: display model and footprints.

What this script does
---------------------
1. Reads the mesh that was downloaded from EasyEDA's public library (the 3D model
   "SuperMini ESP32-S3_TrueSize", uuid d18bb1e3ec4a460fa4f37a2388df7c78, attached to the
   user-contributed footprint "S3SUPERMINIPADS" by shadowtechdefender; no licence is stated
   there) and writes it as VRML for KiCad's 3D viewer, turned and moved into the frame of
   the footprints below.
2. Writes the two SuperMini footprints of ``Prototype/Proto_Etch.pretty``.

Frames
------
Mesh (as downloaded, millimetres): x runs from the board edge at the USB-C end (x = 0) to the
far end (x = 23.5); y is across the board, the TX row at y < 0; z = 0 is the top face of the
board, the bottom face is at z = -1.25.

KiCad model frame (what a footprint's (model ...) entry expects): origin at pad TX, x toward
pad 5V, y toward the USB-C end, z up, z = 0 at the bottom face of the module's board.

    x_model = y_mesh + ROW / 2
    y_model = END_MARGIN - x_mesh
    z_model = z_mesh + BOARD_T

That is a turn of -90 degrees about z and a shift: no mirror, so the faces keep their winding.
KiCad reads VRML in units of 0.1 inch, so every coordinate is divided by 2.54 on the way out.

The parametric stand-in ``3D Files/Claude Build/prototype-modules/ESP32-S3_SuperMini.FCStd``
is drawn in the same frame and exported as ``ESP32-S3_SuperMini.step`` beside the VRML file:
KiCad shows the VRML and, when a board is exported as STEP with "substitute similarly named
models", uses the STEP file.

Run:  python prototype_supermini_model.py            (from anywhere; paths are relative to this file)
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent                                   # PCB Files/Claude Build
REPO = BUILD.parent.parent
PROTOTYPE = BUILD / "Prototype"
FOOTPRINTS = PROTOTYPE / "Proto_Etch.pretty"
SHAPES = PROTOTYPE / "Proto_Etch.3dshapes"
DOWNLOADED = REPO / "3D Files" / "Claude Build" / "prototype-modules" / "downloaded"
MESH = DOWNLOADED / "SuperMini_ESP32-S3_TrueSize__easyeda_d18bb1e3ec4a460fa4f37a2388df7c78.obj"

# The module, in millimetres. Sources: LCSC's own EasyEDA footprints COMM-SMD_ESP32-S3-SUPERMINI
# (body 18.00 x 23.50) and COMM-TH_ESP32S3-SUPERMINI (pins 2 x 9 at 2.54, rows 15.24 apart), and
# the mesh above (board 23.5 x 18.0 x 1.25, USB-C shell 8.92 wide, 1.59 past the edge).
# Not measured on a real module by anyone in this project.
PITCH = 2.54
ROW = 15.24
PINS = 9
BOARD_W = 18.0
BOARD_L = 23.5
BOARD_T = 1.25
END_MARGIN = (BOARD_L - (PINS - 1) * PITCH) / 2       # 1.59: board edge to the first pin
USB_W = 8.92
USB_DEPTH = 8.03
USB_OVERHANG = 1.59
ANTENNA = (2.23, 19.69, 8.23, 21.69)                  # footprint frame: x1, y1, x2, y2

# The pads, as the board is printed, seen from above with the USB-C connector at the top.
LEFT = ["TX", "RX", "1", "2", "3", "4", "5", "6", "7"]
RIGHT = ["5V", "GND", "3V3", "13", "12", "11", "10", "9", "8"]
PAD_W, PAD_H, DRILL = 2.4, 1.8, 1.0                   # for etching and drilling by hand

STOCK = "${KICAD10_3DMODEL_DIR}"
LOCAL = "${KIPRJMOD}/Proto_Etch.3dshapes"
HEADER_9 = f"{STOCK}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x09_P2.54mm_Vertical.step"
SOCKET_9 = f"{STOCK}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x09_P2.54mm_Vertical.step"
SOCKET_H = 8.5                                        # height of a 1x9 socket strip
HEADER_PLASTIC = 2.54                                 # the plastic bar of a pin header


# ----------------------------------------------------------------------------- mesh to VRML
def read_obj(path):
    """Vertices, triangles grouped by material, and the materials of a Wavefront file with inline materials."""
    vertices, materials, triangles = [], {}, {}
    current, defining = None, None
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("v "):
            vertices.append(tuple(float(value) for value in line.split()[1:4]))
        elif line.startswith("newmtl"):
            defining = line.split()[1]
            materials[defining] = {}
        elif line.startswith("endmtl"):
            defining = None
        elif defining and line[:2] in ("Ka", "Kd", "Ks"):
            materials[defining][line[:2]] = tuple(float(value) for value in line.split()[1:4])
        elif defining and line.startswith("d "):
            materials[defining]["d"] = float(line.split()[1])
        elif line.startswith("usemtl"):
            current = line.split()[1]
        elif line.startswith("f "):
            corners = [int(token.split("/")[0]) - 1 for token in line.split()[1:]]
            for offset in range(1, len(corners) - 1):
                triangles.setdefault(current, []).append((corners[0], corners[offset], corners[offset + 1]))
    return vertices, triangles, materials


def to_model_frame(vertex):
    x, y, z = vertex
    return (y + ROW / 2, END_MARGIN - x, z + BOARD_T)


def appearance(colour):
    """VRML material for one mesh colour. Pure black is lifted a little so that the board is shaded."""
    red, green, blue = colour
    if max(colour) < 0.03:
        red, green, blue = 0.05, 0.05, 0.06
    spread = max(colour) - min(colour)
    metal = (spread < 0.06 and 0.35 < red < 0.85) or (red > 0.7 and 0.5 < green < 0.95 and blue < 0.5)
    shine, shininess = (0.55, 0.6) if metal else (0.12, 0.2)
    return (f"material Material {{ diffuseColor {red:.3f} {green:.3f} {blue:.3f} "
            f"specularColor {shine:.2f} {shine:.2f} {shine:.2f} ambientIntensity 0.3 "
            f"shininess {shininess:.2f} transparency 0 }}")


def write_vrml(mesh_path, target):
    vertices, triangles, materials = read_obj(mesh_path)
    moved = [to_model_frame(vertex) for vertex in vertices]
    lines = [
        "#VRML V2.0 utf8",
        "# ESP32-S3 SuperMini, display model for KiCad (units of 0.1 inch).",
        "# Mesh: EasyEDA public library, 3D model 'SuperMini ESP32-S3_TrueSize',",
        "# uuid d18bb1e3ec4a460fa4f37a2388df7c78, user shadowtechdefender. No licence stated there.",
        "# Turned into the footprint frame by PCB Files/Claude Build/tools/prototype_supermini_model.py:",
        "# origin at pad TX, x toward pad 5V, y toward the USB-C end, z = 0 at the bottom of the board.",
    ]
    faces_written = 0
    for name in sorted(triangles, key=lambda key: int(key) if key.isdigit() else 0):
        faces = triangles[name]
        used = sorted({index for face in faces for index in face})
        local = {index: position for position, index in enumerate(used)}
        points = ", ".join(
            f"{moved[index][0] / 2.54:.4f} {moved[index][1] / 2.54:.4f} {moved[index][2] / 2.54:.4f}" for index in used
        )
        indices = ", ".join(f"{local[a]}, {local[b]}, {local[c]}, -1" for a, b, c in faces)
        lines += [
            "Shape {",
            f"  appearance Appearance {{ {appearance(materials[name].get('Kd', (0.5, 0.5, 0.5)))} }}",
            "  geometry IndexedFaceSet {",
            "    ccw TRUE",
            "    solid FALSE",
            "    creaseAngle 0.5",
            f"    coord Coordinate {{ point [ {points} ] }}",
            f"    coordIndex [ {indices} ]",
            "  }",
            "}",
        ]
        faces_written += len(faces)
    Path(target).write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    xs, ys, zs = zip(*moved)
    return {
        "vertices": len(vertices),
        "triangles": faces_written,
        "shapes": len(triangles),
        "x": (round(min(xs), 3), round(max(xs), 3)),
        "y": (round(min(ys), 3), round(max(ys), 3)),
        "z": (round(min(zs), 3), round(max(zs), 3)),
    }


# ----------------------------------------------------------------------------- footprints
def fmt(value):
    return f"{value:.3f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)


def fp_line(x1, y1, x2, y2, layer, width=0.12):
    return (f'  (fp_line (start {fmt(x1)} {fmt(y1)}) (end {fmt(x2)} {fmt(y2)}) '
            f'(stroke (width {width}) (type solid)) (layer "{layer}"))')


def fp_box(x1, y1, x2, y2, layer, width=0.12):
    return [fp_line(x1, y1, x2, y1, layer, width), fp_line(x2, y1, x2, y2, layer, width),
            fp_line(x2, y2, x1, y2, layer, width), fp_line(x1, y2, x1, y1, layer, width)]


def fp_text(kind, content, x, y, layer, size=1.0, thickness=0.15, justify=None):
    just = f" (justify {justify})" if justify else ""
    return (f'  (fp_text {kind} "{content}" (at {fmt(x)} {fmt(y)}) (layer "{layer}") '
            f'(effects (font (size {size} {size}) (thickness {thickness})){just}))')


def pad_tht(name, x, y, shape="oval"):
    return (f'  (pad "{name}" thru_hole {shape} (at {fmt(x)} {fmt(y)}) (size {PAD_W} {PAD_H}) '
            f'(drill {DRILL}) (layers "*.Cu" "*.Mask"))')


def model(path, offset=(0, 0, 0), rotate=(0, 0, 0)):
    return (f'  (model "{path}"\n'
            f'    (offset (xyz {fmt(offset[0])} {fmt(offset[1])} {fmt(offset[2])}))\n'
            f'    (scale (xyz 1 1 1))\n'
            f'    (rotate (xyz {fmt(rotate[0])} {fmt(rotate[1])} {fmt(rotate[2])}))\n'
            f'  )')


def supermini_footprint(name, how, tag, module_height, models):
    """One footprint. The board outline is the module's; pad TX is the origin; the USB-C end is toward -y."""
    x1, x2 = ROW / 2 - BOARD_W / 2, ROW / 2 + BOARD_W / 2
    y1, y2 = -END_MARGIN, (PINS - 1) * PITCH + END_MARGIN
    usb_x1, usb_x2 = ROW / 2 - USB_W / 2, ROW / 2 + USB_W / 2
    usb_tip = y1 - USB_OVERHANG
    descr = (f"ESP32-S3 SuperMini (2 x {PINS} pins, {PITCH} mm, rows {ROW} mm apart, board {BOARD_L} x {fmt(BOARD_W)} mm, "
             f"USB-C shell {fmt(USB_OVERHANG)} mm past the edge), USB-C toward -Y. Pads are named as the board is printed: "
             f"TX RX 1-7 on the left, 5V GND 3V3 13-8 on the right, seen from above. Pads {PAD_W} x {PAD_H} mm with "
             f"{DRILL} mm holes for etching and drilling by hand. {how} Board size from LCSC's EasyEDA footprint and an "
             f"EasyEDA user model, not measured on a real module.")
    lines = [
        f'(footprint "{name}" (version 20221018) (generator "vector") (layer "F.Cu")',
        f'  (descr "{descr}")',
        f'  (tags "ESP32-S3 SuperMini module {tag} hand etch")',
        fp_text("reference", "REF**", ROW / 2, usb_tip - 1.2, "F.SilkS"),
        fp_text("value", name, ROW / 2, y2 + 1.9, "F.Fab"),
        "  (attr through_hole)",
    ]
    lines += fp_box(x1, y1, x2, y2, "F.SilkS", 0.15)
    lines += fp_box(usb_x1, usb_tip, usb_x2, y1, "F.SilkS", 0.15)
    lines.append(fp_text("user", "USB", ROW / 2, 1.3, "F.SilkS", 0.9, 0.14))
    lines += fp_box(x1, y1, x2, y2, "F.Fab", 0.1)
    lines += fp_box(usb_x1, usb_tip, usb_x2, usb_tip + USB_DEPTH, "F.Fab", 0.1)
    lines += fp_box(*ANTENNA, "F.Fab", 0.1)
    lines.append(fp_text("user", "ANT", 10.4, 20.7, "F.Fab", 0.8, 0.12))
    lines += fp_box(1.6, 18.3, ROW - 1.6, y2, "Cmts.User", 0.1)
    lines.append(fp_text("user", "antenna above: keep pour out", ROW / 2, 17.5, "Cmts.User", 0.6, 0.09))
    lines.append(fp_text("user", "${REFERENCE}", ROW / 2, 10.16, "F.Fab", 1.0, 0.15))
    lines += fp_box(x1 - 0.25, usb_tip - 0.25, x2 + 0.25, y2 + 0.25, "F.CrtYd", 0.05)
    for index, label in enumerate(LEFT):
        lines.append(fp_text("user", label, 1.75, index * PITCH, "F.SilkS", 0.8, 0.12, justify="left"))
        lines.append(pad_tht(label, 0, index * PITCH, shape="rect" if index == 0 else "oval"))
    for index, label in enumerate(RIGHT):
        lines.append(fp_text("user", label, ROW - 1.75, index * PITCH, "F.SilkS", 0.8, 0.12, justify="right"))
        lines.append(pad_tht(label, ROW, index * PITCH))
    lines += models
    lines.append(model(f"{LOCAL}/ESP32-S3_SuperMini.wrl", offset=(0, 0, module_height)))
    lines.append(")")
    target = FOOTPRINTS / f"{name}.kicad_mod"
    target.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    return target


def write_footprints():
    on_sockets = SOCKET_H + HEADER_PLASTIC            # the module's board sits on its header's plastic bar, on the sockets
    socket_models = [
        model(SOCKET_9),
        model(SOCKET_9, offset=(ROW, 0, 0)),
        model(HEADER_9, offset=(0, 0, on_sockets), rotate=(0, 180, 0)),
        model(HEADER_9, offset=(ROW, 0, on_sockets), rotate=(0, 180, 0)),
    ]
    soldered_models = [                              # header turned over: long pins down through the etched board
        model(HEADER_9, offset=(0, 0, HEADER_PLASTIC), rotate=(0, 180, 0)),
        model(HEADER_9, offset=(ROW, 0, HEADER_PLASTIC), rotate=(0, 180, 0)),
    ]
    return [
        supermini_footprint("ESP32-S3_SuperMini_Socket_Etch", "Drawn on two 1x9 socket strips.", "socket", on_sockets, socket_models),
        supermini_footprint("ESP32-S3_SuperMini_Soldered_Etch", "Drawn soldered in on its own pin headers.", "soldered", HEADER_PLASTIC, soldered_models),
    ]


if __name__ == "__main__":
    print("VRML:", write_vrml(MESH, SHAPES / "ESP32-S3_SuperMini.wrl"))
    for written in write_footprints():
        print("footprint:", written)
