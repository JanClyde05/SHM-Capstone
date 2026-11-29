# Schematic generator for "Claude Build" (SHM node: ESP32-S3 + 3x ADXL335 + 3x ADS131M04).
#
# This file runs INSIDE Vector's kicad_script tool (file mode). It relies on the names that tool
# provides (kicad, workspace, text) and is not a standalone program. It never writes the open
# schematic: it builds from an empty base copy and saves a new numbered draft, which is then
# published with kicad_publish. Lengths are millimetres, Y runs down the sheet.
#
# Before exec(): set PROJECT_DIR (str) to ...\PCB Files\Claude Build and VARIANT to
#   "JLCPCB"  revision C: one SPI bus shared by the three converters (four-layer board), or
#   "EPDC"    revision D: one SPI port per converter, from the module pads that face it (two-layer board).
# Optional: STAGE ("sensors" or "all").

from copy import deepcopy
from pathlib import Path
from uuid import uuid4
import json

variant = globals().get("VARIANT", "JLCPCB")
if variant not in ("JLCPCB", "EPDC"):
    raise ValueError("VARIANT must be 'JLCPCB' or 'EPDC'")
build_root = Path(PROJECT_DIR)
name = f"Claude Build {variant}"
stage = globals().get("STAGE", "all")

folder = build_root / variant
sch_path = folder / f"{name}.kicad_sch"
drafts = folder / "vector-drafts"
drafts.mkdir(parents=True, exist_ok=True)
base_path = build_root / "tools" / "base-empty.kicad_sch"
if not base_path.exists():
    raise FileNotFoundError("base-empty.kicad_sch is missing: it is the untouched empty schematic this build starts from")

sch = kicad.Schematic.load(base_path)


def library(file_name):
    found = [path for path in workspace.libraries("symbols", file_name) if Path(path).name == file_name]
    if not found:
        raise RuntimeError(file_name + " is not among the installed symbol libraries")
    return found[0]


LIB = {
    "device": library("Device.kicad_sym"),
    "power": library("power.kicad_sym"),
    "adc": library("Analog_ADC.kicad_sym"),
    "rf": library("RF_Module.kicad_sym"),
    "connector": library("Connector.kicad_sym"),
    "generic": library("Connector_Generic.kicad_sym"),
    "protection": library("Power_Protection.kicad_sym"),
    "regulator": library("Regulator_Linear.kicad_sym"),
    "switch": library("Switch.kicad_sym"),
    "mechanical": library("Mechanical.kicad_sym"),
    "project": str(build_root / "libs" / "SHM_Claude.kicad_sym"),
}

RAIL_DIGITAL = "+3.3V"
RAIL_ANALOG = "+3.3VA"
RAIL_USB = "+5V"
FLAT = globals().get("FLAT_ANGLE", 90)   # field angle that reads left-to-right on a symbol turned 90 degrees

# ---------------------------------------------------------------------------------------------
# Part classes: value text, footprint, manufacturer and part number.
# LCSC numbers are only given where a distributor listing was found during research.
# ---------------------------------------------------------------------------------------------
R0402 = "Resistor_SMD:R_0402_1005Metric"
R0805 = "Resistor_SMD:R_0805_2012Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
HAVE_0805_KIT = "on hand: 0805 1% resistor kit (check the value is in it)"
HAVE = "on hand"
BUY = "to buy"

# class: (value, footprint, manufacturer, part number of an equivalent, LCSC, rating, stock)
PART = {
    "R_10R": ("10R", R0805, "Yageo", "RC0805FR-0710RL", "", "1% 0.125W", HAVE_0805_KIT),
    "R_100R": ("100R", R0805, "Yageo", "RC0805FR-07100RL", "", "1% 0.125W", HAVE_0805_KIT),
    "R_1k": ("1k", R0805, "Yageo", "RC0805FR-071KL", "", "1% 0.125W", HAVE_0805_KIT),
    "R_5k1": ("5k1", R0402, "Yageo", "RC0402FR-075K1L", "", "1% 1/16W", BUY),
    "R_10k": ("10k", R0805, "Yageo", "RC0805FR-0710KL", "", "1% 0.125W", HAVE_0805_KIT),
    "R_33R": ("33R", R0402, "Yageo", "RC0402FR-0733RL", "", "1% 1/16W", HAVE + ": 0402 33R 1% (100 pcs)"),
    "R_4k3": ("4k3", R0402, "Yageo", "RC0402FR-074K3L", "", "1% 1/16W", HAVE + ": 0402 4.3k 1% (100 pcs)"),
    "R_330k": ("330k", R0402, "Yageo", "RC0402FR-07330KL", "", "1% 1/16W", HAVE + ": 0402 330k 1% (100 pcs)"),
    "C_100n": ("100nF", C0402, "Murata", "GRM155R71C104KA88D", "", "X7R 16V 10%", HAVE + ": 0402 100nF (100 pcs)"),
    "C_1u": ("1uF", C0402, "Murata", "GRM155R61A105KE15D", "", "X5R 10V 10%", HAVE + ": 0402 1uF (100 pcs)"),
    "C_220n": ("220nF", C0402, "Murata", "GRM155R61A224KE19D", "", "X5R 10V 10%", BUY),
    "C_100n_C0G": ("100nF C0G", C0805, "Murata", "GRM21B5C1H104JA01L", "", "C0G/NP0 50V 5% - do not substitute X7R", BUY),
    "C_4u7": ("4.7uF", C0603, "Murata", "GRM188R61C475KAAJD", "", "X5R 16V 10%", HAVE + ": 0603 4.7uF 16V X5R (10 pcs)"),
    "C_10u": ("10uF", C0603, "Murata", "GRM188R61C106KAALD", "", "X5R 16V 10%", HAVE + ": 0603 10uF 16V X5R (10 pcs)"),
    "C_47u": ("47uF", C0805, "Murata", "GRM21BR61A476ME15L", "", "X5R 10V 20%", HAVE + ": 0805 47uF 10V X5R (10 pcs)"),
}


def field(reference, field_name, value=None):
    for item in sch.find("symbol"):
        fields = {prop[1]: prop for prop in kicad.children(item, "property")}
        if "Reference" in fields and fields["Reference"][2] == reference:
            if value is not None and field_name not in fields:
                fields[field_name] = deepcopy(fields["Footprint"])
                fields[field_name][1] = field_name
                item.insert(item.index(fields["Footprint"]) + 1, fields[field_name])
            if value is not None:
                fields[field_name][2] = value
            return fields[field_name][2] if field_name in fields else ""
    raise KeyError(reference)


def point(x, y):
    return (round(x, 4), round(y, 4))


def symbol_node(reference):
    for item in sch.find("symbol"):
        for prop in kicad.children(item, "property"):
            if prop[1] == "Reference" and prop[2] == reference:
                return item
    raise KeyError(reference)


def place_text(reference, field_name, position=None, justify=None, angle=0, hide=False):
    """Where a symbol's Reference or Value is written on the sheet, or hide it."""
    for prop in kicad.children(symbol_node(reference), "property"):
        if prop[1] != field_name:
            continue
        if position is not None:
            location = kicad.child(prop, "at")
            location[1], location[2], location[3] = round(position[0], 4), round(position[1], 4), angle
        effects = kicad.child(prop, "effects")
        for entry in list(kicad.children(effects, "justify")):
            effects.remove(entry)
        if justify:
            effects.append(kicad.node("justify", justify))
        for entry in list(kicad.children(prop, "hide")):
            prop.remove(entry)
        if hide:
            prop.append(kicad.node("hide", "yes"))
        return
    raise KeyError(field_name)


def texts(reference, ref_at, value_at, justify=None, angle=0):
    place_text(reference, "Reference", ref_at, justify, angle)
    place_text(reference, "Value", value_at, justify, angle)


def source(reference, manufacturer, part_number, lcsc="", stock=None):
    field(reference, "Manufacturer", manufacturer)
    field(reference, "MPN", part_number)
    if lcsc:
        field(reference, "LCSC", lcsc)
    if stock:
        field(reference, "Stock", stock)


def pin(reference, number):
    return next(entry for entry in sch.pins(reference) if entry["number"] == str(number))


def at(reference, number):
    return point(*pin(reference, number)["at"])


def wire(*points):
    points = [point(*entry) for entry in points]
    for start, end in zip(points, points[1:]):
        if start != end:
            sch.wire(start, end)
    return points[-1]


def dot(x, y):
    sch.junction(point(x, y))


def label(net, x, y, rotation=0):
    sch.label(net, point(x, y), rotation=rotation)


power_count = {"#PWR": 0, "#FLG": 0}


def supply(symbol, x, y, rotation=0):
    prefix = "#FLG" if symbol == "PWR_FLAG" else "#PWR"
    power_count[prefix] += 1
    reference = f"{prefix}{power_count[prefix]:03d}"
    sch.add_symbol(LIB["power"], symbol, reference, at=point(x, y), rotation=rotation, value=symbol)
    place_text(reference, "Reference", hide=True)
    if symbol in ("GND", "PWR_FLAG"):
        place_text(reference, "Value", hide=True)
    else:
        place_text(reference, "Value", (x, y - 3.81))
    return reference


def no_connect(x, y):
    sch.tree.append(kicad.node("no_connect", kicad.node("at", round(x, 4), round(y, 4)), kicad.node("uuid", str(uuid4()))))


def note(content, x, y, size=1.27):
    sch.tree.append(
        kicad.node(
            "text",
            content,
            kicad.node("exclude_from_sim", "no"),
            kicad.node("at", round(x, 4), round(y, 4), 0),
            kicad.node("effects", kicad.node("font", kicad.node("size", size, size)), kicad.node("justify", "left", "bottom")),
            kicad.node("uuid", str(uuid4())),
        )
    )


def frame(x1, y1, x2, y2):
    sch.tree.append(
        kicad.node(
            "rectangle",
            kicad.node("start", round(x1, 4), round(y1, 4)),
            kicad.node("end", round(x2, 4), round(y2, 4)),
            kicad.node("stroke", kicad.node("width", 0.2), kicad.node("type", "dash")),
            kicad.node("fill", kicad.node("type", "none")),
            kicad.node("uuid", str(uuid4())),
        )
    )


def vertical(part_class, reference, x, y_top, library_name="device", symbol="C", side="right"):
    """A two-pin part standing upright with its upper pin at (x, y_top). Returns (top, bottom)."""
    value, footprint, manufacturer, part_number, lcsc, rating, stock = PART[part_class]
    sch.add_symbol(LIB[library_name], symbol, reference, at=point(x, y_top + 3.81), value=value, footprint=footprint)
    source(reference, manufacturer, part_number, lcsc)
    field(reference, "Rating", rating)
    field(reference, "Stock", stock)
    offset = 2.54 if side == "right" else -2.54
    texts(reference, (x + offset, y_top + 2.54), (x + offset, y_top + 5.08), "left" if side == "right" else "right")
    ends = sorted((point(*entry["at"]) for entry in sch.pins(reference)), key=lambda entry: entry[1])
    return ends[0], ends[1]


def horizontal(part_class, reference, x_left, y, library_name="device", symbol="R"):
    """A two-pin part lying flat with its left pin at (x_left, y). Returns (left, right)."""
    value, footprint, manufacturer, part_number, lcsc, rating, stock = PART[part_class]
    sch.add_symbol(LIB[library_name], symbol, reference, at=point(x_left + 3.81, y), rotation=90, value=value, footprint=footprint)
    source(reference, manufacturer, part_number, lcsc)
    field(reference, "Rating", rating)
    field(reference, "Stock", stock)
    texts(reference, (x_left + 3.81, y - 2.54), (x_left + 3.81, y + 2.54), angle=FLAT)
    ends = sorted((point(*entry["at"]) for entry in sch.pins(reference)), key=lambda entry: entry[0])
    return ends[0], ends[1]


def test_point(reference, net_note, x, y, large=False):
    footprint = "TestPoint:TestPoint_Pad_D1.5mm" if large else "TestPoint:TestPoint_Pad_D1.0mm"
    sch.add_symbol(LIB["connector"], "TestPoint", reference, at=point(x, y), value=net_note, footprint=footprint)
    place_text(reference, "Reference", (x + 1.524, y - 3.302), "left")
    place_text(reference, "Value", (x + 1.524, y - 5.08), "left", hide=True)
    return at(reference, 1)


# ---------------------------------------------------------------------------------------------
# Sheet
# ---------------------------------------------------------------------------------------------
kicad.child(sch.tree, "paper")[1] = "A3"
paper_index = sch.tree.index(kicad.child(sch.tree, "paper"))
sch.tree.insert(
    paper_index + 1,
    kicad.node(
        "title_block",
        kicad.node("title", "SHM Frequency Acquisition Node - 3x ADXL335"),
        kicad.node("date", "2026-11-27"),
        kicad.node("rev", "C" if variant == "JLCPCB" else "D"),
        kicad.node("comment", 1, "ESP32-S3-WROOM-1-N16R8, native USB-C power and programming"),
        kicad.node("comment", 2, "3x ADXL335, one 24-bit ADS131M04 each, common clock and sync"),
        kicad.node("comment", 3, "Claude Build JLCPCB - rev C: one SPI bus shared by the three converters" if variant == "JLCPCB"
                   else "Claude Build EPDC - rev D: one SPI port per converter, for a two-layer board"),
    ),
)


# ---------------------------------------------------------------------------------------------
# One sensing channel: ADXL335 -> 50 Hz filters -> ADS131M04 (pseudo-differential about VS/2)
# ---------------------------------------------------------------------------------------------
def sensor_block(ox, oy, letter, index):
    accel = f"U{index + 1}"          # U2, U3, U4
    adc = f"U{index + 4}"            # U5, U6, U7
    base = (index) * 10              # R11.., C11.., TP11.. for sensor A (index 1)
    resistor = lambda n: f"R{base + n}"
    capacitor = lambda n: f"C{base + n}"
    probe = lambda n: f"TP{base + n}"
    X = lambda value: ox + value
    Y = lambda value: oy + value

    frame(X(-1.27), Y(12.7), X(127.0), Y(107.95))
    note(f"SENSOR {letter}  /  ADXL335 XYZ  ->  50 Hz filters  ->  ADS131M04 24-bit ADC", X(1.27), Y(17.78), 2.0)

    # --- accelerometer -------------------------------------------------------------------
    ax, ay = X(35.56), Y(68.58)
    sch.add_symbol(LIB["project"], "ADXL335", accel, at=point(ax, ay), value="ADXL335BCPZ",
                   footprint="Package_CSP:Analog_LFCSP-16-1EP_4x4mm_P0.65mm_EP2.35x2.35mm")
    source(accel, "Analog Devices", "ADXL335BCPZ-RL7", "C34439", BUY)
    texts(accel, (ax, ay - 10.16), (ax, ay - 7.62))
    for entry in sch.pins(accel):
        if entry["name"] == "NC":
            no_connect(*entry["at"])
    vs, com, pad, st = at(accel, 14), at(accel, 3), at(accel, 17), at(accel, 2)
    xout, yout, zout = at(accel, 12), at(accel, 10), at(accel, 8)

    # --- filtered sensor supply VS_x: +3.3VA -> 100R -> 1uF + 100nF -----------------------
    # 100 ohm is the largest series resistor the ADXL335 datasheet suggests (page 11): it keeps the
    # 8 MHz ADC clock and other noise near harmonics of the sensor's 50 kHz clock out of VS.
    rail = Y(27.94)
    supply(RAIL_ANALOG, X(10.16), rail)
    left, right = horizontal("R_100R", resistor(1), X(13.97), rail)
    wire((X(10.16), rail), left)
    top, bottom = vertical("C_1u", capacitor(1), X(27.94), rail)
    supply("GND", *bottom)
    wire(right, top, (vs[0], rail))
    label(f"VS_{letter}", right[0], rail)
    wire(vs, (vs[0], rail))
    dot(top[0], rail)
    dot(vs[0], rail)
    top, bottom = vertical("C_100n", capacitor(2), X(43.18), rail)
    supply("GND", *bottom)
    wire((vs[0], rail), top, (X(49.53), rail))
    dot(top[0], rail)
    supply("PWR_FLAG", X(49.53), rail)
    dot(X(49.53), rail)

    # --- mid-supply reference VMID_x = VS_x / 2 -------------------------------------------
    divider_x = X(58.42)
    supply(RAIL_ANALOG, divider_x, rail)
    top, middle = vertical("R_1k", resistor(2), divider_x, rail, symbol="R", side="left")
    middle_again, bottom = vertical("R_1k", resistor(3), divider_x, middle[1], symbol="R", side="left")
    supply("GND", *bottom)
    # 4.7 uF: the reference then follows a supply change about as slowly as the filtered sensor output
    # does (500 ohm x 4.7 uF against 29 kohm x 100 nF), so slow supply noise cancels in the ADC reading.
    top, bottom = vertical("C_4u7", capacitor(6), X(66.04), middle[1])
    supply("GND", *bottom)
    bus_x = X(76.2)
    wire(middle, top, (bus_x, middle[1]))
    label(f"VMID_{letter}", top[0], middle[1])
    dot(*middle)
    dot(*top)

    # --- converter -----------------------------------------------------------------------
    dx, dy = X(96.52), Y(73.66)
    sch.add_symbol(LIB["adc"], "ADS131M04xPW", adc, at=point(dx, dy), value="ADS131M04IPWR",
                   footprint="SHM_Claude:TSSOP-20_4.4x6.5mm_P0.65mm_Pad0.38")
    source(adc, "Texas Instruments", "ADS131M04IPWR", "C2862562", BUY)
    texts(adc, (dx + 7.62, dy - 10.16), (dx + 3.81, dy + 2.54))

    # VMID bus down the left of the converter to the three negative inputs
    negative = [at(adc, 4), at(adc, 5), at(adc, 8)]
    wire((bus_x, middle[1]), (bus_x, negative[0][1]), (bus_x, negative[1][1]), (bus_x, negative[2][1]), negative[2])
    wire((bus_x, negative[0][1]), negative[0])
    wire((bus_x, negative[1][1]), negative[1])
    dot(bus_x, negative[0][1])
    dot(bus_x, negative[1][1])

    # X, Y, Z: test pad above the line, band-limiting capacitor below it, then the positive input
    positive = [at(adc, 3), at(adc, 6), at(adc, 7)]
    jog = [X(68.58), None, X(71.12)]
    for axis, output, target, turn, cap_number, probe_number in zip("XYZ", (xout, yout, zout), positive, jog, (3, 4, 5), (1, 2, 3)):
        line = output[1]
        top, bottom = vertical("C_100n_C0G", capacitor(cap_number), X(60.96), line, side="left")
        supply("GND", *bottom)
        wire(output, top, (X(62.23), line))
        label(f"ACC_{letter}_{axis}", X(62.23), line)
        if turn is None:
            wire((X(62.23), line), target)
        else:
            wire((X(62.23), line), (turn, line), (turn, target[1]), target)

    # unused fourth channel: both inputs to analog ground (datasheet 9.1.1)
    spare_p, spare_n = at(adc, 10), at(adc, 9)
    wire(spare_p, (X(78.74), spare_p[1]), (X(78.74), spare_n[1]), (X(78.74), Y(88.9)))
    wire(spare_n, (X(78.74), spare_n[1]))
    dot(X(78.74), spare_n[1])
    supply("GND", X(78.74), Y(88.9))

    # converter supplies: AVDD from the analog rail, DVDD from the digital rail, CAP = internal 1.8 V
    avdd, dvdd = at(adc, 1), at(adc, 20)
    top, bottom = vertical("C_1u", capacitor(7), X(86.36), Y(45.72))
    supply("GND", *bottom)
    supply(RAIL_ANALOG, *top)
    wire(avdd, (avdd[0], Y(45.72)), top)
    top, bottom = vertical("C_1u", capacitor(8), X(106.68), Y(45.72))
    supply("GND", *bottom)
    supply(RAIL_ANALOG, *top)
    wire(dvdd, (dvdd[0], Y(45.72)), top)
    cap_pin = at(adc, 18)
    top, bottom = vertical("C_220n", capacitor(9), X(116.84), cap_pin[1])
    supply("GND", *bottom)
    wire(cap_pin, top)

    agnd, dgnd = at(adc, 2), at(adc, 19)
    wire(agnd, (agnd[0], Y(93.98)))
    wire(dgnd, (dgnd[0], Y(93.98)), (agnd[0], Y(93.98)))
    supply("GND", agnd[0], Y(93.98))

    # accelerometer ground, soldered exposed pad, self-test drive
    wire(com, (com[0], Y(93.98)))
    wire(pad, (pad[0], Y(93.98)), (com[0], Y(93.98)))
    supply("GND", com[0], Y(93.98))
    left, right = horizontal("R_4k3", resistor(4), X(11.43), st[1])
    wire(right, st)
    wire(left, (X(1.27), st[1]))
    label(f"ACC_ST_{letter}", X(1.27), st[1])

    # digital side: nets that leave the block
    # one data-ready line is enough: the three converters are synchronised (datasheet 9.1.4); B and C leave DRDY open
    if variant == "EPDC":
        digital = [(17, f"ADC_CLK_{letter}"), (14, f"ADC_SCLK_{letter}"), (15, f"ADC_MISO_{letter}"),
                   (16, f"ADC_MOSI_{letter}"), (12, f"ADC_CS_{letter}"), (11, f"ADC_SYNC_{letter}")]
    else:
        digital = [(17, "ADC_CLK"), (14, "ADC_SCLK"), (15, "ADC_MISO"), (16, "ADC_MOSI"), (12, f"ADC_CS_{letter}"), (11, "ADC_SYNC")]
    if letter == "A":
        digital.append((13, "ADC_DRDY"))
    else:
        no_connect(*at(adc, 13))
    for number, net in digital:
        start = at(adc, number)
        end = wire(start, (start[0] + 2.54, start[1]))
        label(net, *end)

    note("CX = CY = CZ = 100 nF C0G: f(-3 dB) = 1 / (2 pi x 32 kOhm x C) = 50 Hz (ADXL335 datasheet, table 4).", X(1.27), Y(100.33))
    note(f"ADC reads X, Y, Z against VMID_{letter} (= +3.3VA / 2): gain 1, +/-1.2 V. AVDD and DVDD from +3.3VA.", X(1.27), Y(103.505))
    note(f"AIN3 spare, grounded. Exposed pad soldered to GND. Probe X, Y, Z on {capacitor(3)}, {capacitor(4)}, {capacitor(5)}.", X(1.27), Y(106.68))


sensor_block(12.7, 0.0, "A", 1)
sensor_block(142.24, 0.0, "B", 2)
sensor_block(271.78, 0.0, "C", 3)


# ---------------------------------------------------------------------------------------------
# USB-C input, protection and the two 3.3 V supplies
# ---------------------------------------------------------------------------------------------
def power_block():
    frame(11.43, 118.11, 153.67, 222.25)
    note("USB-C 5 V INPUT  /  ESD  /  +3.3V DIGITAL  /  +3.3VA LOW-NOISE ANALOG", 13.97, 123.19, 2.0)

    sch.add_symbol(LIB["connector"], "USB_C_Receptacle_USB2.0_14P", "J1", at=point(33.02, 170.18), value="USB-C 16P",
                   footprint="SHM_Claude:USB_C_Receptacle_16P_USB2_14Pad_Slot1.0mm")
    source("J1", "GCT", "USB4105-GF-A", "", HAVE + ": Type-C 16P horizontal (20 pcs) - check it against the footprint")
    texts("J1", (22.86, 148.59), (22.86, 151.13), "left")
    vbus = at("J1", "A4")
    cc1, cc2 = at("J1", "A5"), at("J1", "B5")
    dm_a, dm_b, dp_a, dp_b = at("J1", "A7"), at("J1", "B7"), at("J1", "A6"), at("J1", "B6")
    ground, shield = at("J1", "A1"), at("J1", "SH")

    rail = 147.32

    # ESD array, data lines through its paired pins
    sch.add_symbol(LIB["protection"], "USBLC6-2SC6", "U10", at=point(78.74, 170.18), value="USBLC6-2SC6",
                   footprint="Package_TO_SOT_SMD:SOT-23-6")
    source("U10", "STMicroelectronics", "USBLC6-2SC6", "C7519", HAVE + ": USBLC6-2SC6 (20 pcs)")
    texts("U10", (76.2, 177.8), (76.2, 180.34), "right")
    wire(dm_a, (50.8, dm_a[1]), (50.8, dm_b[1]))
    wire(dm_b, (50.8, dm_b[1]), at("U10", 1))
    dot(50.8, dm_b[1])
    wire(dp_a, (50.8, dp_a[1]), (50.8, dp_b[1]))
    wire(dp_b, (50.8, dp_b[1]), (68.58, dp_b[1]), (68.58, at("U10", 3)[1]), at("U10", 3))
    dot(50.8, dp_b[1])
    supply("GND", *at("U10", 2))

    # VBUS -> polyfuse -> +5V
    esd_supply = at("U10", 5)
    sch.add_symbol(LIB["device"], "Polyfuse", "F1", at=point(91.44, rail), rotation=90, value="0.75A hold PTC",
                   footprint="Fuse:Fuse_1206_3216Metric")
    source("F1", "Littelfuse", "1206L075/16WR", "C371166", BUY)
    field("F1", "Rating", "0.75 A hold, 1.5 A trip, 16 V")
    texts("F1", (91.44, rail - 3.81), (91.44, rail + 3.81), angle=FLAT)
    fuse = sorted((point(*entry["at"]) for entry in sch.pins("F1")), key=lambda entry: entry[0])
    wire(vbus, (50.8, vbus[1]), (50.8, rail), (53.34, rail), (esd_supply[0], rail), fuse[0])
    label("VBUS", 53.34, rail)
    wire(esd_supply, (esd_supply[0], rail))
    dot(esd_supply[0], rail)

    # series resistors on the protected data pair
    out_dm, out_dp = at("U10", 6), at("U10", 4)
    left, right = horizontal("R_33R", "R3", 87.63, out_dm[1])
    wire(out_dm, left)
    label("USB_DM", *wire(right, (right[0] + 2.54, right[1])))
    left, right = horizontal("R_33R", "R4", 87.63, 177.8)
    wire(out_dp, (85.09, out_dp[1]), (85.09, 177.8), left)
    label("USB_DP", *wire(right, (right[0] + 2.54, right[1])))

    # CC pull-downs: this board is a USB sink
    wire(cc1, (53.34, cc1[1]), (53.34, 154.94), (55.88, 154.94))
    left, right_1 = horizontal("R_5k1", "R1", 55.88, 154.94)
    left, right_2 = horizontal("R_5k1", "R2", 55.88, cc2[1])
    wire(cc2, left)
    wire(right_1, (66.04, right_1[1]), (66.04, right_2[1]), (66.04, 165.1))
    wire(right_2, (66.04, right_2[1]))
    dot(66.04, right_2[1])
    supply("GND", 66.04, 165.1)

    # connector ground and shell
    wire(ground, (ground[0], 195.58))
    wire(shield, (shield[0], 195.58), (ground[0], 195.58))
    supply("GND", ground[0], 195.58)
    wire((shield[0], 195.58), (17.78, 195.58))
    dot(shield[0], 195.58)
    supply("PWR_FLAG", 17.78, 195.58)

    # +5V -> AP2112K-3.3 -> +3.3V (ESP32 module, ADC digital side)
    sch.add_symbol(LIB["regulator"], "AP2112K-3.3", "U8", at=point(124.46, rail + 2.54), value="AP2112K-3.3",
                   footprint="Package_TO_SOT_SMD:SOT-23-5")
    source("U8", "Diodes Incorporated", "AP2112K-3.3TRG1", "", HAVE + ": AP2112K-3.3 (10 pcs)")
    texts("U8", (119.38, 137.16), (119.38, 139.7), "left")
    supply(RAIL_USB, 99.06, rail)
    supply("PWR_FLAG", 101.6, rail, rotation=180)
    tap = test_point("TP1", "+5V", 106.68, rail, large=True)
    top, bottom = vertical("C_4u7", "C1", 111.76, rail, side="left")
    supply("GND", *bottom)
    digital_in, digital_enable = at("U8", 1), at("U8", 3)
    wire(fuse[1], (99.06, rail), (101.6, rail), tap, top, (114.3, rail), digital_in)
    wire(digital_enable, (114.3, digital_enable[1]), (114.3, rail))
    for x in (99.06, 101.6, 106.68, 111.76, 114.3):
        dot(x, rail)
    supply("GND", *at("U8", 2))
    no_connect(*at("U8", 4))
    top, bottom = vertical("C_10u", "C2", 137.16, rail)
    supply("GND", *bottom)
    tap = test_point("TP2", "+3.3V", 147.32, rail, large=True)
    wire(at("U8", 5), top, (142.24, rail), tap)
    supply(RAIL_DIGITAL, 142.24, rail)
    dot(137.16, rail)
    dot(142.24, rail)

    # +5V -> RC filter -> second AP2112K-3.3 -> +3.3VA (accelerometers, ADC analog side)
    quiet = 198.12
    sch.add_symbol(LIB["regulator"], "AP2112K-3.3", "U9", at=point(91.44, 200.66), value="AP2112K-3.3",
                   footprint="Package_TO_SOT_SMD:SOT-23-5")
    source("U9", "Diodes Incorporated", "AP2112K-3.3TRG1", "", HAVE + ": AP2112K-3.3 (10 pcs); RT9013-33GB fits the same pads")
    texts("U9", (86.36, 189.23), (86.36, 191.77), "left")
    supply(RAIL_USB, 58.42, quiet)
    left, right = horizontal("R_10R", "R5", 62.23, quiet)
    wire((58.42, quiet), left)
    top, bottom = vertical("C_4u7", "C6", 76.2, quiet, side="left")
    supply("GND", *bottom)
    supply("PWR_FLAG", 72.39, quiet)
    regulator_in, enable = at("U9", 1), at("U9", 3)
    wire(right, (72.39, quiet), top, (81.28, quiet), regulator_in)
    label("5V_FILT", 76.2, quiet)
    wire(enable, (81.28, enable[1]), (81.28, quiet))
    for x in (72.39, 76.2, 81.28):
        dot(x, quiet)
    supply("GND", *at("U9", 2))
    no_connect(*at("U9", 4))
    top, bottom = vertical("C_4u7", "C7", 104.14, quiet)
    supply("GND", *bottom)
    tap = test_point("TP3", "+3.3VA", 116.84, quiet, large=True)
    wire(at("U9", 5), top, (109.22, quiet), tap)
    supply(RAIL_ANALOG, 109.22, quiet)
    dot(104.14, quiet)
    dot(109.22, quiet)

    # ground probe pads
    for reference, x in (("TP4", 129.54), ("TP5", 139.7)):
        tap = test_point(reference, "GND", x, 200.66, large=True)
        wire(tap, (x, 203.2))
        supply("GND", x, 203.2)

    note("J1: CC1 and CC2 each have their own 5.1 k to GND (5 V sink, no PD). SBU contacts have no pads. Shell tied to GND.", 13.97, 213.36)
    note("R3, R4: place close to U1. U10 close to J1, data routed through its paired pins.", 13.97, 216.535)
    note("R5 + C6 (3.4 kHz) keep ESP32 load steps on VBUS away from the analog regulator U9. U8 = U9 = AP2112K-3.3.", 13.97, 219.71)


# ---------------------------------------------------------------------------------------------
# ESP32-S3 module
# ---------------------------------------------------------------------------------------------
def controller_block():
    frame(154.94, 118.11, 257.81, 229.87)
    note("ESP32-S3-WROOM-1-N16R8  /  NATIVE USB  /  SPI HOST", 157.48, 123.19, 2.0)

    ex, ey = 213.36, 187.96
    sch.add_symbol(LIB["rf"], "ESP32-S3-WROOM-1", "U1", at=point(ex, ey), value="ESP32-S3-WROOM-1-N16R8",
                   footprint="SHM_Claude:ESP32-S3-WROOM-1_NoVias")
    source("U1", "Espressif Systems", "ESP32-S3-WROOM-1-N16R8", "", BUY)
    texts("U1", (ex - 12.7, ey - 26.67), (ex + 2.54, ey - 26.67), "left")

    rail = 147.32
    supply_pin = at("U1", 2)
    supply(RAIL_DIGITAL, supply_pin[0], rail)
    top_small, bottom = vertical("C_100n", "C4", 203.2, rail)
    supply("GND", *bottom)
    top_bulk, bottom = vertical("C_47u", "C3", 190.5, rail)
    supply("GND", *bottom)
    wire(supply_pin, (supply_pin[0], rail), top_small, top_bulk)
    dot(*top_small)
    supply("GND", *at("U1", 1))

    # module pad number: net. Chosen by where each pad sits on the board (see docs/04_PINMAP_AND_BOM.md).
    if variant == "EPDC":
        # converter A on the bottom row, B on the right column, C on the left column: each fan runs straight to its converter
        left_nets = {3: "EN", 27: "BOOT", 39: "LED_ACT", 38: "ADC_SYNC_B", 4: "LED_STATUS", 6: "MCU_CLK_C", 7: "ADC_MOSI_C",
                     8: "ADC_MISO_C", 9: "ADC_SCLK_C", 12: "ACC_ST_C", 17: "ACC_ST_A", 18: "MCU_CLK_A", 19: "ADC_MOSI_A",
                     20: "ADC_MISO_A", 21: "ADC_SCLK_A", 22: "ADC_DRDY"}
        right_nets = {13: "USB_DM", 14: "USB_DP", 10: "ADC_CS_C", 11: "ADC_SYNC_C", 23: "ADC_CS_A", 24: "ADC_SYNC_A",
                      25: "ACC_ST_B", 31: "MCU_CLK_B", 32: "ADC_MOSI_B", 33: "ADC_MISO_B", 34: "ADC_SCLK_B", 35: "ADC_CS_B"}
    else:
        left_nets = {3: "EN", 27: "BOOT", 39: "ACC_ST_B", 38: "ADC_CS_B", 12: "ACC_ST_C", 18: "MCU_ADC_CLK",
                     19: "MCU_MOSI", 20: "ADC_MISO", 21: "MCU_SCLK", 22: "ADC_DRDY"}
        right_nets = {13: "USB_DM", 14: "USB_DP", 23: "ADC_CS_A", 31: "ACC_ST_A", 32: "LED_ACT", 33: "LED_STATUS", 24: "ADC_SYNC", 25: "ADC_CS_C"}
    for number, net in left_nets.items():
        start = at("U1", number)
        end = wire(start, (start[0] - 17.78, start[1]))
        label(net, *end)
    for number, net in right_nets.items():
        start = at("U1", number)
        end = wire(start, (start[0] + 2.54, start[1]))
        label(net, *end)
    used = set(left_nets) | set(right_nets) | {1, 2, 40, 41}
    for entry in sch.pins("U1"):
        if int(entry["number"]) not in used:
            no_connect(*entry["at"])

    note("GPIO35/36/37: octal PSRAM inside the N16R8 module, never used.", 157.48, 220.98)
    note("GPIO0/3/45/46 are strapping pins: only BOOT (GPIO0) is wired, on its internal pull-up.", 157.48, 224.155)
    note("GPIO19 = USB D-, GPIO20 = USB D+. UART0 pins unused: logs and flashing go over USB.", 157.48, 227.33)


# ---------------------------------------------------------------------------------------------
# Reset, boot, LEDs, ADC bus conditioning, UART header, test pads, mounting holes
# ---------------------------------------------------------------------------------------------
def support_block():
    frame(259.08, 118.11, 398.78, 245.11)
    note("RESET / BOOT / LEDS  -  ADC CLOCK TERMINATION AND IDLE LEVELS", 261.62, 123.19, 2.0)
    switch_footprint = "Button_Switch_SMD:SW_SPST_TS-1088-xR020"
    switch_stock = HAVE + ": 3x4x2 mm 2-pin SMD tactile switch (30 pcs)"

    # EN: 10k / 1uF delay and reset button
    supply(RAIL_DIGITAL, 274.32, 137.16)
    top, node = vertical("R_4k3", "R6", 274.32, 137.16, symbol="R")
    node_again, bottom = vertical("C_1u", "C5", 274.32, node[1])
    supply("GND", *bottom)
    sch.add_symbol(LIB["switch"], "SW_Push", "SW1", at=point(287.02, node[1]), value="RESET", footprint=switch_footprint)
    source("SW1", "XKB Connection", "TS-1088-AR02016", "", switch_stock)
    texts("SW1", (287.02, node[1] - 5.08), (287.02, node[1] + 2.54))
    wire(node, at("SW1", 1))
    wire(at("SW1", 2), (294.64, node[1]))
    supply("GND", 294.64, node[1])
    wire(node, (266.7, node[1]))
    label("EN", 266.7, node[1])
    dot(*node)

    # BOOT: button to GND; GPIO0 has its own pull-up at reset (Espressif hardware guidelines, table 9)
    sch.add_symbol(LIB["switch"], "SW_Push", "SW2", at=point(325.12, 144.78), value="BOOT", footprint=switch_footprint)
    source("SW2", "XKB Connection", "TS-1088-AR02016", "", switch_stock)
    texts("SW2", (325.12, 139.7), (325.12, 147.32))
    wire(at("SW2", 2), (332.74, 144.78))
    supply("GND", 332.74, 144.78)
    wire(at("SW2", 1), (302.26, 144.78))
    label("BOOT", 302.26, 144.78)

    # LED indicators: power, firmware status, acquisition activity
    led_footprint = "LED_SMD:LED_1206_3216Metric"
    led_stock = HAVE + ": 1206 LED kit (any colour)"

    def indicator(reference, resistor, x, name, net=None):
        if net is None:
            supply(RAIL_USB, x, 137.16)
        top, bottom = vertical("R_4k3" if net is None else "R_1k", resistor, x, 137.16, symbol="R")
        if net is not None:
            wire((x - 10.16, 137.16), top)
            label(net, x - 10.16, 137.16)
        sch.add_symbol(LIB["device"], "LED", reference, at=point(x, bottom[1] + 3.81), rotation=90, value=name, footprint=led_footprint)
        source(reference, "generic", "1206 LED", "", led_stock)
        texts(reference, (x + 7.62, bottom[1] + 2.54), (x + 7.62, bottom[1] + 5.08), angle=FLAT)
        if at(reference, 2) != bottom:
            raise RuntimeError(reference + " anode is not at the resistor: turn the LED")
        supply("GND", *at(reference, 1))

    indicator("D1", "R46", 342.9, "PWR")
    indicator("D2", "R47", 363.22, "STATUS", "LED_STATUS")
    indicator("D3", "R51", 386.08, "ACT", "LED_ACT")

    if variant == "EPDC":
        # 33 ohm at the module on each 8 MHz clock line (ADS131M04 layout advice: source termination on the clock)
        rows = ((172.72, "MCU_CLK_A", "ADC_CLK_A", "R8", "TP9"), (182.88, "MCU_CLK_B", "ADC_CLK_B", "R9", None),
                (193.04, "MCU_CLK_C", "ADC_CLK_C", "R10", None))
        for y, net_in, net_out, reference, probe in rows:
            left, right = horizontal("R_33R", reference, 281.94, y)
            wire((266.7, y), left)
            label(net_in, 266.7, y)
            if probe:
                tap = test_point(probe, net_out, 294.64, y)
                end = wire(right, tap, (297.18, y))
            else:
                end = wire(right, (297.18, y))
            label(net_out, *end)
        # test pads on converter A's port
        for y, net, probe in ((205.74, "ADC_SCLK_A", "TP6"), (213.36, "ADC_MOSI_A", "TP7"), (220.98, "ADC_MISO_A", "TP8"),
                              (228.6, "ADC_DRDY", "TP10")):
            tap = test_point(probe, net, 294.64, y)
            wire((281.94, y), tap)
            label(net, 281.94, y)
        # each converter is held in reset while the ESP32 is in reset: 330k from its SYNC/RESET pin to ground
        for x, net, reference in ((322.58, "ADC_SYNC_A", "R41"), (345.44, "ADC_SYNC_B", "R42"), (368.3, "ADC_SYNC_C", "R43")):
            top, bottom = vertical("R_330k", reference, x, 177.8, symbol="R")
            wire((x - 12.7, 177.8), top)
            label(net, x - 12.7, 177.8)
            supply("GND", *bottom)
    else:
        # series termination at the ESP32 for the three lines it drives into all converters
        rows = ((172.72, "MCU_SCLK", "ADC_SCLK", "R8", "TP6"), (182.88, "MCU_MOSI", "ADC_MOSI", "R9", "TP7"),
                (193.04, "MCU_ADC_CLK", "ADC_CLK", "R10", "TP9"))
        for y, net_in, net_out, reference, probe in rows:
            left, right = horizontal("R_33R", reference, 281.94, y)
            wire((266.7, y), left)
            label(net_in, 266.7, y)
            tap = test_point(probe, net_out, 294.64, y)
            end = wire(right, tap, (297.18, y))
            label(net_out, *end)
        tap = test_point("TP8", "ADC_MISO", 294.64, 203.2)
        wire((281.94, 203.2), tap)
        label("ADC_MISO", 281.94, 203.2)

        # idle levels while the ESP32 is in reset or being programmed: weak pull-ups to the converters' own supply
        for x, net, reference in ((317.5, "ADC_CS_A", "R41"), (332.74, "ADC_CS_B", "R42"), (347.98, "ADC_CS_C", "R43"),
                                  (363.22, "ADC_SYNC", "R44")):
            supply(RAIL_ANALOG, x, 170.18)
            top, bottom = vertical("R_330k", reference, x, 170.18, symbol="R")
            end = wire(bottom, (x, 180.34), (x, 182.88))
            label(net, *end)
        tap = test_point("TP10", "ADC_SYNC", 370.84, 180.34)
        wire((363.22, 180.34), tap)
        dot(363.22, 180.34)

        # self-test lines, one GPIO per sensor, each held off by default
        for y, net, reference in ((165.1, "ACC_ST_A", "R45"), (180.34, "ACC_ST_B", "R52"), (195.58, "ACC_ST_C", "R53")):
            top, bottom = vertical("R_4k3", reference, 388.62, y, symbol="R")
            wire((377.19, y), top)
            label(net, 377.19, y)
            supply("GND", *bottom)

        # the converters' clock and SPI inputs must not float while U1 is in reset (ADS131M04 datasheet 9.1.1)
        for x, net, reference in ((317.5, "ADC_SCLK", "R48"), (337.82, "ADC_MOSI", "R49"), (358.14, "ADC_CLK", "R50")):
            top, bottom = vertical("R_330k", reference, x, 200.66, symbol="R")
            wire((x - 10.16, 200.66), top)
            label(net, x - 10.16, 200.66)
            supply("GND", *bottom)

    # mounting holes
    for number, x in ((1, 322.58), (2, 340.36), (3, 358.14)):
        sch.add_symbol(LIB["mechanical"], "MountingHole", f"H{number}", at=point(x, 223.52), value="M3",
                       footprint="MountingHole:MountingHole_3.2mm_M3")
        texts(f"H{number}", (x + 3.175, 222.25), (x + 3.175, 224.79), "left")

    if variant == "EPDC":
        note("R8-R10: 33R at U1 on the three 8 MHz clock lines. R41-R43 (330k to GND) hold each converter in reset while U1 is in reset.", 261.62, 236.22)
        note("Self-test: GPIO9 (A), GPIO48 (B), GPIO8 (C) through 4k3; ST may be left undriven (ADXL335 datasheet p.11). TP6-TP10: converter A.", 261.62, 239.395)
    else:
        note("R8-R10: source termination at U1. R41-R44 (330k to +3.3VA) hold the converters deselected and running while U1 is in reset.", 261.62, 236.22)
        note("R45, R52, R53 keep self-test off by default (ACC_ST_A/B/C: GPIO38, GPIO1, GPIO8). R48-R50: no floating ADC inputs.", 261.62, 239.395)
    note("D1 lights from +5V (USB present); D2, D3 driven by firmware (high = on). H1-H3: M3, three-point mount. No UART header.", 261.62, 242.57)


if stage == "all":
    power_block()
    controller_block()
    support_block()

# ---------------------------------------------------------------------------------------------
# Save a new numbered draft and check it
# ---------------------------------------------------------------------------------------------
revision = 1 + len(list(drafts.glob(f"{name}-*.kicad_sch")))
draft = drafts / f"{name}-{revision}.kicad_sch"
try:
    sch.save(draft)
except Exception as error:
    if "width" not in str(error).lower():
        raise
    sch.explicit_widths()
    sch.save(draft)
    text({"note": "wire widths written explicitly", "reason": str(error)[:300]})

report = drafts / f"{name}-{revision}-erc.json"
workspace.cli("sch", "erc", "--format", "json", "--severity-all", "--output", str(report), str(draft), check=False)
found = [
    {"severity": violation["severity"], "type": violation["type"], "what": violation["description"],
     "items": [item["description"] for item in violation.get("items", [])]}
    for sheet in json.loads(report.read_text(encoding="utf-8")).get("sheets", [])
    for violation in sheet.get("violations", [])
]
drawn = sch.connectivity()
