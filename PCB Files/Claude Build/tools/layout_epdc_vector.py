# Layout of the EPDC variant: two copper layers inside the limits of DOST-ASTI EPDC Annex A (EPDC-MAN-PM-001 rev 02).
# Runs inside Vector's kicad_script tool (file mode) after vector_board_helpers.py and vector_router.py have been
# exec()'d with PROJECT_DIR set. Each stage reads the board file, works on it and saves it, so a stage can be run
# again on its own:  stage_build() -> stage_fanout() -> stage_signals() -> stage_rails() -> stage_planes() ->
# stage_stitch() -> stage_zones() -> stage_drc()
#
# Layers:  F.Cu   parts and nearly every track; what copper is left over is ground pour
#          B.Cu   ground pour, and the few links that cannot stay on the front

import json
import math
import time

VARIANT = "EPDC"
P = variant_paths(VARIANT)
UNROUTED = P["drafts"] / "unrouted.kicad_pcb"
STATE_FILE = P["drafts"] / "routing-state.json"
PLACEMENT_FILE = P["drafts"] / "placement-table.json"

# The USB-C receptacle has each data line on two pads, interleaved (B7 D-, A6 D+, A7 D-, B6 D+). They are joined on
# the front with no via: D- by a loop past the outer end of A6, D+ by a loop past the inner end of A7. Laid by hand
# first and never taken up. The receptacle's ground pads go straight to its shell pads, which sit in the plane.
HAND_TRACKS = [
    ("Net-(J1-D--PadA7)", "F.Cu", 0.26, [(129.025, 80.925), (127.75, 80.925), (127.75, 81.925), (129.025, 81.925)]),
    ("Net-(J1-D--PadA7)", "F.Cu", 0.26, [(129.025, 80.925), (132.45, 80.925), (132.45, 80.7125)]),
    ("Net-(J1-D+-PadA6)", "F.Cu", 0.26, [(129.025, 81.425), (130.3, 81.425), (130.3, 81.925)]),
    ("Net-(J1-D+-PadA6)", "F.Cu", 0.26, [(130.3, 81.925), (130.3, 82.425), (129.025, 82.425)]),
    ("Net-(J1-D+-PadA6)", "F.Cu", 0.26, [(130.3, 81.925), (134.35, 81.925), (134.35, 80.7125)]),
    ("GND", "F.Cu", 0.4, [(129.025, 78.475), (128.205, 77.655), (128.205, 77.355)]),
    ("GND", "F.Cu", 0.4, [(129.025, 84.875), (128.205, 85.695), (128.205, 85.995)]),
    # each regulator's enable pin (3) is tied to its input pin (1) by a loop past the ground pin between them
    ("+5V", "F.Cu", 0.3, [(124.35, 59.3375), (124.35, 60.55), (126.25, 60.55), (126.25, 59.3375)]),
    ("/5V_FILT", "F.Cu", 0.3, [(149.5625, 78.55), (148.35, 78.55), (148.35, 80.45), (149.5625, 80.45)]),
]
SEEDS = {
    "Net-(J1-D--PadA7)": ["J1.A7", "J1.B7", "U10.1"],
    "Net-(J1-D+-PadA6)": ["J1.A6", "J1.B6", "U10.3"],
    "+5V": ["U8.1", "U8.3"],
    "/5V_FILT": ["U9.1", "U9.3"],
}
# Under the receptacle's body, between its pads and the board edge: nothing of the router's on the front, no vias.
KEEPOUTS = [dict(box=(122.05, 76.4, 128.15, 86.95), layers=("F.Cu",), vias=True)]
RAILS = ["/5V_FILT", "/VBUS", "+3.3VA", "+3.3V", "+5V"]
PLANES = ("GND",)
# Vias inside the large ground pads (the module's and the three accelerometers' exposed pads).
PAD_VIAS = {
    "U1.41": [(-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)],
}


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"hand": []}


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=1), encoding="utf-8")


def read_placement():
    return {reference: tuple(values) for reference, values in json.loads(PLACEMENT_FILE.read_text(encoding="utf-8")).items()}


def open_board():
    board = kicad.BoardFile.load(P["board"])
    state = load_state()
    router = make_router(board, UNROUTED, VARIANT, hand_ids=state["hand"], seeds=SEEDS)
    for keepout in KEEPOUTS:
        router.close(**keepout)
    return board, router, state


def stage_build():
    parts, nets = read_netlist(P["net"])
    placement = read_placement()
    checked = check_placement(placement, parts, VARIANT)
    built = build_board(placement, P["board"], VARIANT, parts, nets, copper_layers=2)
    board = kicad.BoardFile.load(P["board"])
    mark = board.mark()
    for net, layer, width, points in HAND_TRACKS:
        board.add_track(net, points, layer, width=width, corner=0.2)
    problems = board.check()
    hand = [piece["id"] for piece in board.laid(mark)]
    board.save(P["board"], overwrite=True)
    board.save(UNROUTED, overwrite=True)
    save_state({"hand": hand})
    return {"placement": checked, "built": built.strip(), "handPieces": len(hand), "handProblems": problems,
            "unconnected": board.unconnected()}


def _run(router, board, plan, deadline, reports):
    for net in plan:
        if time.time() > deadline:
            break
        started = time.time()
        report = router.route_net(net, deadline=deadline)
        report["seconds"] = round(time.time() - started, 2)
        reports[net] = report
    return reports


def stage_signals(seconds=420):
    board, router, state = open_board()
    deadline = time.time() + seconds
    order = board.routing_order()
    analog = [entry["net"] for entry in order if entry["netClass"] == "Analog"]
    others = [entry["net"] for entry in order if entry["netClass"] != "Analog" and entry["net"] not in RAILS and entry["net"] not in PLANES]
    reports = _run(router, board, analog + others, deadline, {})
    open_nets = [net for net, report in reports.items() if report["missing"]]
    settled = router.settle(open_nets, deadline) if open_nets else {}
    board.save(P["board"], overwrite=True)
    return {"planned": len(analog + others), "routed": sum(1 for report in reports.values() if not report["missing"]),
            "openAfterFirstPass": {net: reports[net].get("why") for net in open_nets}, "settle": settled,
            "notReached": [net for net in analog + others if net not in reports], "checkFailures": len(router.log),
            "unconnected": board.unconnected(), "vias": board.describe()["vias"]}


def stage_rails(seconds=420):
    board, router, state = open_board()
    deadline = time.time() + seconds
    reports = _run(router, board, RAILS, deadline, {})
    open_nets = [net for net, report in reports.items() if report["missing"]]
    settled = router.settle(open_nets, deadline) if open_nets else {}
    board.save(P["board"], overwrite=True)
    return {"reports": {net: {key: report[key] for key in ("joined", "missing", "width", "seconds", "ripped") if key in report}
                        for net, report in reports.items()},
            "settle": settled, "checkFailures": len(router.log), "unconnected": board.unconnected(), "vias": board.describe()["vias"]}


def _unreached(board):
    """Pads of the plane nets that no via or through-hole pad is joined to yet: [(net, pad), ...]."""
    out = []
    for net in PLANES:
        out += [(net, pad) for pad in grounded_pads(board, net)[1]]
    return out


def _plane_pass(router, todo, deadline, *, via_price, soft=False, reach=3.0):
    results = []
    for net, pad in todo:
        if time.time() > deadline:
            break
        result = router.ground_pad(pad, net=net, via_price=via_price, soft=soft, reach=reach)
        result["net"] = net
        results.append(result)
    return results


def _pad_area(entry):
    x1, y1, x2, y2 = entry[1]["boxMm"]
    return (x2 - x1) * (y2 - y1)


def stage_fanout(seconds=300):
    """Before any signal: vias in the exposed pads, then a via beside every capacitor pad that belongs to a plane,
    then the chips' supply and ground pins, which share a capacitor's via where one is within reach."""
    board, router, state = open_board()
    deadline = time.time() + seconds
    pads_by_name = {pad["pad"]: pad for pad in board.pads("GND")}
    added = []
    mark = board.mark()
    existing = {(round(piece["at"][0], 3), round(piece["at"][1], 3)) for piece in board.copper(net="GND") if piece["kind"] == "via"}
    for name, offsets in PAD_VIAS.items():
        pad = pads_by_name[name]
        for dx, dy in offsets:
            at = (round(pad["at"][0] + dx, 4), round(pad["at"][1] + dy, 4))
            if (round(at[0], 3), round(at[1], 3)) not in existing:
                board.add_via("GND", at)
                added.append(at)
    problems = board.check(["GND"]) if added else []
    if problems:
        board.undo(mark)
        return {"padViaProblems": problems[:6]}
    hand = [piece["id"] for piece in board.laid(mark)]
    if hand:
        state["hand"] = state["hand"] + hand
        save_state(state)
        board.save(P["board"], overwrite=True)
        board, router, state = open_board()
    todo = _unreached(board)
    capacitors = sorted((entry for entry in todo if entry[1]["pad"].startswith("C")), key=_pad_area)
    chips = sorted((entry for entry in todo if entry[1]["pad"].startswith("U")), key=_pad_area)
    results = _plane_pass(router, capacitors, deadline, via_price=0.6, reach=2.5)
    results += _plane_pass(router, chips, deadline, via_price=2.0, reach=3.0)
    board.save(P["board"], overwrite=True)
    failed = [result for result in results if not result["done"]]
    lengths = sorted((result["lengthMm"], result["pad"]) for result in results if result["done"])
    return {"padVias": len(added), "tried": len(results), "failed": failed, "longest": lengths[-6:],
            "checkFailures": len(router.log), "vias": board.describe()["vias"]}


def stage_planes(seconds=420, soft=False):
    """Every pad of a plane net that is still not joined: a short track and a via. With soft=True a pad that finds
    no room may take up signal tracks, which are then laid again."""
    board, router, state = open_board()
    deadline = time.time() + seconds
    todo = sorted(_unreached(board), key=_pad_area)
    results = _plane_pass(router, todo, deadline, via_price=0.9, soft=soft, reach=4.0 if soft else 3.0)
    ripped = sorted({victim for result in results for victim in result.get("ripped", []) if isinstance(victim, str)})
    plane_victims = sorted({str(victim) for result in results for victim in result.get("ripped", []) if not isinstance(victim, str)})
    settled = router.settle(ripped, deadline, soft_first=False) if ripped else {}
    board.save(P["board"], overwrite=True)
    left = _unreached(board)
    failed = [result for result in results if not result["done"]]
    lengths = sorted((result["lengthMm"], result["pad"]) for result in results if result["done"])
    return {"tried": len(results), "notReached": [f"{net} {pad['pad']}" for net, pad in left], "failed": failed,
            "longest": lengths[-6:], "rippedSignals": ripped, "rippedPlaneGroups": plane_victims, "settle": settled,
            "checkFailures": len(router.log), "unconnected": board.unconnected(), "vias": board.describe()["vias"]}


def stage_detours(seconds=300, rounds=2):
    """Each routed net is taken up and laid again with all the others in place; the shorter result is kept."""
    board, router, state = open_board()
    deadline = time.time() + seconds
    router.via_cost = dict(router.via_cost, Power=4.0)
    nets = sorted({item["net"] for item in router.items.values() if item["net"] not in router.plane_nets})
    kept_new = []
    for _ in range(rounds):
        changed = 0
        costs = sorted(((router.net_cost(net)[0], net) for net in nets), reverse=True)
        for _, net in costs:
            if time.time() > deadline:
                break
            result = router.reroute(net)
            if result.get("restoreProblems"):
                return {"error": result}
            if result["kept"] == "new":
                kept_new.append(result)
                changed += 1
        if not changed:
            break
    board.save(P["board"], overwrite=True)
    total = sum(router.net_cost(net)[1] for net in nets)
    vias = sum(router.net_cost(net)[2] for net in nets)
    return {"improved": kept_new, "trackMm": round(total, 1), "signalVias": vias, "check": board.check()[:4],
            "unconnected": board.unconnected()}


def stage_stitch(pitch=4.0):
    """Ground vias on a coarse raster wherever one fits, so the pours on three layers are tied to the plane."""
    board, router, state = open_board()
    rules = router.rules("GND")
    window = (0, router.ny, 0, router.nx)
    maps = router.maps("GND", rules["track_width"], window)
    allowed = maps["via_full"].copy()
    taken = [piece["at"] for piece in board.copper() if piece["kind"] == "via"]
    added = []
    span = int(round(pitch / router.step))
    mark = board.mark()
    for iy in range(span // 2, router.ny, span):
        for ix in range(span // 2, router.nx, span):
            best = None
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    y, x = iy + dy, ix + dx
                    if 0 <= y < router.ny and 0 <= x < router.nx and allowed[y, x]:
                        at = router.node_xy(y, x)
                        if all(math.dist(at, other) >= rules["via_diameter"] + 0.7 for other in taken):
                            score = abs(dy) + abs(dx)
                            if best is None or score < best[0]:
                                best = (score, at)
            if best:
                board.add_via("GND", best[1])
                taken.append(best[1])
                added.append(best[1])
    problems = board.check(["GND"])
    if problems:
        bad = {(round(problem["at"][0], 2), round(problem["at"][1], 2)) for problem in problems}
        board.undo(mark)
        return {"stitchProblems": problems[:5], "count": len(problems), "bad": sorted(bad)[:10]}
    state["stitch"] = [piece["id"] for piece in board.laid(mark)]
    save_state(state)
    board.save(P["board"], overwrite=True)
    return {"stitchingVias": len(added), "vias": board.describe()["vias"]}


def stage_zones():
    """Ground pour on both sides (the copper EPDC's isolation milling leaves anyway). Run once, after everything else."""
    out = [add_zones(P["board"], "GND", ["B.Cu"], clearance=0.3, min_width=0.3, connection="solid", name="GND pour").strip()]
    out.append(add_zones(P["board"], "GND", ["F.Cu"], clearance=0.3, min_width=0.3, thermal_gap=0.3, spoke=0.5, connection="thermal", name="GND pour").strip())
    out.append(fill_zones(P["board"]).strip())
    return out


# ---------------------------------------------------------------------------------------------------------------------
# The USB-C corner, finished by hand (2026-11-28). The router could not close /VBUS here on EPDC's rules: a 1.0 mm
# via with 0.254 mm around it does not fit between the receptacle, the two CC resistors and U10, and U10's ground
# pin and VBUS pin each sit shut in between two data pads (docs/10_EPDC_VARIANT_STATUS.md, section 4). What changed:
#   R1 and R2 (the CC pull-downs) move to the open board above the receptacle. CC1 and CC2 reach them under the
#   receptacle's body, between its front and rear shell legs, beside the D- loop that already runs there.
#   The upper VBUS pad pair goes to a via and on to U10 pin 5 between U10's two pad rows.
#   The lower VBUS pad pair goes straight into the fuse. The two pairs are also joined on the back between two
#   vias: a second path beside the plug's own, so the supply never depends on a paste-plated hole.
#   D+ leaves the receptacle lower than before, which leaves room under U10 for a ground via for its pin 2.
#   Data and CC tracks are 0.26 mm wide only beside the receptacle's pads and 0.30 mm from there on.
PART_MOVES = {"R1": (126.96, 75.3, 0), "R2": (125.19, 74.1, 180)}
USB_CORNER_NETS = ("Net-(J1-CC1)", "Net-(J1-CC2)", "Net-(J1-D+-PadA6)", "Net-(J1-D--PadA7)", "/VBUS")
# (net, layer, width, points, corner)
USB_CORNER_TRACKS = [
    # D-: the loop under the body that joins B7 and A7, then out to U10 pin 1
    ("Net-(J1-D--PadA7)", "F.Cu", 0.26, [(129.025, 80.925), (127.75, 80.925), (127.75, 81.925), (129.025, 81.925)], 0.2),
    ("Net-(J1-D--PadA7)", "F.Cu", 0.26, [(129.025, 80.925), (130.6, 80.925)], 0.0),
    ("Net-(J1-D--PadA7)", "F.Cu", 0.3, [(130.6, 80.925), (132.344, 80.925), (132.45, 80.819), (132.45, 80.7125)], 0.0),
    # D+: the loop that joins A6 and B6, then out below U10 and up into pin 3
    ("Net-(J1-D+-PadA6)", "F.Cu", 0.26, [(129.025, 81.425), (130.3, 81.425), (130.3, 81.925)], 0.2),
    ("Net-(J1-D+-PadA6)", "F.Cu", 0.26, [(130.3, 81.925), (130.3, 82.425), (129.025, 82.425)], 0.2),
    ("Net-(J1-D+-PadA6)", "F.Cu", 0.26, [(129.9, 82.425), (130.5, 82.425)], 0.0),
    ("Net-(J1-D+-PadA6)", "F.Cu", 0.3, [(130.5, 82.425), (131.025, 82.95), (133.9, 82.95), (134.3, 82.55), (134.3, 80.9)], 0.0),
    # CC1 and CC2 under the body to R1 and R2
    ("Net-(J1-CC1)", "F.Cu", 0.26, [(129.025, 80.425), (127.95, 80.425), (127.6, 80.075)], 0.0),
    ("Net-(J1-CC1)", "F.Cu", 0.3, [(127.6, 80.075), (126.45, 78.925), (126.45, 75.3)], 0.0),
    ("Net-(J1-CC2)", "F.Cu", 0.26, [(129.025, 83.425), (127.6, 83.425)], 0.0),
    ("Net-(J1-CC2)", "F.Cu", 0.3, [(127.6, 83.425), (127.2, 83.425), (125.7, 81.925), (125.7, 74.1)], 0.0),
    # the two resistors' ground pads to the receptacle's shell legs
    ("GND", "F.Cu", 0.4, [(127.47, 75.3), (127.8, 75.3), (128.205, 75.705), (128.205, 77.355)], 0.0),
    ("GND", "F.Cu", 0.4, [(124.68, 74.1), (124.68, 76.0), (124.4, 76.28), (124.4, 77.0)], 0.0),
    # VBUS
    ("/VBUS", "F.Cu", 0.5, [(129.025, 79.275), (131.0, 79.275)], 0.0),
    ("/VBUS", "F.Cu", 0.3, [(131.0, 79.275), (131.4, 79.275), (131.7, 79.575), (133.4, 79.575), (133.4, 78.9)], 0.0),
    ("/VBUS", "F.Cu", 0.3, [(129.025, 84.075), (129.9, 84.075), (130.6, 84.775), (131.2, 85.4)], 0.0),
    ("/VBUS", "F.Cu", 0.5, [(131.2, 85.4), (131.7, 85.9), (132.2, 85.9)], 0.0),
    ("/VBUS", "B.Cu", 0.3, [(131.0, 79.275), (132.3, 80.575), (132.3, 82.75), (133.59, 83.4), (133.59, 84.51), (132.2, 85.9)], 0.0),
    # U10 pin 2 to its ground via
    ("GND", "F.Cu", 0.3, [(133.4, 80.7125), (133.4, 81.7), (133.3, 82.0)], 0.0),
]
USB_CORNER_VIAS = [("/VBUS", (131.0, 79.275)), ("/VBUS", (132.2, 85.9)), ("GND", (133.3, 82.0))]


def move_part(board_path, reference, x, y, rotation):
    """Moves one footprint on a saved board (tracks are not touched)."""
    job = {"path": str(board_path), "reference": reference, "x": x, "y": y, "rotation": rotation}
    code = "JOB = " + repr(json.dumps(job)) + r"""
import json
job = json.loads(JOB)
board = pcbnew.LoadBoard(job["path"])
footprint = board.FindFootprintByReference(job["reference"])
before = [pcbnew.ToMM(footprint.GetPosition().x), pcbnew.ToMM(footprint.GetPosition().y), footprint.GetOrientationDegrees()]
footprint.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(job["x"]), pcbnew.FromMM(job["y"])))
footprint.SetOrientationDegrees(job["rotation"])
pcbnew.SaveBoard(job["path"], board, True)
print(json.dumps({"reference": job["reference"], "from": before, "to": [job["x"], job["y"], job["rotation"]]}))
"""
    return json.loads(workspace.native_script(code, timeout=110).stdout.strip().splitlines()[-1])


def stage_usb_corner():
    """R1 and R2 to their new places, the old pieces of the corner's nets up, the hand tracks and vias down."""
    placement = json.loads(PLACEMENT_FILE.read_text(encoding="utf-8"))
    moved = []
    for reference, place in PART_MOVES.items():
        if tuple(placement[reference][:3]) != place:
            moved.append(move_part(P["board"], reference, *place))
            placement[reference] = list(place)
    PLACEMENT_FILE.write_text(json.dumps(placement, indent=1), encoding="utf-8")
    board = kicad.BoardFile.load(P["board"])
    state = load_state()
    removed = board.remove_tracks(list(USB_CORNER_NETS))
    removed += board.take_up(state.get("usbCorner", []))
    mark = board.mark()
    for net, at in USB_CORNER_VIAS:
        board.add_via(net, at)
    for net, layer, width, points, corner in USB_CORNER_TRACKS:
        board.add_track(net, points, layer, width=width, corner=corner)
    problems = board.check(["GND"] + list(USB_CORNER_NETS))
    laid = [piece["id"] for piece in board.laid(mark)]
    if problems:
        return {"moved": moved, "removed": removed, "problems": problems[:14], "saved": False}
    state["hand"] = [piece for piece in state["hand"] if piece not in state.get("usbCorner", [])] + laid
    state["usbCorner"] = laid
    save_state(state)
    board.save(P["board"], overwrite=True)
    return {"moved": moved, "removed": removed, "laid": len(laid), "saved": True,
            "connections": {net: board.connections([net]).get(net, {}).get("missing") for net in USB_CORNER_NETS},
            "unconnected": board.unconnected()}


# ---------------------------------------------------------------------------------------------------------------------
# Ground, finished by hand (2026-11-28, second pass). After the pours and the stitching vias, ten ground pads were
# still joined to nothing: each was shut in by its neighbours' tracks with no room for a 1.0 mm via beside it
# (docs/10_EPDC_VARIANT_STATUS.md, section 7). What this stage does:
#   Converter B's corner: the +3.3VA via beside pins 1 and 2 goes (the back-side track it sat on stays whole), pin 1
#   is fed from the via under the chip instead, the X signal leaves pin 3 by its outer end straight to its filter
#   capacitor, and pin 2 gets a track to the ground via beside C27.
#   C38's ground pad goes to converter C's ground pin 19; regulator U8's ground pin goes to C5's ground pad;
#   the +5V track above C1 moves 0.275 mm up so that a ground via fits at C1; C3 and C34 get a via each.
#   R41 moves along its own net to a place where the front pour is whole. R42 and R43 find no such place on the
#   front and go to the BACK of the board, beside the via of their net.
GROUND_MOVES = {"R41": (144.635, 77.55, "front", (144.125, 77.55)),      # reference: centre x, y, side, where pad 1 must land
                "R42": (155.166, 59.45, "back", (154.656, 59.45)),
                "R43": (128.375, 67.69, "back", (128.375, 68.2))}
GROUND_TAKE_UP = [      # (net, layer, start, end) of the segments that come off
    ("+3.3VA", "F.Cu", (164.775, 64.35), (164.775, 65.65)), ("+3.3VA", "F.Cu", (164.775, 65.65), (164.125, 66.3)),
    ("/ACC_B_X", "F.Cu", (162.3625, 64.675), (161.525, 64.675)), ("/ACC_B_X", "F.Cu", (161.525, 64.675), (161.2, 65.0)),
    ("/ACC_B_X", "F.Cu", (161.2, 65.0), (161.2, 66.625)), ("/ACC_B_X", "F.Cu", (161.2, 66.625), (163.15, 66.625)),
    ("/ACC_B_X", "F.Cu", (163.15, 66.625), (163.8, 67.275)), ("/ACC_B_X", "F.Cu", (163.8, 67.275), (166.075, 67.275)),
    ("/ACC_B_X", "F.Cu", (166.075, 67.275), (168.35, 65.0)), ("/ACC_B_X", "F.Cu", (168.35, 65.0), (168.6, 65.0)),
    ("+5V", "F.Cu", (121.225, 59.475), (121.225, 59.8)), ("+5V", "F.Cu", (121.875, 58.825), (121.225, 59.475)),
    ("+5V", "F.Cu", (124.15, 58.825), (121.875, 58.825)), ("+5V", "F.Cu", (124.35, 59.025), (124.15, 58.825)),
    ("+5V", "F.Cu", (124.35, 59.3375), (124.35, 59.025)), ("+5V", "F.Cu", (121.225, 59.8), (121.125, 59.9)),
    ("+5V", "F.Cu", (121.125, 59.9), (121.125, 60.0)),
    ("/ADC_SYNC_A", "F.Cu", (145.275, 83.525), (143.975, 83.525)), ("/ADC_SYNC_A", "F.Cu", (145.49, 83.4), (145.4, 83.4)),
    ("/ADC_SYNC_A", "F.Cu", (145.4, 83.4), (145.275, 83.525)),
    ("/ADC_SYNC_B", "F.Cu", (154.91, 61.0), (154.91, 60.89)), ("/ADC_SYNC_B", "F.Cu", (154.91, 60.89), (155.025, 60.775)),
    ("/ADC_SYNC_C", "F.Cu", (122.89, 67.4), (122.89, 67.56)), ("/ADC_SYNC_C", "F.Cu", (122.89, 67.56), (122.85, 67.6)),
    ("/ADC_SYNC_C", "F.Cu", (122.85, 67.6), (122.2, 68.25)), ("/ADC_SYNC_C", "F.Cu", (122.85, 67.6), (123.5, 68.25)),
]
GROUND_TAKE_UP_VIAS = [("+3.3VA", (164.775, 64.35))]
GROUND_TRACKS = [       # (net, layer, width, points)
    ("/ACC_B_X", "F.Cu", 0.3, [(162.3625, 64.675), (168.2, 64.675), (168.6, 65.0)]),
    ("+3.3VA", "F.Cu", 0.38, [(160.225, 66.625), (160.875, 65.975), (162.3625, 65.975)]),
    ("GND", "F.Cu", 0.3, [(162.3625, 65.325), (165.25, 65.325), (165.75, 65.65)]),
    ("GND", "F.Cu", 0.3, [(122.92, 62.0), (122.55, 62.29), (122.118, 63.057), (121.7, 63.05)]),
    ("GND", "F.Cu", 0.3, [(125.3, 59.3375), (125.3, 58.2), (126.75, 58.2), (127.35, 57.6), (127.62, 57.6)]),
    ("+5V", "F.Cu", 0.5, [(121.125, 60.0), (121.225, 59.8), (121.225, 59.2), (121.875, 58.55), (124.1, 58.55), (124.35, 58.8), (124.35, 59.3375)]),
    ("/ADC_SYNC_A", "F.Cu", 0.3, [(143.975, 77.55), (144.125, 77.55)]),
    ("/ADC_SYNC_B", "B.Cu", 0.3, [(154.05, 59.8), (154.656, 59.45)]),
    ("/ADC_SYNC_C", "B.Cu", 0.3, [(128.375, 68.2), (128.375, 68.9)]),
    ("/ADC_SYNC_C", "F.Cu", 0.3, [(122.2, 68.25), (123.5, 68.25)]),
]
GROUND_VIAS = [("GND", (123.2, 59.66)), ("GND", (123.2, 54.7)), ("GND", (110.2, 67.55))]


def place_part(board_path, reference, x, y, side, pad_one):
    """Puts a footprint at (x, y) on the front or the back, turned so that its pad 1 lands on `pad_one`."""
    job = {"path": str(board_path), "reference": reference, "x": x, "y": y, "back": side == "back", "padOne": list(pad_one)}
    code = "JOB = " + repr(json.dumps(job)) + r"""
import json, math
job = json.loads(JOB)
board = pcbnew.LoadBoard(job["path"])
footprint = board.FindFootprintByReference(job["reference"])
footprint.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(job["x"]), pcbnew.FromMM(job["y"])))
if job["back"] != (footprint.GetLayer() == pcbnew.B_Cu):
    footprint.SetLayerAndFlip(pcbnew.B_Cu if job["back"] else pcbnew.F_Cu)
    footprint.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(job["x"]), pcbnew.FromMM(job["y"])))
best = None
for degrees in (0, 90, 180, 270):
    footprint.SetOrientationDegrees(degrees)
    pad = next(pad for pad in footprint.Pads() if pad.GetNumber() == "1")
    miss = math.hypot(pcbnew.ToMM(pad.GetPosition().x) - job["padOne"][0], pcbnew.ToMM(pad.GetPosition().y) - job["padOne"][1])
    if best is None or miss < best[0]:
        best = (miss, degrees)
footprint.SetOrientationDegrees(best[1])
pads = {pad.GetNumber(): [round(pcbnew.ToMM(pad.GetPosition().x), 3), round(pcbnew.ToMM(pad.GetPosition().y), 3)] for pad in footprint.Pads()}
pcbnew.SaveBoard(job["path"], board, True)
print(json.dumps({"reference": job["reference"], "side": "back" if footprint.GetLayer() == pcbnew.B_Cu else "front",
                  "rotation": best[1], "padOneMissMm": round(best[0], 3), "pads": pads}))
"""
    return json.loads(workspace.native_script(code, timeout=110).stdout.strip().splitlines()[-1])


def stage_ground_fixes():
    """The second hand pass: parts to their new places, the pieces in the way up, the ground tracks and vias down."""
    state = load_state()
    if state.get("groundFixes"):
        return {"alreadyDone": len(state["groundFixes"])}
    placed = [place_part(P["board"], reference, x, y, side, pad_one) for reference, (x, y, side, pad_one) in GROUND_MOVES.items()]
    placement = json.loads(PLACEMENT_FILE.read_text(encoding="utf-8"))
    for entry in placed:
        x, y, side, _ = GROUND_MOVES[entry["reference"]]
        placement[entry["reference"]] = [x, y, entry["rotation"]] + (["B"] if side == "back" else [])
    PLACEMENT_FILE.write_text(json.dumps(placement, indent=1), encoding="utf-8")
    board = kicad.BoardFile.load(P["board"])
    near = lambda a, b: abs(a[0] - b[0]) < 0.003 and abs(a[1] - b[1]) < 0.003
    taken, missed = [], []
    for net, layer, start, end in GROUND_TAKE_UP:
        middle = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        found = [piece for piece in board.copper_at(middle[0], middle[1], layer) if piece["kind"] == "segment" and piece.get("net") == net
                 and ((near(piece["start"], start) and near(piece["end"], end)) or (near(piece["start"], end) and near(piece["end"], start)))]
        (taken if found else missed).append((net, start, end))
        board.take_up(found)
    for net, at in GROUND_TAKE_UP_VIAS:
        found = [piece for piece in board.copper_at(at[0], at[1]) if piece["kind"] == "via" and piece.get("net") == net]
        (taken if found else missed).append((net, at))
        board.take_up(found)
    mark = board.mark()
    for net, at in GROUND_VIAS:
        board.add_via(net, at)
    for net, layer, width, points in GROUND_TRACKS:
        board.add_track(net, points, layer, width=width)
    nets = sorted({net for net, *_ in GROUND_TRACKS} | {"GND"})
    problems = board.check(nets)
    laid = [piece["id"] for piece in board.laid(mark)]
    if problems or missed:
        return {"placed": placed, "missed": missed, "problems": problems[:14], "saved": False}
    state["hand"] = state["hand"] + laid
    state["groundFixes"] = laid
    save_state(state)
    board.save(P["board"], overwrite=True)
    return {"placed": placed, "takenUp": len(taken), "laid": len(laid), "saved": True,
            "open": {net: board.connections([net]).get(net, {}).get("missing") for net in nets if net != "GND"}}


def solid_pads(board_path, pads):
    """Pads that reach a pour through one thermal spoke only get a solid connection instead."""
    job = {"path": str(board_path), "pads": sorted(pads)}
    code = "JOB = " + repr(json.dumps(job)) + r"""
import json
job = json.loads(JOB)
board = pcbnew.LoadBoard(job["path"])
done = []
for name in job["pads"]:
    reference, number = name.split(".", 1)
    footprint = board.FindFootprintByReference(reference)
    for pad in footprint.Pads():
        if pad.GetNumber() == number:
            pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
            done.append(name)
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(job["path"], board, True)
print(json.dumps(sorted(set(done))))
"""
    return json.loads(workspace.native_script(code, timeout=200).stdout.strip().splitlines()[-1])


# One more hand piece: the USB data track out of R4 pad 1 ran 0.23 mm from R4 pad 2. Laid again 0.28 mm away.
TOUCH_UP_TAKE = [("Net-(R4-Pad1)", "F.Cu", (127.689999, 71.45), (127.689999, 71.465)), ("Net-(R4-Pad1)", "F.Cu", (127.689999, 71.465), (127.725, 71.5)),
                 ("Net-(R4-Pad1)", "F.Cu", (127.725, 71.5), (128.05, 71.825)), ("Net-(R4-Pad1)", "F.Cu", (128.05, 71.825), (128.05, 72.15)),
                 ("Net-(R4-Pad1)", "F.Cu", (128.05, 72.15), (128.7, 72.15))]
TOUCH_UP_TRACKS = [("Net-(R4-Pad1)", "F.Cu", 0.3, [(127.689999, 71.45), (127.689999, 72.0), (127.89, 72.2), (128.75, 72.2)])]


def stage_touch_up():
    state = load_state()
    if state.get("touchUp"):
        return {"alreadyDone": True}
    board = kicad.BoardFile.load(P["board"])
    near = lambda a, b: abs(a[0] - b[0]) < 0.003 and abs(a[1] - b[1]) < 0.003
    missed = []
    for net, layer, start, end in TOUCH_UP_TAKE:
        middle = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        found = [piece for piece in board.copper_at(middle[0], middle[1], layer) if piece["kind"] == "segment" and piece.get("net") == net
                 and ((near(piece["start"], start) and near(piece["end"], end)) or (near(piece["start"], end) and near(piece["end"], start)))]
        if not found:
            missed.append((start, end))
        board.take_up(found)
    mark = board.mark()
    for net, layer, width, points in TOUCH_UP_TRACKS:
        board.add_track(net, points, layer, width=width)
    problems = board.check(["Net-(R4-Pad1)"])
    if problems or missed:
        return {"missed": missed, "problems": problems[:6], "saved": False}
    state["touchUp"] = [piece["id"] for piece in board.laid(mark)]
    state["hand"] = state["hand"] + state["touchUp"]
    save_state(state)
    board.save(P["board"], overwrite=True)
    return {"saved": True, "open": board.connections(["Net-(R4-Pad1)"]).get("Net-(R4-Pad1)", {}).get("missing"), "smallest": board.smallest()[:3]}


# Function labels on the front, placed by hand from a drawing of the board: [text, x, y, height, degrees]. Each stands beside the
# part it names (a search that placed them automatically put some beside the wrong test pad: error log E-52).
SILK_LABELS = [
    ["5V", 136.2, 87.45, 1.0, 0], ["3V3", 118.7, 55.3, 1.0, 0], ["3VA", 154.1, 78.6, 1.0, 0],
    ["GND", 105.2, 68.3, 1.0, 0], ["GND", 172.6, 60.1, 1.0, 0],
    ["SCK", 144.2, 76.3, 1.0, 0], ["MOSI", 149.0, 74.55, 1.0, 0], ["MISO", 152.6, 74.4, 1.0, 0],
    ["CLK", 144.2, 78.8, 1.0, 0], ["DRDY", 143.8, 81.2, 1.0, 0],
    ["PWR", 128.6, 90.25, 1.0, 0], ["STAT", 163.75, 57.985, 0.85, 0], ["ACT", 164.25, 55.1, 1.0, 0],
    ["RST", 152.0, 60.9, 1.0, 0], ["BOOT", 155.2, 69.6, 1.0, 0], ["USB-C", 132.485, 82.675, 1.0, 0],
    ["A", 145.4, 96.5, 1.8, 0], ["B", 169.95, 59.6, 1.8, 0], ["C", 107.8, 68.9, 1.8, 0],
]
BACK_TEXT = [
    [138.9, 61.6, "SHM CAPSTONE - BRIDGE FREQUENCY NODE", 1.5],
    [138.9, 64.2, "CLAUDE BUILD   EPDC 2-LAYER   REV 1", 1.2],
    [141.9, 70.0, "3x ADXL335 + 3x ADS131M04 + ESP32-S3-WROOM-1", 1.0],
    [141.9, 71.8, "FRONT VIEW: SENSOR C LEFT, B RIGHT, A BOTTOM", 1.0],
    [141.9, 73.5, "USB-C 5 V ONLY    +Z = OUT OF THE FRONT FACE", 1.0],
    [138.9, 76.4, "R42, R43 ARE ON THIS SIDE", 1.0],
]
TITLE = {"title": "SHM capstone node - Claude Build (EPDC, 2 layers)", "revision": "1", "date": "2026-11-28",
         "company": "SHM-Capstone", "comment": "3x ADXL335 + 3x ADS131M04 + ESP32-S3-WROOM-1-N16R8"}


def stage_silk():
    """Function labels, reference texts beside their parts where there is room, the text on the back, the title block, and on the
    back each accelerometer's letter and axis arrows. Can be run again: it takes the earlier texts off first."""
    removed = clear_silk_texts(P["board"])
    done = json.loads(finish_silk(P["board"], labels=SILK_LABELS, back_text=BACK_TEXT, title=TITLE))
    marks = add_marks(P["board"])
    return {"removedFirst": removed, "silk": done, "marks": marks}


def stage_drc(name="drc"):
    report_path = P["folder"] / "reports" / f"{name}.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    data, kinds = run_drc(P["board"], report_path)
    errors = [violation for violation in data.get("violations", []) if violation["severity"] == "error" and not violation.get("excluded")]
    return {"unconnected": len(data.get("unconnected_items", [])), "errors": len(errors), "byKind": kinds,
            "firstErrors": [{"type": violation["type"], "what": violation["description"],
                             "items": [item["description"] for item in violation.get("items", [])],
                             "at": [violation["items"][0].get("pos") if violation.get("items") else None]} for violation in errors[:14]],
            "firstUnconnected": [[item["description"] for item in entry.get("items", [])] for entry in data.get("unconnected_items", [])[:10]]}
