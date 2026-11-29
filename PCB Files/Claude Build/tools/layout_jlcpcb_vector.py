# Layout of the JLCPCB variant: four copper layers, the outline of "GPT Build - PCB".
# Runs inside Vector's kicad_script tool (file mode) after vector_board_helpers.py and vector_router.py have been
# exec()'d with PROJECT_DIR set. Each stage reads the board file, works on it and saves it, so a stage can be run
# again on its own:  stage_build() -> stage_fanout() -> stage_signals() -> stage_rails() -> stage_planes() ->
# stage_stitch() -> stage_zones() -> stage_drc()
#
# Layers:  F.Cu   parts, most signals
#          In1.Cu ground plane, no tracks
#          In2.Cu +3.3VA plane (the analogue supply); a signal only where nothing else is left
#          B.Cu   signals, ground pour

import json
import math
import time

VARIANT = "JLCPCB"
P = variant_paths(VARIANT)
UNROUTED = P["drafts"] / "unrouted.kicad_pcb"
STATE_FILE = P["drafts"] / "routing-state.json"
PLACEMENT_FILE = P["drafts"] / "placement-table.json"

# The USB-C receptacle has each data line on two pads, interleaved (B7 D-, A6 D+, A7 D-, B6 D+). They are joined on
# the front with no via: D- by a loop past the outer end of A6, D+ by a loop past the inner end of A7. Laid by hand
# first and never taken up. The receptacle's ground pads go straight to its shell pads, which sit in the plane.
HAND_TRACKS = [
    ("Net-(J1-D--PadA7)", "F.Cu", 0.2, [(129.025, 80.925), (127.75, 80.925), (127.75, 81.925), (129.025, 81.925)]),
    ("Net-(J1-D--PadA7)", "F.Cu", 0.2, [(129.025, 80.925), (132.45, 80.925), (132.45, 80.7125)]),
    ("Net-(J1-D+-PadA6)", "F.Cu", 0.2, [(129.025, 81.425), (130.3, 81.425), (130.3, 81.925)]),
    ("Net-(J1-D+-PadA6)", "F.Cu", 0.2, [(130.3, 81.925), (130.3, 82.425), (129.025, 82.425)]),
    ("Net-(J1-D+-PadA6)", "F.Cu", 0.2, [(130.3, 81.925), (134.35, 81.925), (134.35, 80.7125)]),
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
RAILS = ["/5V_FILT", "/VBUS", "+3.3V", "+5V"]
PLANES = ("GND", "+3.3VA")
# Vias inside the large ground pads (the module's and the three accelerometers' exposed pads).
PAD_VIAS = {
    "U1.41": [(0.0, 0.0), (-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2)],
    "U2.17": [(0.0, 0.0)],
    "U3.17": [(0.0, 0.0)],
    "U4.17": [(0.0, 0.0)],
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
    built = build_board(placement, P["board"], VARIANT, parts, nets, copper_layers=4)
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
    """The ground plane and the three pours. Run once, after everything else is laid."""
    out = [add_zones(P["board"], "GND", ["In1.Cu"], clearance=0.2, min_width=0.2, connection="thermal", name="GND plane").strip()]
    out.append(add_zones(P["board"], "GND", ["F.Cu"], clearance=0.25, min_width=0.25, connection="none", name="GND pour").strip())
    out.append(add_zones(P["board"], "GND", ["B.Cu"], clearance=0.25, min_width=0.25, connection="none", name="GND pour").strip())
    out.append(add_zones(P["board"], "+3.3VA", ["In2.Cu"], clearance=0.2, min_width=0.2, connection="thermal", name="+3.3VA plane").strip())
    out.append(fill_zones(P["board"]).strip())
    return out


# Function texts on the front: [text, x, y, height, angle]. Passive parts carry no reference on the silkscreen (the
# board is too dense for legible ones); the assembly drawing has every reference.
SILK_LABELS = [
    ["5V", 136.2, 87.45, 1.0, 0], ["3V3", 118.7, 55.3, 1.0, 0],
    ["GND", 105.2, 68.3, 1.0, 0], ["GND", 172.6, 60.1, 1.0, 0],
    ["SCK", 144.2, 76.3, 1.0, 0], ["MOSI", 149.0, 74.55, 1.0, 0], ["MISO", 152.6, 74.4, 1.0, 0],
    ["CLK", 144.2, 78.8, 1.0, 0], ["SYNC", 143.8, 81.2, 1.0, 0],   # TP10 is /ADC_SYNC on this board; it read "DRDY" until 2026-11-28 (error log E-63)
    ["PWR", 128.6, 90.25, 1.0, 0], ["STAT", 154.9, 55.2, 1.0, 0], ["ACT", 154.5, 59.15, 1.0, 0],
    ["RST", 124.0, 65.3, 1.0, 0], ["BOOT", 155.2, 69.6, 1.0, 0],
    ["A", 145.4, 96.5, 1.8, 0], ["B", 169.95, 59.6, 1.8, 0], ["C", 107.8, 68.9, 1.8, 0],
]
BACK_TEXT = [
    [138.9, 61.6, "SHM CAPSTONE - BRIDGE FREQUENCY NODE", 1.5],
    [138.9, 64.2, "CLAUDE BUILD   JLCPCB 4-LAYER   REV 1", 1.2],
    [138.9, 66.4, "3x ADXL335 + 3x ADS131M04 + ESP32-S3-WROOM-1", 1.0],
    [138.9, 68.4, "FRONT VIEW: SENSOR C LEFT, B RIGHT, A BOTTOM", 1.0],
    [138.9, 70.4, "USB-C 5 V ONLY", 1.0],
    [138.9, 72.6, "JLCJLCJLCJLC", 1.0],
]
TITLE = {"title": "SHM capstone node - Claude Build (JLCPCB, 4 layers)", "revision": "1", "date": "2026-11-27",
         "company": "SHM-Capstone", "comment": "3x ADXL335 + 3x ADS131M04 + ESP32-S3-WROOM-1-N16R8"}


def stage_silk():
    """Reference texts beside their parts where there is room, function labels, the text on the back, the title block."""
    return json.loads(finish_silk(P["board"], labels=SILK_LABELS, back_text=BACK_TEXT, title=TITLE))


# Added on 2026-11-28 as one group ("SHM silkscreen marks") on top of stage_silk's texts. "3VA" used to be in
# SILK_LABELS at 0.8 mm height, which is under JLCPCB's 1.0 mm (error log E-53): it now stands above its test pad at
# 1.0 mm. "USB-C" names the receptacle. On the back each accelerometer gets its letter and two arrows along its +X
# and +Y sensitive axes (add_marks works them out from the pads), and one line that says what the arrows are.
# This is a record of what is on the board, read back from the board file. The board itself was changed through a
# checked draft (JLCPCB/vector-drafts/silk-update.kicad_pcb) and published into the open PCB editor; stage_marks()
# has not been run from this file since.
MARK_FRONT = [["USB-C", 129.235, 74.925, 1.0, 0], ["3VA", 154.1, 78.6, 1.0, 0]]
MARK_BACK = [[141.9, 59.3, "+X +Y: ARROWS AT EACH SENSOR   +Z: OUT OF FRONT FACE", 1.0]]


def stage_marks():
    """The two front labels added after stage_silk, the axis line on the back, and each sensor's letter and arrows."""
    return add_marks(P["board"], front_texts=MARK_FRONT, back_lines=MARK_BACK)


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
