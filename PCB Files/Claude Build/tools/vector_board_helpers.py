# Board helpers for "Claude Build". Runs INSIDE Vector's kicad_script tool (file mode): it uses the names that
# tool provides (kicad, workspace, text). Not a standalone program.
#
# Before exec(): set PROJECT_DIR (str) to ...\PCB Files\Claude Build.
#
# The tool's Python session can restart between calls, so everything needed to build, draw and check a board
# from a netlist and a placement table lives here and is loaded again at the top of each call.

import json
import math
from pathlib import Path

BUILD_ROOT = Path(PROJECT_DIR)

# Board outline: the three-lobe shape of PCB Files/GPT Build - PCB, redrawn so that it is exactly mirror-symmetric
# about one vertical axis and every join is tangent (no kink where a straight edge meets an arc). The overall size
# is unchanged: 79.50 mm wide, 50.45 mm tall. Everything follows from the numbers in OUTLINE_PARAMETERS.
OUTLINE_PARAMETERS = {
    "axis_x": 138.9,            # the line of symmetry
    "top_y": 53.55,             # the straight top edge
    "wing_centre_y": 64.2,      # centre height of the two side lobes
    "wing_radius": 10.65,       # so a side lobe's top and bottom are level with the top edge and the wing's lower edge
    "wing_tip_offset": 39.75,   # from the axis to the tip of a side lobe (half the board width)
    "stem_half_width": 16.85,   # half the width of the middle part that carries the USB socket
    "stem_bottom_y": 87.7,      # where the stem starts to taper into the lower lobe (below the USB socket's shell pads)
    "lobe_centre_y": 94.0,      # centre height of the lower lobe
    "lobe_radius": 10.0,
    "inside_fillet": 1.0,       # the two inside corners under the wings: small, so a USB plug's moulding clears the left one
    "outside_fillet": 3.0,      # the two outside corners where the stem starts to taper
}


def symmetric_outline(p=OUTLINE_PARAMETERS):
    """The outline as ["line", start, end] and ["arc", start, mid, end] pieces, in order round the board."""
    cx = p["axis_x"]
    wing_x = p["wing_tip_offset"] - p["wing_radius"]              # arc centre, measured from the axis
    wing_bottom = p["wing_centre_y"] + p["wing_radius"]
    stem = p["stem_half_width"]
    r_in, r_out, r_lobe = p["inside_fillet"], p["outside_fillet"], p["lobe_radius"]
    # the taper is the line from the stem's lower corner that touches the lower lobe's circle
    corner = (-stem, p["stem_bottom_y"])
    to_centre = (0.0 - corner[0], p["lobe_centre_y"] - corner[1])
    reach = math.hypot(*to_centre)
    along = math.atan2(to_centre[1], to_centre[0]) + math.asin(r_lobe / reach)   # direction of the taper, down and inward
    taper = (math.cos(along), math.sin(along))
    touch = (corner[0] + taper[0] * math.sqrt(reach ** 2 - r_lobe ** 2), corner[1] + taper[1] * math.sqrt(reach ** 2 - r_lobe ** 2))
    # outside fillet between the stem's vertical edge and the taper
    turn_angle = math.acos(taper[1])                                # between "straight down" and the taper
    setback = r_out * math.tan(turn_angle / 2)
    fillet_centre = (-stem + r_out, p["stem_bottom_y"] - setback)
    fillet_start = (-stem, p["stem_bottom_y"] - setback)
    fillet_end = (corner[0] + taper[0] * setback, corner[1] + taper[1] * setback)
    bisector = math.atan2(fillet_start[1] + fillet_end[1] - 2 * fillet_centre[1], fillet_start[0] + fillet_end[0] - 2 * fillet_centre[0])
    fillet_mid = (fillet_centre[0] + r_out * math.cos(bisector), fillet_centre[1] + r_out * math.sin(bisector))
    inside_centre = (-stem - r_in, wing_bottom + r_in)
    inside_mid = (inside_centre[0] + r_in * math.cos(math.radians(-45)), inside_centre[1] + r_in * math.sin(math.radians(-45)))
    left = [                                                         # x measured from the axis, left side negative
        ["arc", (-wing_x, p["top_y"]), (-p["wing_tip_offset"], p["wing_centre_y"]), (-wing_x, wing_bottom)],
        ["line", (-wing_x, wing_bottom), (-stem - r_in, wing_bottom)],
        ["arc", (-stem - r_in, wing_bottom), inside_mid, (-stem, wing_bottom + r_in)],
        ["line", (-stem, wing_bottom + r_in), fillet_start],
        ["arc", fillet_start, fillet_mid, fillet_end],
        ["line", fillet_end, touch],
    ]

    def place(point, sign=1):
        return [round(cx + sign * point[0], 4), round(point[1], 4)]

    pieces = [["line", place((wing_x, p["top_y"])), place((-wing_x, p["top_y"]))]]
    pieces += [[piece[0]] + [place(point) for point in piece[1:]] for piece in left]
    pieces.append(["arc", place(touch), [round(cx, 4), round(p["lobe_centre_y"] + r_lobe, 4)], place(touch, -1)])
    for piece in reversed(left):                                     # the right side: the same pieces mirrored, run backwards
        pieces.append([piece[0]] + [place(point, -1) for point in reversed(piece[1:])])
    return pieces


OUTLINE = symmetric_outline()


def _arc_points(start, mid, end, step_degrees=2.0):
    """Points along the arc through three points, ends included."""
    ax, ay = start
    bx, by = mid
    cx, cy = end
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax ** 2 + ay ** 2) * (by - cy) + (bx ** 2 + by ** 2) * (cy - ay) + (cx ** 2 + cy ** 2) * (ay - by)) / d
    uy = ((ax ** 2 + ay ** 2) * (cx - bx) + (bx ** 2 + by ** 2) * (ax - cx) + (cx ** 2 + cy ** 2) * (bx - ax)) / d
    radius = math.hypot(ax - ux, ay - uy)
    a0, a1, a2 = (math.atan2(y - uy, x - ux) for x, y in (start, mid, end))
    sweep = (a2 - a0) % (2 * math.pi)
    if (a1 - a0) % (2 * math.pi) > sweep:
        sweep -= 2 * math.pi
    count = max(int(abs(math.degrees(sweep)) / step_degrees), 2)
    return [(ux + radius * math.cos(a0 + sweep * k / count), uy + radius * math.sin(a0 + sweep * k / count)) for k in range(count + 1)]


def outline_polygon(outline=None):
    points = []
    for piece in (outline or OUTLINE):
        run = [tuple(piece[1]), tuple(piece[2])] if piece[0] == "line" else _arc_points(*piece[1:])
        points += run if not points else run[1:]
    return points[:-1] if math.dist(points[0], points[-1]) < 1e-6 else points


_POLYGON = outline_polygon()


def variant_paths(variant):
    folder = BUILD_ROOT / variant
    name = f"Claude Build {variant}"
    drafts = folder / "vector-drafts"
    drafts.mkdir(parents=True, exist_ok=True)
    return {
        "folder": folder, "name": name, "drafts": drafts,
        "sch": folder / f"{name}.kicad_sch", "pro": folder / f"{name}.kicad_pro", "net": folder / f"{name}.net",
        "board": folder / f"{name}.kicad_pcb", "work": drafts / f"{name}.kicad_pcb",
    }


def read_netlist(path):
    tree = kicad.Document.load(path).tree
    parts = {
        kicad.child(part, "ref")[1]: {
            "value": kicad.child(part, "value")[1],
            "footprint": (kicad.child(part, "footprint") or [None, ""])[1],
            "symbol": (kicad.child(part, "tstamps") or [None, ""])[1],
        }
        for part in kicad.children(kicad.child(tree, "components"), "comp")
    }
    nets = {
        kicad.child(net, "name")[1]: [(kicad.child(pad, "ref")[1], kicad.child(pad, "pin")[1]) for pad in kicad.children(net, "node")]
        for net in kicad.children(kicad.child(tree, "nets"), "net")
    }
    return parts, nets


_FOLDERS = {}


def footprint_folders(variant):
    if variant not in _FOLDERS:
        table = workspace.library_tables("footprints", project=str(variant_paths(variant)["pro"]))
        _FOLDERS[variant] = {entry["name"]: entry["path"] for entry in table["entries"] if entry["path"]}
    return _FOLDERS[variant]


_FOOTPRINTS = {}


def footprint_info(footprint, variant):
    """Pads (number, x, y, width, height, drill) and the courtyard box of a library footprint, in its own frame."""
    key = (footprint, variant)
    if key in _FOOTPRINTS:
        return _FOOTPRINTS[key]
    library_name, file_name = footprint.split(":", 1)
    tree = kicad.Document.load(Path(footprint_folders(variant)[library_name]) / f"{file_name}.kicad_mod").tree
    pads = []
    for pad in kicad.children(tree, "pad"):
        drill = kicad.child(pad, "drill")
        at = kicad.child(pad, "at")
        size = kicad.child(pad, "size")
        pads.append({"pad": pad[1], "kind": str(pad[2]), "x": at[1], "y": at[2], "w": size[1], "h": size[2],
                     "drill": drill[1:] if drill else None})
    points = []
    for kind in ("fp_line", "fp_rect", "fp_poly", "fp_circle"):
        for shape in kicad.children(tree, kind):
            layer = kicad.child(shape, "layer")
            if not layer or layer[1] != "F.CrtYd":
                continue
            if kind == "fp_circle":
                centre, end = kicad.child(shape, "center"), kicad.child(shape, "end")
                radius = math.hypot(end[1] - centre[1], end[2] - centre[2])
                points += [[centre[1] - radius, centre[2] - radius], [centre[1] + radius, centre[2] + radius]]
                continue
            for name in ("start", "end"):
                entry = kicad.child(shape, name)
                if entry:
                    points.append(entry[1:3])
            listed = kicad.child(shape, "pts")
            if listed:
                points += [xy[1:3] for xy in kicad.children(listed, "xy")]
    box = None
    if points:
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        box = [min(xs), min(ys), max(xs), max(ys)]
    _FOOTPRINTS[key] = {"pads": pads, "courtyard": box}
    return _FOOTPRINTS[key]


def turn(x, y, degrees):
    """A footprint-frame point after KiCad's rotation (counter-clockwise on screen, Y down)."""
    a = math.radians(degrees)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def pad_position(position, local_x, local_y, bottom=False):
    cx, cy, degrees = position[:3]
    if bottom:
        local_x = -local_x
    dx, dy = turn(local_x, local_y, degrees)
    return round(cx + dx, 4), round(cy + dy, 4)


MODULE_BODY = [-9.75, -6.75, 9.75, 13.45]      # the ESP32-S3 module's courtyard on the board; the rest is antenna keep-out


def courtyard_box(reference, footprint, position, variant):
    info = footprint_info(footprint, variant)
    box = info["courtyard"]
    if box is None:
        return None
    if "ESP32-S3-WROOM-1" in footprint:
        box = MODULE_BODY
    corners = [turn(x, y, position[2]) for x in (box[0], box[2]) for y in (box[1], box[3])]
    xs = [position[0] + c[0] for c in corners]
    ys = [position[1] + c[1] for c in corners]
    return [min(xs), min(ys), max(xs), max(ys)]


def _inside_outline(x, y, margin=0.0):
    """True when (x, y) is inside the board outline and at least `margin` from its edge."""
    inside = False
    nearest = 1e9
    count = len(_POLYGON)
    for k in range(count):
        (ax, ay), (bx, by) = _POLYGON[k], _POLYGON[(k + 1) % count]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
        vx, vy = bx - ax, by - ay
        length2 = vx * vx + vy * vy
        t = 0.0 if length2 < 1e-12 else max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / length2))
        nearest = min(nearest, math.hypot(x - ax - t * vx, y - ay - t * vy))
    return inside and nearest >= margin


def check_placement(placement, parts, variant, gap=0.0, edge=0.3, holes=None, hole_keepout=3.45):
    """Courtyard overlaps, courtyards off the board, and parts inside a mounting hole's keep-out. No KiCad run needed."""
    if holes is None:
        holes = [placement[reference][:2] for reference in sorted(placement) if reference.startswith("H")]
    boxes = {}
    for reference, part in parts.items():
        if reference not in placement:
            continue
        box = courtyard_box(reference, part["footprint"], placement[reference], variant)
        if box:
            boxes[reference] = (box, len(placement[reference]) > 3 and placement[reference][3] == "B")
    overlaps, outside, near_hole = [], [], []
    names = sorted(boxes)
    for i, a in enumerate(names):
        (ax1, ay1, ax2, ay2), a_bottom = boxes[a]
        if not a.startswith(("H", "U1")) or a == "U1":
            for x, y in ((ax1, ay1), (ax2, ay1), (ax1, ay2), (ax2, ay2)):
                if a != "U1" and a != "J1" and not _inside_outline(x, y, edge):
                    outside.append(a)
                    break
        if not a.startswith("H"):
            for hx, hy in holes:
                nearest = math.hypot(max(ax1 - hx, 0, hx - ax2), max(ay1 - hy, 0, hy - ay2))
                if nearest < hole_keepout and not a_bottom:
                    near_hole.append((a, round(nearest, 2)))
        for b in names[i + 1:]:
            (bx1, by1, bx2, by2), b_bottom = boxes[b]
            if a_bottom != b_bottom or a.startswith("H") or b.startswith("H"):
                continue
            ox = min(ax2, bx2) - max(ax1, bx1)
            oy = min(ay2, by2) - max(ay1, by1)
            if ox > -gap and oy > -gap:
                overlaps.append((a, b, round(min(ox, oy), 3)))
    missing = sorted(set(parts) - set(placement))
    return {"overlaps": overlaps, "outside": sorted(set(outside)), "nearHole": near_hole, "missing": missing}


def build_board(placement, target, variant, parts, nets, copper_layers=2):
    """Writes a new board file: outline, footprints at their places (fourth tuple item "B" puts a part on the back), nets."""
    pins = {}
    for net_name, members in nets.items():
        for reference, number in members:
            pins.setdefault(reference, {})[number] = net_name
    folders = footprint_folders(variant)
    job = {
        "board": str(target), "outline": OUTLINE, "layers": copper_layers,
        "parts": [{
            "reference": reference, "value": part["value"], "footprint": part["footprint"], "symbol": part["symbol"],
            "folder": folders.get(part["footprint"].split(":", 1)[0], ""),
            "x": placement[reference][0], "y": placement[reference][1], "rotation": placement[reference][2],
            "bottom": len(placement[reference]) > 3 and placement[reference][3] == "B",
            "pins": pins.get(reference, {}),
        } for reference, part in parts.items()],
    }
    code = "JOB = " + repr(json.dumps(job)) + r'''
import json
job = json.loads(JOB)
board = pcbnew.BOARD()
board.SetCopperLayerCount(job["layers"])
def at(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
for piece in job["outline"]:
    edge = pcbnew.PCB_SHAPE(board)
    if piece[0] == "line":
        edge.SetShape(pcbnew.SHAPE_T_SEGMENT)
        edge.SetStart(at(*piece[1]))
        edge.SetEnd(at(*piece[2]))
    else:
        edge.SetShape(pcbnew.SHAPE_T_ARC)
        edge.SetArcGeometry(at(*piece[1]), at(*piece[2]), at(*piece[3]))
    edge.SetLayer(pcbnew.Edge_Cuts)
    edge.SetWidth(pcbnew.FromMM(0.1))
    board.Add(edge)
nets = {}
def net(name):
    if name not in nets:
        nets[name] = pcbnew.NETINFO_ITEM(board, name)
        board.Add(nets[name])
    return nets[name]
missing = []
for part in job["parts"]:
    library, name = part["footprint"].split(":", 1)
    footprint = pcbnew.FootprintLoad(part["folder"], name) if part["folder"] else None
    if footprint is None:
        missing.append(part["reference"])
        continue
    footprint.SetFPID(pcbnew.LIB_ID(library, name))
    footprint.SetReference(part["reference"])
    footprint.SetValue(part["value"])
    if part["symbol"]:
        footprint.SetPath(pcbnew.KIID_PATH("/" + part["symbol"]))
    board.Add(footprint)
    footprint.SetPosition(at(part["x"], part["y"]))
    if part["bottom"]:
        footprint.SetLayerAndFlip(pcbnew.B_Cu)
    footprint.SetOrientationDegrees(part["rotation"])
    for pad in footprint.Pads():
        wanted = part["pins"].get(pad.GetNumber())
        if wanted:
            pad.SetNet(net(wanted))
pcbnew.SaveBoard(job["board"], board, True)
print(json.dumps({"footprints": len(board.GetFootprints()), "nets": len(nets), "missingFootprints": missing,
                  "copperLayers": board.GetCopperLayerCount()}))
'''
    target = Path(target)
    if target.exists():
        target.unlink()
    return workspace.native_script(code, timeout=110).stdout


def export_svg(board_path, out_path, layers="F.Cu,B.Cu,F.CrtYd,Edge.Cuts"):
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    result = workspace.cli("pcb", "export", "svg", "--layers", layers, "--mode-single", "--page-size-mode", "2",
                           "--exclude-drawing-sheet", "--output", str(out_path), str(board_path), check=False)
    return result.returncode, result.stderr[-300:]


def add_zones(board_path, net, layers, clearance=0.2, min_width=0.2, thermal_gap=0.25, spoke=0.4, connection="thermal", name=""):
    """One zone of `net` on each layer named, drawn as a box around the whole board (KiCad clips it at the edge)."""
    job = {"path": str(board_path), "net": net, "layers": list(layers), "clearance": clearance, "min": min_width,
           "gap": thermal_gap, "spoke": spoke, "connection": connection, "name": name}
    code = "JOB = " + repr(json.dumps(job)) + r'''
import json
job = json.loads(JOB)
board = pcbnew.LoadBoard(job["path"])
box = board.GetBoardEdgesBoundingBox()
grow = pcbnew.FromMM(1.0)
added = []
for layer in job["layers"]:
    zone = pcbnew.ZONE(board)
    zone.SetLayer(board.GetLayerID(layer))
    zone.SetNet(board.FindNet(job["net"]))
    zone.SetLocalClearance(pcbnew.FromMM(job["clearance"]))
    zone.SetMinThickness(pcbnew.FromMM(job["min"]))
    zone.SetThermalReliefGap(pcbnew.FromMM(job["gap"]))
    zone.SetThermalReliefSpokeWidth(pcbnew.FromMM(job["spoke"]))
    zone.SetPadConnection({"solid": pcbnew.ZONE_CONNECTION_FULL, "none": pcbnew.ZONE_CONNECTION_NONE,
                           "thermal": pcbnew.ZONE_CONNECTION_THERMAL}[job["connection"]])
    zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    if job["name"]:
        zone.SetZoneName(job["name"] + " " + layer)
    outline = zone.Outline()
    outline.NewOutline()
    for x, y in ((box.GetLeft() - grow, box.GetTop() - grow), (box.GetRight() + grow, box.GetTop() - grow),
                 (box.GetRight() + grow, box.GetBottom() + grow), (box.GetLeft() - grow, box.GetBottom() + grow)):
        outline.Append(int(x), int(y))
    board.Add(zone)
    added.append(layer)
pcbnew.SaveBoard(job["path"], board, True)
print(json.dumps({"zonesAdded": added, "zonesOnBoard": len(list(board.Zones()))}))
'''
    return workspace.native_script(code, timeout=110).stdout


def fill_zones(board_path):
    code = "PATH = " + repr(str(board_path)) + r'''
board = pcbnew.LoadBoard(PATH)
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(PATH, board, True)
print(sum(1 for zone in board.Zones() if zone.IsFilled()), "zones filled")
'''
    return workspace.native_script(code, timeout=110).stdout


def export_geometry(board_path, out_path):
    """Everything copper on a filled board, as plain numbers, for checks made outside KiCad: zone fill pieces, pads,
    vias and tracks of every net, in millimetres."""
    job = {"path": str(board_path), "out": str(out_path)}
    code = "JOB = " + repr(json.dumps(job)) + r"""
import json
job = json.loads(JOB)
board = pcbnew.LoadBoard(job["path"])
mm = pcbnew.ToMM
def chain(line):
    return [[round(mm(line.CPoint(index).x), 4), round(mm(line.CPoint(index).y), 4)] for index in range(line.PointCount())]
out = {"zones": [], "pads": [], "vias": [], "tracks": []}
for zone in board.Zones():
    for layer in zone.GetLayerSet().Seq():
        polys = zone.GetFilledPolysList(layer)
        for index in range(polys.OutlineCount()):
            out["zones"].append({"net": zone.GetNetname(), "layer": board.GetLayerName(layer), "outline": chain(polys.Outline(index)),
                                 "holes": [chain(polys.Hole(index, hole)) for hole in range(polys.HoleCount(index))]})
for footprint in board.GetFootprints():
    for pad in footprint.Pads():
        box = pad.GetBoundingBox()
        out["pads"].append({"pad": footprint.GetReference() + "." + pad.GetNumber(), "net": pad.GetNetname(),
                            "at": [round(mm(pad.GetPosition().x), 4), round(mm(pad.GetPosition().y), 4)],
                            "box": [round(mm(box.GetLeft()), 4), round(mm(box.GetTop()), 4), round(mm(box.GetRight()), 4), round(mm(box.GetBottom()), 4)],
                            "through": pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH),
                            "front": pad.IsOnLayer(pcbnew.F_Cu), "back": pad.IsOnLayer(pcbnew.B_Cu)})
for track in board.GetTracks():
    if track.GetClass() == "PCB_VIA":
        out["vias"].append({"net": track.GetNetname(), "at": [round(mm(track.GetPosition().x), 4), round(mm(track.GetPosition().y), 4)],
                            "diameter": round(mm(track.GetWidth(pcbnew.F_Cu)), 3), "drill": round(mm(track.GetDrillValue()), 3)})
    else:
        out["tracks"].append({"net": track.GetNetname(), "layer": board.GetLayerName(track.GetLayer()), "width": round(mm(track.GetWidth()), 3),
                              "start": [round(mm(track.GetStart().x), 4), round(mm(track.GetStart().y), 4)],
                              "end": [round(mm(track.GetEnd().x), 4), round(mm(track.GetEnd().y), 4)]})
out["courtyards"] = []
for footprint in board.GetFootprints():
    footprint.BuildCourtyardCaches()
    for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        polys = footprint.GetCourtyard(layer)
        for index in range(polys.OutlineCount()):
            out["courtyards"].append({"reference": footprint.GetReference(), "layer": board.GetLayerName(layer), "outline": chain(polys.Outline(index))})
out["edge"] = []
edge = pcbnew.SHAPE_POLY_SET()
if board.GetBoardPolygonOutlines(edge, True):
    for index in range(edge.OutlineCount()):
        out["edge"].append(chain(edge.Outline(index)))
with open(job["out"], "w", encoding="utf-8") as handle:
    json.dump(out, handle)
print(json.dumps({key: len(value) for key, value in out.items()}))
"""
    return json.loads(workspace.native_script(code, timeout=110).stdout.strip().splitlines()[-1])


def schematic_fields(schematic_path):
    """What the schematic holds for each part: its fields, its description and whether it is in the bill of materials."""
    netlist = Path(schematic_path).with_suffix(".fields.net")
    workspace.cli("sch", "export", "netlist", "--output", str(netlist), str(schematic_path))
    tree = kicad.Document.load(netlist).tree
    wanted = {}
    for part in kicad.children(kicad.child(tree, "components"), "comp"):
        fields = {kicad.child(entry, "name")[1]: entry[-1] if isinstance(entry[-1], str) else ""
                  for entry in kicad.children(kicad.child(part, "fields") or [], "field")}
        wanted[kicad.child(part, "ref")[1]] = {
            "fields": fields, "description": (kicad.child(part, "description") or [None, ""])[1],
            "properties": [kicad.child(entry, "name")[1] for entry in kicad.children(part, "property")]}
    netlist.unlink(missing_ok=True)
    return wanted


def sync_fields(board_path, wanted):
    """Gives every footprint the symbol fields the schematic has and the board lacks (hidden, on the fabrication
    layer), the symbol's description, and the symbol's 'in bill of materials' setting, so that KiCad's check of the
    board against the schematic comes out empty. Copper is not touched."""
    job = {"path": str(board_path), "wanted": wanted}
    code = "JOB = " + repr(json.dumps(job)) + r"""
import json
job = json.loads(JOB)
board = pcbnew.LoadBoard(job["path"])
skip = {"Reference", "Value", "Footprint", "Description"}
added = {}
described = 0
bom = 0
for footprint in board.GetFootprints():
    entry = job["wanted"].get(footprint.GetReference())
    if not entry:
        continue
    present = {field.GetName(): field for field in footprint.GetFields()}
    for name, value in entry["fields"].items():
        if name in skip:
            continue
        if name not in present:
            footprint.SetField(name, value)
            for field in footprint.GetFields():
                if field.GetName() == name:
                    field.SetVisible(False)
                    field.SetLayer(pcbnew.F_Fab if footprint.GetLayer() == pcbnew.F_Cu else pcbnew.B_Fab)
                    field.SetPosition(footprint.GetPosition())
            added[name] = added.get(name, 0) + 1
        elif present[name].GetText() != value:
            present[name].SetText(value)
            added[name + " (text)"] = added.get(name + " (text)", 0) + 1
    if entry["description"] and footprint.GetLibDescription() != entry["description"]:
        footprint.SetLibDescription(entry["description"])
        described += 1
    if "Description" in present and entry["description"] and present["Description"].GetText() != entry["description"]:
        present["Description"].SetText(entry["description"])
    in_bom = "exclude_from_bom" not in entry["properties"]
    attributes = footprint.GetAttributes()
    if in_bom and attributes & pcbnew.FP_EXCLUDE_FROM_BOM:
        footprint.SetAttributes(attributes & ~pcbnew.FP_EXCLUDE_FROM_BOM)
        bom += 1
pcbnew.SaveBoard(job["path"], board, True)
print(json.dumps({"fieldsAdded": added, "descriptionsSet": described, "bomSettingMatched": bom}))
"""
    return json.loads(workspace.native_script(code, timeout=200).stdout.strip().splitlines()[-1])


def run_drc(board_path, report_path, parity=True):
    """KiCad's design rules check into a JSON report. With a schematic of the same name beside the board, the board is
    also compared with it (error log E-42, E-63): the report's "schematic_parity" list must then be empty."""
    arguments = ["pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors"]
    if parity and Path(board_path).with_suffix(".kicad_sch").is_file():
        arguments.append("--schematic-parity")
    workspace.cli(*arguments, "--output", str(report_path), str(board_path), check=False, timeout=500)
    data = json.loads(Path(report_path).read_text(encoding="utf-8"))
    kinds = {}
    for violation in data.get("violations", []):
        key = violation["severity"] + ":" + violation["type"]
        kinds[key] = kinds.get(key, 0) + 1
    return data, kinds


def dump_view(board_path, name, folder, layers="F.Cu,B.Cu,F.CrtYd,Edge.Cuts"):
    """SVG of the board plus a JSON of part and pad positions, for labelled pictures drawn outside KiCad."""
    svg = Path(folder) / f"{name}.svg"
    export_svg(board_path, svg, layers)
    loaded = kicad.BoardFile.load(board_path)
    info = {
        "parts": [{"reference": part["reference"], "at": part["at"], "rotation": part["rotation"], "side": part["side"]}
                  for part in loaded.parts()],
        "pads": [{"pad": pad["pad"], "at": pad["at"], "net": pad.get("net", ""), "box": pad["boxMm"]} for pad in loaded.pads()],
        "bounds": loaded.bounds(),
    }
    (Path(folder) / f"{name}.json").write_text(json.dumps(info), encoding="utf-8")
    return svg


def grounded_pads(board, net="GND"):
    """Which pads of the ground net reach a via or a through-hole pad by the tracks that are laid (no zone needed).
    Returns (reached, not_reached) as lists of pad dictionaries."""
    pads = board.pads(net)
    pieces = [piece for piece in board.copper(net=net) if piece["kind"] != "pad"]
    parent = list(range(len(pads) + len(pieces)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        parent[find(a)] = find(b)

    def inside(point, pad, layer=None):
        if layer and not pad["throughHole"] and layer not in pad["layers"]:
            return False
        x1, y1, x2, y2 = pad["boxMm"]
        return x1 - 1e-3 <= point[0] <= x2 + 1e-3 and y1 - 1e-3 <= point[1] <= y2 + 1e-3

    ends = {}
    for number, piece in enumerate(pieces):
        node = len(pads) + number
        if piece["kind"] == "via":
            points, layer = [tuple(piece["at"])], None
        else:
            points, layer = [tuple(piece["start"]), tuple(piece["end"])], piece["layer"]
        for point in points:
            key = (round(point[0], 3), round(point[1], 3))
            for other, other_layer in ends.get(key, []):
                if layer is None or other_layer is None or layer == other_layer:
                    union(node, other)
            ends.setdefault(key, []).append((node, layer))
            for index, pad in enumerate(pads):
                if inside(point, pad, layer):
                    union(node, index)
    anchored = set()
    for number, piece in enumerate(pieces):
        if piece["kind"] == "via":
            anchored.add(find(len(pads) + number))
    for index, pad in enumerate(pads):
        if pad["throughHole"]:
            anchored.add(find(index))
    reached = [pad for index, pad in enumerate(pads) if find(index) in anchored]
    missing = [pad for index, pad in enumerate(pads) if find(index) not in anchored]
    return reached, missing


def finish_silk(board_path, labels=(), back_text=(), show=("U", "J", "D", "SW", "F", "C", "R"), text_height=1.0, text_width=0.8, thickness=0.15, title=None):
    """Silkscreen on a finished board, with KiCad's own text boxes.
    References whose prefix is in `show` are put beside their part where they overlap no pad, no courtyard, no silk
    drawing and no other text; where there is no such place, and for every other part, the reference is hidden on the
    silkscreen (it stays on the fabrication layer, for the assembly drawing). `labels` are function texts at chosen
    places, [text, x, y, height, angle]; one that would lie on a pad is left out and reported. `back_text` are lines on
    the back, [x, y, text, height]."""
    job = {"path": str(board_path), "labels": [list(entry) for entry in labels], "back": [list(entry) for entry in back_text],
           "show": list(show), "h": text_height, "w": text_width, "t": thickness, "polygon": _POLYGON, "title": title}
    code = "JOB = " + repr(json.dumps(job)) + r"""
import json, math
job = json.loads(JOB)
board = pcbnew.LoadBoard(job["path"])
MM = pcbnew.FromMM
polygon = job["polygon"]

def inside(x, y, margin=0.35):
    hit, nearest, count = False, 1e9, len(polygon)
    for k in range(count):
        (ax, ay), (bx, by) = polygon[k], polygon[(k + 1) % count]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
        vx, vy = bx - ax, by - ay
        length2 = vx * vx + vy * vy
        t = 0.0 if length2 < 1e-12 else max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / length2))
        nearest = min(nearest, math.hypot(x - ax - t * vx, y - ay - t * vy))
    return hit and nearest >= margin

def box_of(item, grow=0.0):
    b = item.GetBoundingBox() if not hasattr(item, "GetLeft") else item
    return (pcbnew.ToMM(b.GetLeft()) - grow, pcbnew.ToMM(b.GetTop()) - grow, pcbnew.ToMM(b.GetRight()) + grow, pcbnew.ToMM(b.GetBottom()) + grow)

def hits(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

def text_box(text, grow=0.05):
    # KiCad's bounding box of a text is a whole line high; the letters themselves are the text height
    b = text.GetBoundingBox()
    x, y = pcbnew.ToMM(text.GetPosition().x), pcbnew.ToMM(text.GetPosition().y)
    across = (pcbnew.ToMM(text.GetTextHeight()) + pcbnew.ToMM(text.GetTextThickness())) / 2 + grow
    if abs(text.GetTextAngleDegrees()) % 180 < 1:
        half = pcbnew.ToMM(b.GetWidth()) / 2 + grow
        return (x - half, y - across, x + half, y + across)
    half = pcbnew.ToMM(b.GetHeight()) / 2 + grow
    return (x - across, y - half, x + across, y + half)

pads, yards, holes = [], {}, []
for footprint in board.GetFootprints():
    reference = footprint.GetReference()
    for pad in footprint.Pads():
        pads.append(box_of(pad, 0.12))
    for drawing in footprint.GraphicalItems():
        if drawing.GetLayer() == pcbnew.F_SilkS:
            pads.append(box_of(drawing, 0.05))
    yard = footprint.GetCourtyard(pcbnew.F_CrtYd)
    if yard.OutlineCount():
        yards[reference] = box_of(yard.BBox(), -0.05)
    else:
        boxes = [box_of(pad) for pad in footprint.Pads()]
        yards[reference] = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
for track in board.GetTracks():
    if track.Type() == pcbnew.PCB_VIA_T:
        x, y = pcbnew.ToMM(track.GetPosition().x), pcbnew.ToMM(track.GetPosition().y)
        holes.append((x - 0.28, y - 0.28, x + 0.28, y + 0.28))
placed = []

def style(text, height, width, thickness, layer=pcbnew.F_SilkS):
    text.SetLayer(layer)
    text.SetTextSize(pcbnew.VECTOR2I(MM(width), MM(height)))
    text.SetTextThickness(MM(thickness))
    text.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    text.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    text.SetItalic(False)

def near(boxes, area):
    return [box for box in boxes if hits(box, area)]

def settle(text, anchor, skip, reach=(0.15, 0.6, 1.2), avoid_vias=True):
    # tries places round the anchor box, nearest first; returns True when one is free.
    # The text's box is measured once for each angle; every place tried after that is plain arithmetic.
    x1, y1, x2, y2 = anchor
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    area = (x1 - 6.0, y1 - 6.0, x2 + 6.0, y2 + 6.0)
    blocked = near(pads, area) + near(placed, area) + near(list(yards.values()), area) + (near(holes, area) if avoid_vias else [])
    tries = []
    shape = {}
    for angle in (0, 90):
        text.SetTextAngleDegrees(angle)
        text.SetPosition(pcbnew.VECTOR2I(MM(cx), MM(cy)))
        b = text_box(text)
        shape[angle] = (b[0] - cx, b[1] - cy, b[2] - cx, b[3] - cy)
        tw, th = b[2] - b[0], b[3] - b[1]
        turned = 0.3 if angle else 0.0
        for gap in reach:
            count_x = int((x2 - x1 + tw) / 0.8) + 1
            count_y = int((y2 - y1 + th) / 0.8) + 1
            for k in range(-count_x, count_x + 1):
                s = k * 0.4
                tries.append((gap + abs(s) * 0.5 + turned, angle, cx + s, y1 - gap - th / 2))
                tries.append((gap + abs(s) * 0.5 + turned, angle, cx + s, y2 + gap + th / 2))
            for k in range(-count_y, count_y + 1):
                s = k * 0.4
                tries.append((gap + abs(s) * 0.5 + turned, angle, x1 - gap - tw / 2, cy + s))
                tries.append((gap + abs(s) * 0.5 + turned, angle, x2 + gap + tw / 2, cy + s))
    for _, angle, x, y in sorted(tries):
        offsets = shape[angle]
        box = (x + offsets[0], y + offsets[1], x + offsets[2], y + offsets[3])
        if any(hits(box, other) for other in blocked):
            continue
        if not all(inside(px, py) for px in (box[0], box[2]) for py in (box[1], box[3])):
            continue
        text.SetTextAngleDegrees(angle)
        text.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        placed.append(box)
        return True
    return False

shown, hidden = [], []
order = sorted(board.GetFootprints(), key=lambda fp: -(yards[fp.GetReference()][2] - yards[fp.GetReference()][0]) * (yards[fp.GetReference()][3] - yards[fp.GetReference()][1]))
labels_placed, labels_failed = [], []
for words, x, y, height, angle in job["labels"]:
    text = pcbnew.PCB_TEXT(board)
    text.SetText(words)
    style(text, height, height * 0.8, max(job["t"], height * 0.15))
    text.SetTextAngleDegrees(angle)
    text.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    box = text_box(text)
    clash = [other for other in pads if hits(box, other)]
    if clash or not all(inside(px, py) for px in (box[0], box[2]) for py in (box[1], box[3])):
        labels_failed.append([words, [round(v, 2) for v in box], [[round(v, 2) for v in other] for other in clash[:2]]])
        continue
    board.Add(text)
    placed.append(box)
    labels_placed.append(words)
for footprint in order:
    reference = footprint.GetReference()
    field = footprint.Reference()
    footprint.Value().SetVisible(False)
    style(field, job["h"], job["w"], job["t"])
    prefix = reference.rstrip("0123456789")
    if prefix not in job["show"]:
        field.SetVisible(False)
        field.SetPosition(footprint.GetPosition())
        hidden.append(reference)
        continue
    field.SetVisible(True)
    if settle(field, yards[reference], reference, reach=(0.15, 0.5, 0.9)) or settle(field, yards[reference], reference, reach=(0.15, 0.5, 0.9, 1.4), avoid_vias=False):
        shown.append(reference)
    else:
        field.SetVisible(False)
        field.SetPosition(footprint.GetPosition())
        hidden.append(reference)
for x, y, words, height in job["back"]:
    text = pcbnew.PCB_TEXT(board)
    text.SetText(words)
    style(text, height, height * 0.85, max(0.15, height * 0.15), pcbnew.B_SilkS)
    text.SetMirrored(True)
    text.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    board.Add(text)
if job["title"]:
    block = board.GetTitleBlock()
    block.SetTitle(job["title"].get("title", ""))
    block.SetRevision(job["title"].get("revision", ""))
    block.SetDate(job["title"].get("date", ""))
    block.SetCompany(job["title"].get("company", ""))
    block.SetComment(0, job["title"].get("comment", ""))
pcbnew.SaveBoard(job["path"], board, True)
print(json.dumps({"shown": sorted(shown), "hiddenCount": len(hidden), "hiddenOfShownKinds": sorted(r for r in hidden if r.rstrip("0123456789") in job["show"]), "labels": labels_placed, "labelsFailed": labels_failed}))
"""
    return workspace.native_script(code, timeout=280).stdout


LABEL_FOR_NET = [("+5V", "5V"), ("+3.3VA", "3VA"), ("+3.3V", "3V3"), ("GND", "GND"), ("/ADC_SCLK", "SCK"), ("/ADC_MOSI", "MOSI"),
                 ("/ADC_MISO", "MISO"), ("/ADC_CLK", "CLK"), ("/MCU_CLK", "CLK"), ("/ADC_DRDY", "DRDY")]
# The ADXL335's sensitive axes, from its datasheet's Figure 24 (redrawn in docs/figures/adxl335_datasheet_fig24_orientation_redrawn.png):
# seen from the top with the pin 1 dot at the upper left, +X points from pin 1 toward pin 4, +Y from pin 5 toward pin 8, +Z out of the top.
SENSOR_NAMES = {"U2": "A", "U3": "B", "U4": "C"}


def auto_label_positions(board_path, wanted, clear=0.12, around_reference_texts=False):
    """Finds a free place on the front silkscreen for each text of `wanted` ([{"text", "near": reference, "height"}]) beside the
    part it belongs to: clear of every part's courtyard, of pads, of mounting holes, of the board edge and of the other texts.
    Changes nothing. Returns [[text, x, y, height, degrees], ...] and the texts that found no place."""
    job = {"path": str(board_path), "wanted": wanted, "clear": clear, "refs": around_reference_texts}
    code = "JOB = " + repr(json.dumps(job)) + r"""
import json
job = json.loads(JOB)
board = pcbnew.LoadBoard(job["path"])
MM, mm = pcbnew.FromMM, pcbnew.ToMM
outline = pcbnew.SHAPE_POLY_SET()
board.GetBoardPolygonOutlines(outline, True)
def rect(box, grow=0.0):
    return [mm(box.GetLeft()) - grow, mm(box.GetTop()) - grow, mm(box.GetRight()) + grow, mm(box.GetBottom()) + grow]
def hits(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
def inside(box, margin=0.45):
    xs = (box[0] - margin, (box[0] + box[2]) / 2, box[2] + margin)
    ys = (box[1] - margin, (box[1] + box[3]) / 2, box[3] + margin)
    return all(outline.Contains(pcbnew.VECTOR2I(MM(x), MM(y))) for x in xs for y in ys)
bodies, taken = {}, []
for footprint in board.GetFootprints():
    if footprint.GetLayer() != pcbnew.F_Cu:
        continue
    footprint.BuildCourtyardCaches()
    yard = footprint.GetCourtyard(pcbnew.F_CrtYd)
    box = rect(yard.BBox(), -0.15) if yard.OutlineCount() else rect(footprint.GetBoundingBox(False))
    for pad in footprint.Pads():
        pad_box = rect(pad.GetBoundingBox(), 0.1)
        box = [min(box[0], pad_box[0]), min(box[1], pad_box[1]), max(box[2], pad_box[2]), max(box[3], pad_box[3])]
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and mm(pad.GetDrillSize().x) > 2.5:
            box = [mm(pad.GetPosition().x) - 3.3, mm(pad.GetPosition().y) - 3.3, mm(pad.GetPosition().x) + 3.3, mm(pad.GetPosition().y) + 3.3]
    if footprint.GetReference() == "U1":            # the module: only what lies on the board counts
        box = [box[0], max(box[1], mm(board.GetBoardEdgesBoundingBox().GetTop())), box[2], box[3]]
    bodies[footprint.GetReference()] = box
for drawing in board.GetDrawings():
    if drawing.GetClass() == "PCB_TEXT" and drawing.GetLayer() == pcbnew.F_SilkS:
        taken.append(rect(drawing.GetBoundingBox(), 0.1))
if job["refs"]:
    for footprint in board.GetFootprints():
        reference = footprint.Reference()
        if reference.IsVisible() and reference.GetLayer() == pcbnew.F_SilkS:
            taken.append(rect(reference.GetBoundingBox(), 0.1))
placed, unplaced = [], []
for entry in job["wanted"]:
    anchor = bodies.get(entry["near"])
    if anchor is None:
        unplaced.append(entry["text"] + " (no such part)")
        continue
    height = entry.get("height", 1.0)
    probe = pcbnew.PCB_TEXT(board)
    probe.SetText(entry["text"])
    probe.SetLayer(pcbnew.F_SilkS)
    probe.SetTextSize(pcbnew.VECTOR2I(MM(height * 0.85), MM(height)))
    probe.SetTextThickness(MM(0.15 if height < 1.5 else 0.25))
    found = None
    cx, cy = (anchor[0] + anchor[2]) / 2, (anchor[1] + anchor[3]) / 2
    tries = []
    for degrees in (0, 90):
        probe.SetTextAngleDegrees(degrees)
        probe.SetPosition(pcbnew.VECTOR2I(MM(cx), MM(cy)))
        box = rect(probe.GetBoundingBox())
        w, h = box[2] - box[0], box[3] - box[1]
        steps = [index * 0.25 for index in range(-36, 37)]
        for dx in steps:
            for dy in steps:
                x, y = cx + dx, cy + dy
                gap_x = max(anchor[0] - (x + w / 2), (x - w / 2) - anchor[2], 0.0)
                gap_y = max(anchor[1] - (y + h / 2), (y - h / 2) - anchor[3], 0.0)
                away = (gap_x ** 2 + gap_y ** 2) ** 0.5
                if away < 0.2 and not (gap_x or gap_y):
                    continue
                tries.append((away + (0.6 if degrees else 0.0) + 0.02 * (abs(dx) + abs(dy)), x, y, w, h, degrees))
    for away, x, y, w, h, degrees in sorted(tries):
        if away > 7.5:
            break
        box = [x - w / 2 - job["clear"], y - h / 2 - job["clear"], x + w / 2 + job["clear"], y + h / 2 + job["clear"]]
        if not inside(box):
            continue
        if any(hits(box, other) for name, other in bodies.items()) or any(hits(box, other) for other in taken):
            continue
        found = [entry["text"], round(x, 3), round(y, 3), height, degrees]
        break
    if found:
        placed.append(found)
        x, y, w, h = found[1], found[2], w, h
        taken.append([x - w / 2 - 0.1, y - h / 2 - 0.1, x + w / 2 + 0.1, y + h / 2 + 0.1])
    else:
        unplaced.append(entry["text"])
print(json.dumps({"placed": placed, "unplaced": unplaced}))
"""
    return json.loads(workspace.native_script(code, timeout=200).stdout.strip().splitlines()[-1])


def add_marks(board_path, front_texts=(), back_lines=(), sensors=SENSOR_NAMES, group="SHM silkscreen marks"):
    """Adds to the silkscreen, as one named group that a second run replaces: texts on the front ([[text, x, y, height, degrees]]),
    text lines on the back ([[x, y, text, height]], mirrored so they read from the back), and on the back under each
    accelerometer its letter and two arrows along its +X and +Y sensitive axes, worked out from where its pads lie."""
    job = {"path": str(board_path), "front": [list(entry) for entry in front_texts], "back": [list(entry) for entry in back_lines],
           "sensors": sensors, "group": group}
    code = "JOB = " + repr(json.dumps(job)) + r"""
import json, math
job = json.loads(JOB)
board = pcbnew.LoadBoard(job["path"])
MM, mm = pcbnew.FromMM, pcbnew.ToMM
for old in list(board.Groups()):
    if old.GetName() == job["group"]:
        for item in list(old.GetItems()):
            board.Delete(item)
        board.Delete(old)
group = pcbnew.PCB_GROUP(board)
group.SetName(job["group"])
board.Add(group)
def at(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))
def put_text(value, x, y, height, layer, degrees=0, mirrored=False, thick=None):
    item = pcbnew.PCB_TEXT(board)
    item.SetText(value)
    item.SetLayer(layer)
    item.SetTextSize(pcbnew.VECTOR2I(MM(height * 0.85), MM(height)))
    item.SetTextThickness(MM(thick or (0.15 if height < 1.5 else 0.25)))
    item.SetTextAngleDegrees(degrees)
    item.SetMirrored(mirrored)
    item.SetPosition(at(x, y))
    board.Add(item)
    group.AddItem(item)
def put_line(a, b, layer, width=0.2):
    item = pcbnew.PCB_SHAPE(board)
    item.SetShape(pcbnew.SHAPE_T_SEGMENT)
    item.SetStart(at(*a))
    item.SetEnd(at(*b))
    item.SetLayer(layer)
    item.SetWidth(MM(width))
    board.Add(item)
    group.AddItem(item)
def arrow(origin, direction, length, layer):
    tip = (origin[0] + direction[0] * length, origin[1] + direction[1] * length)
    put_line(origin, tip, layer)
    for turn in (150, -150):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        put_line(tip, (tip[0] + (direction[0] * c - direction[1] * s) * 0.9, tip[1] + (direction[0] * s + direction[1] * c) * 0.9), layer)
    return tip
for value, x, y, height, degrees in job["front"]:
    put_text(value, x, y, height, pcbnew.F_SilkS, degrees)
for x, y, value, height in job["back"]:
    put_text(value, x, y, height, pcbnew.B_SilkS, mirrored=True)
axes = {}
for reference, letter in job["sensors"].items():
    footprint = board.FindFootprintByReference(reference)
    pads = {pad.GetNumber(): (mm(pad.GetPosition().x), mm(pad.GetPosition().y)) for pad in footprint.Pads()}
    def unit(a, b):
        dx, dy = pads[b][0] - pads[a][0], pads[b][1] - pads[a][1]
        size = math.hypot(dx, dy)
        return (round(dx / size), round(dy / size))
    ex, ey = unit("1", "4"), unit("5", "8")
    centre = (mm(footprint.GetPosition().x), mm(footprint.GetPosition().y))
    start = (centre[0] - (ex[0] + ey[0]) * 1.0, centre[1] - (ex[1] + ey[1]) * 1.0)
    tip_x = arrow(start, ex, 4.2, pcbnew.B_SilkS)
    tip_y = arrow(start, ey, 4.2, pcbnew.B_SilkS)
    put_text("X", tip_x[0] + ex[0] * 1.1, tip_x[1] + ex[1] * 1.1, 1.2, pcbnew.B_SilkS, mirrored=True, thick=0.2)
    put_text("Y", tip_y[0] + ey[0] * 1.1, tip_y[1] + ey[1] * 1.1, 1.2, pcbnew.B_SilkS, mirrored=True, thick=0.2)
    put_text(letter, start[0] - (ex[0] + ey[0]) * 1.9, start[1] - (ex[1] + ey[1]) * 1.9, 2.0, pcbnew.B_SilkS, mirrored=True, thick=0.3)
    axes[letter] = {"sensor": reference, "plusX": ex, "plusY": ey}
pcbnew.SaveBoard(job["path"], board, True)
print(json.dumps({"front": len(job["front"]), "backLines": len(job["back"]), "axes": axes}))
"""
    return json.loads(workspace.native_script(code, timeout=200).stdout.strip().splitlines()[-1])


def clear_silk_texts(board_path, group="SHM silkscreen marks"):
    """Takes every free text off both silkscreen layers, and the group of marks: for laying the silkscreen again."""
    code = "PATH, GROUP = " + repr((str(board_path), group)) + r"""
board = pcbnew.LoadBoard(PATH)
removed = 0
for old in list(board.Groups()):
    if old.GetName() == GROUP:
        for item in list(old.GetItems()):
            board.Delete(item)
            removed += 1
        board.Delete(old)
for drawing in list(board.GetDrawings()):
    if drawing.GetClass() == "PCB_TEXT" and drawing.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
        board.Delete(drawing)
        removed += 1
pcbnew.SaveBoard(PATH, board, True)
print(removed)
"""
    return int(workspace.native_script(code, timeout=110).stdout.strip().splitlines()[-1])


def wanted_labels(board_path):
    """The function labels a board of this design gets: one for each test pad (by its net), LED, button, the receptacle and each sensor."""
    board = kicad.BoardFile.load(board_path)
    wanted = []
    for part in board.parts():
        reference = part["reference"]
        if reference.startswith("TP"):
            net = next(iter(part["pads"].values()), "")
            label = next((short for prefix, short in LABEL_FOR_NET if net.startswith(prefix)), None)
            if label:
                wanted.append({"text": label, "near": reference, "height": 1.0})
    wanted += [{"text": text_value, "near": reference, "height": height} for reference, text_value, height in (
        ("U2", "A", 1.8), ("U3", "B", 1.8), ("U4", "C", 1.8), ("D1", "PWR", 1.0), ("D2", "STAT", 1.0), ("D3", "ACT", 1.0),
        ("SW1", "RST", 1.0), ("SW2", "BOOT", 1.0), ("J1", "USB-C", 1.0))]
    return wanted


def make_fabrication(variant, limits, limits_from, accepted=(), assembly=True, part_field="LCSC", form="jlcpcb", gerber_options=()):
    """Gerbers, drill files, a zip of both, and (assembly=True) the placement file and bill of materials, made only
    when the file's zone fills are current and KiCad's design rules check shows nothing missing and no error.
    `limits` are the manufacturer's published minimums in mm; a feature below one stops the export unless it is in
    `accepted`. Returns what was written and what was compared."""
    import csv
    import os
    import shutil
    from collections import Counter
    paths = variant_paths(variant)
    source_board = paths["board"]
    out = paths["folder"] / "fabrication"
    result = {"madeFrom": str(source_board), "written": [], "stopped": None}
    board = kicad.BoardFile.load(source_board)
    layers = board.describe()["copperLayers"]
    try:
        if [zone for zone in board.zones() if zone["stale"] or not zone["filled"]]:
            raise RuntimeError("a zone is not filled, or its fill is older than the tracks: fill the zones first")
        out.mkdir(parents=True, exist_ok=True)
        report = out / "design-rules-check.json"
        parity = ["--schematic-parity"] if paths["sch"].is_file() else []   # the board is compared with its schematic too
        ran = workspace.cli("pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors", *parity, "--output", str(report),
                            str(source_board), check=False, timeout=500)
        if not report.is_file():
            raise RuntimeError("KiCad's design rules check did not run: " + (ran.stderr or ran.stdout).strip()[-300:])
        drc = json.loads(report.read_text(encoding="utf-8"))
        errors = Counter(found["type"] for found in drc.get("violations", []) if found["severity"] == "error" and not found.get("excluded"))
        missing = len(drc.get("unconnected_items", []))
        differences = len(drc.get("schematic_parity", []))
        result["check"] = {"unconnected": missing, "errors": dict(errors),
                           "warnings": dict(Counter(found["type"] for found in drc.get("violations", []) if found["severity"] == "warning")),
                           "comparedWithSchematic": bool(parity), "differencesFromSchematic": differences}
        smallest = board.smallest()
        below = [{**entry, "limit": limits.get(entry["feature"], 0.0)} for entry in smallest if entry["mm"] < limits.get(entry["feature"], 0.001)]
        result.update(smallest={entry["feature"]: entry["mm"] for entry in reversed(smallest)}, limits=limits, belowLimits=below,
                      accepted=list(accepted), comparedWith=limits_from)
        stops = [f"{missing} connections missing"] * bool(missing)
        stops += [f"{differences} differences between board and schematic"] * bool(differences)
        stops += [stop for stop in [*errors, *(f'{entry["feature"]}: {entry["what"]}' for entry in below)] if stop not in accepted]
        if stops:
            raise RuntimeError("not ready to order: " + "; ".join(stops))
        gerbers = out / "gerbers"
        shutil.rmtree(gerbers, ignore_errors=True)
        gerbers.mkdir()
        plot_layers = ",".join(layers + ["F.Paste", "B.Paste", "F.SilkS", "B.SilkS", "F.Mask", "B.Mask", "Edge.Cuts"])
        workspace.cli("pcb", "export", "gerbers", "--layers", plot_layers, "--subtract-soldermask", *gerber_options, "--output", str(gerbers) + os.sep, str(source_board))
        workspace.cli("pcb", "export", "drill", "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2",
                      "--output", str(gerbers) + os.sep, str(source_board))
        archive = out / (source_board.stem + "-gerbers")
        (out / (source_board.stem + "-gerbers.zip")).unlink(missing_ok=True)
        shutil.make_archive(str(archive), "zip", gerbers)
        workspace.cli("pcb", "export", "pdf", "--layers", "F.Fab,Edge.Cuts", "--mode-single", "--output", str(out / "assembly-drawing-front.pdf"),
                      str(source_board), check=False)
        workspace.cli("sch", "export", "pdf", "--output", str(out / "schematic.pdf"), str(paths["sch"]), check=False)
        if assembly:
            exported = out / "positions-as-exported.csv"
            try:
                workspace.cli("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "--output", str(exported), str(source_board))
                placed = board.placements(exported, form=form)
            finally:
                exported.unlink(missing_ok=True)
            with open(out / "positions.csv", "w", newline="", encoding="utf-8") as output:
                table = csv.DictWriter(output, fieldnames=placed["columns"])
                table.writeheader()
                table.writerows(placed["rows"])
            result["placement"] = {key: placed[key] for key in ("form", "origin", "turnedForBack", "byPadCentre", "turned", "notPopulated", "offCentre", "packages")}
            result["placement"]["notChecked"] = "the rotation and the centre the assembler's own part has for each package: no table of those is applied"
        netlist = out / (source_board.stem + ".net")
        workspace.cli("sch", "export", "netlist", "--output", str(netlist), str(paths["sch"]))
        parts = [(kicad.child(part, "ref")[1], kicad.child(part, "value")[1], (kicad.child(part, "footprint") or [None, ""])[1],
                  {kicad.child(entry, "name")[1]: entry[-1] if isinstance(entry[-1], str) else ""
                   for entry in kicad.children(kicad.child(part, "fields") or [], "field")})
                 for part in kicad.children(kicad.child(kicad.Document.load(netlist).tree, "components"), "comp")]
        netlist.unlink(missing_ok=True)
        rows = {}
        for reference, value, footprint, fields in parts:
            if footprint.split(":", 1)[0] not in ("MountingHole", "Fiducial", "TestPoint"):
                rows.setdefault((value, footprint, fields.get("Manufacturer", ""), fields.get("MPN", ""), fields.get(part_field, "")), []).append(reference)
        with open(out / "bom.csv", "w", newline="", encoding="utf-8") as output:
            table = csv.writer(output)
            table.writerow(["References", "Quantity", "Value", "Footprint", "Manufacturer", "MPN", part_field or "Assembler part"])
            for key, references in rows.items():
                table.writerow([",".join(references), len(references), *key])
        result.update(bomRows=len(rows), withoutPartNumber=sorted(reference for key, references in rows.items() if not key[3] for reference in references))
    except Exception as error:
        result["stopped"] = f"{type(error).__name__}: {error}"
        shutil.rmtree(out / "gerbers", ignore_errors=True)
        (out / (source_board.stem + "-gerbers.zip")).unlink(missing_ok=True)
    result["written"] = sorted(path.relative_to(out).as_posix() for path in out.rglob("*") if path.is_file()) if out.is_dir() else []
    return result
