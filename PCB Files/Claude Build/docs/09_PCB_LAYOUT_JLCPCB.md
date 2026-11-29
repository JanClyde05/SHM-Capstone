# 09 - PCB layout, JLCPCB variant (four layers)

Board file: `JLCPCB/Claude Build JLCPCB.kicad_pcb`, from the netlist of schematic revision C (98 footprints, 98 nets).
State on 2026-11-28: routed, zones filled, silkscreen finished. KiCad 10.0.6 design rules check with the
board-against-schematic check: **0 unconnected, 0 errors, 4 silkscreen warnings, 0 differences**.
It is a geometrically checked design. No board has been made, assembled or measured.

![Three-dimensional view of the front](figures/jlcpcb_render_3d_top.png)
![Front copper and silkscreen](figures/jlcpcb_front.png)

More views: `figures/jlcpcb_back.png` (back copper and silkscreen, seen through the board from the front, so its
texts read mirrored), `figures/jlcpcb_inner1_ground.png`, `figures/jlcpcb_inner2_3v3a.png`,
`figures/jlcpcb_silkscreen_front.png`, `figures/jlcpcb_silkscreen_back.png`, `figures/jlcpcb_render_3d_bottom.png`,
`figures/jlcpcb_render_3d_angled.png`. Pictures from before the silkscreen update are in `figures/archive/`.

## Outline

The three-lobe shape of `PCB Files/GPT Build - PCB` is kept in size (79.50 x 50.45 mm) and redrawn so that it is exactly
mirror-symmetric about x = 138.9 mm and every join between a straight edge and an arc is tangent. The owner asked for
this on 2026-11-27 ("symmetrical in shape, leaving no visual error"). What changed against the old outline:

| Old | New | Why |
| --- | --- | --- |
| Side lobes of radius 10.0 mm with sloping top and bottom edges (a 2.9 degree kink where they met the arcs) | Radius 10.65 mm, centres moved 0.65 mm inward, so the lobe tips stay where they were and top and bottom edges are straight and tangent | Removes the kinks |
| Lower lobe centred 0.15 mm off the axis; straight tapers met the half circle at a corner | Lobe centred on the axis; each taper is the line from the stem corner that touches the lobe circle | Symmetry, no corner |
| Sharp inside corners under the wings | 1.0 mm fillets | A milling cutter cannot leave a sharp inside corner |
| Sharp outside corners where the stem starts to taper | 3.0 mm fillets | Appearance, handling |
| Stem straight down to y = 85.55 mm | Straight down to y = 87.7 mm | Room for the USB socket 0.975 mm lower (next section) |

The numbers are in `OUTLINE_PARAMETERS` in `tools/vector_board_helpers.py`; the outline is generated from them.
The three mounting holes (3.2 mm, for M3) are not mirror-symmetric: H1 and H2 are point-symmetric about the board centre
because the two wings are laid out as 180-degree rotations of each other, and H3 sits left of sensor A. Moving them
means moving parts; it was not done.

### USB plug clearance (a mechanical finding)

The USB-C socket faces left out of the stem, under the left wing. A USB-C plug's moulding may be up to 12.35 mm wide
(Type-C specification limit, quoted from memory: check) and sits at the board's own height. With the socket where it
first was, a moulding wider than about 11.7 mm would have touched the wing's lower edge, and the first, larger inside
fillet made that worse. The socket was moved 0.975 mm down and the fillet reduced to 1.0 mm: a 12.35 mm moulding now
clears the wing by about 0.6 mm. **Not verified with a real cable and board.**

The enclosure design (2026-11-28) measured the same gap on the board's STEP model: 0.65 mm between a 12.35 mm
wide, 6.5 mm high plug body and the wing's edge. No wall fits in 0.65 mm, so the enclosure has an open cable bay
under the left wing instead (`3D Files/Claude Build/enclosure/README.md`). A later board revision that moves J1
3 mm or more toward the lower lobe would give the plug room and the enclosure a closed wall there.

## Layers

| Layer | Use |
| --- | --- |
| F.Cu | all parts, most signals, ground pour that joins nothing but vias (pads keep their own tracks, so they solder like isolated pads) |
| In1.Cu | ground plane, no tracks |
| In2.Cu | +3.3VA plane (the analogue supply); 5.2 mm of track where one signal had no other way |
| B.Cu | the remaining signals and the +5 V run, ground pour |

Stack-up assumed: JLCPCB's standard 1.6 mm four-layer build. **Its name and layer thicknesses were not read first-hand.**

## How it was routed

No autorouter was installed or fetched. `tools/vector_router.py` is a search written for this board: a lattice every
0.1625 mm holds, for each layer, the distance to the nearest copper and to the nearest copper of a second net; nodes
every 0.325 mm are joined where a track and its clearance fit; scipy's Dijkstra finds the cheapest way over the three
routable layers with a price on every via; a pad is left by a short piece along one axis and one at 45 degrees. Every
connection is checked by `BoardFile.check()` as it is laid, a net that finds no way may cross others at a price and
those are then laid again (rip-up), and KiCad's own DRC decides at the end. `tools/layout_jlcpcb_vector.py` runs the
stages in this order:

1. `stage_build`: footprints from `JLCPCB/vector-drafts/placement-table.json`, the outline, and nine tracks laid by
   hand first and never taken up: the USB-C data loops, the socket's ground pads to its shell pads, and the loop that
   ties each regulator's enable pin to its input pin.
2. `stage_fanout`: vias in the four exposed pads, then a via beside every capacitor pad that belongs to a plane, then
   the chips' supply and ground pins (they share a capacitor's via where one is within reach).
3. `stage_signals`: analogue nets first, then the rest, shortest first; rip-up for whatever is left open.
4. `stage_rails`: /5V_FILT, /VBUS, +3.3V and +5V as 0.4 to 0.5 mm tracks.
5. `stage_planes`: every other pad of GND and +3.3VA gets a short track and a via.
6. `stage_detours`: each net is taken up and laid again with all others in place; the shorter result is kept.
7. `stage_stitch`, `stage_zones`, `stage_silk`, `stage_drc`.

The USB-C socket has each data line on two pads, interleaved. They are joined on the front without vias: D- by a loop
past the outer end of pad A6 (this loop lies under the socket's body, covered by solder mask), D+ by a loop past the
inner end of pad A7. The router is kept out of the area under the socket's body.

## Result

| Item | Value |
| --- | --- |
| Footprints / nets | 98 / 98 |
| Track segments | 1066 |
| Track length | F.Cu 723.8 mm, B.Cu 275.9 mm, In2.Cu 5.2 mm |
| Vias (0.6 mm pad, 0.3 mm hole, through) | 239, of which 94 are ground stitching on a 4 mm raster and 8 sit in exposed pads |
| KiCad DRC | 0 unconnected, 0 errors, 4 warnings; board against schematic: 0 differences |
| Board file | SHA-256 `4216190a819f799327edc127106be5bd0f3fde484f64a4f18ec9262ed75ccfb0` (saved 2026-11-28 15:53, after one label was corrected; before that `b592118e…d545` after the silkscreen update, and `28c568ef…a8ff` before it) |
| Narrowest track / smallest clearance | 0.2 mm / 0.16 mm |
| Smallest hole / ring | 0.3 mm / 0.15 mm |
| Nearest two holes (wall to wall) | 0.4267 mm |
| Copper to board edge | 0.3099 mm |

The four warnings: the module's silkscreen outline crosses the board edge twice (the antenna end overhangs the edge on
purpose), and the USB-C footprint's own silkscreen crosses its shell pads twice. A manufacturer clips both.

Board against schematic: the first run of KiCad's parity check (2026-11-28) listed 111 differences, none in copper:
the footprints lacked the schematic's `Stock`, `Rating`, `MPN`, `Manufacturer`, `LCSC` and `Datasheet` fields, and the
test pads and mounting holes carried a "not in bill of materials" mark the symbols do not have. `sync_fields()` in
`tools/vector_board_helpers.py` copied the fields (hidden, fabrication layer) and matched the mark; tracks, vias,
pads and zone fills were compared before and after and are identical. The manufacturing files were exported again
from the board as it is now (`reports/drc.json`, error log E-42).

### Silkscreen (updated 2026-11-28)

Front, every text 1.0 mm high or more with 0.15 mm lines:

| Label | Where | Names |
| --- | --- | --- |
| 5V, 3V3, 3VA, GND (twice) | beside TP1 to TP5 | the supply test pads |
| SCK, MOSI, MISO, CLK, SYNC | beside the small test pads TP6 to TP10 below the module | the converter bus: SPI clock, data in, data out, the 8 MHz converter clock, the SYNC/RESET line |
| PWR, STAT, ACT | beside D1, D2, D3 | the three LEDs |
| RST, BOOT | beside SW1, SW2 | the two buttons |
| USB-C | above the receptacle | J1 |
| A, B, C (1.8 mm) | beside U2, U3, U4 | the three accelerometers: A in the lower lobe, B in the right wing, C in the left wing |

Reference numbers stand at 1.0 mm height where they overlap nothing (49 of the 98 footprints); the others are on
the fabrication layer only: use `JLCPCB/fabrication/assembly-drawing-front.pdf` when assembling.

Back: the board's name and revision, the parts it carries, "FRONT VIEW: SENSOR C LEFT, B RIGHT, A BOTTOM",
"USB-C 5 V ONLY", "+X +Y: ARROWS AT EACH SENSOR   +Z: OUT OF FRONT FACE", the text JLCJLCJLCJLC for the
manufacturer's order number, and under each accelerometer its letter with two arrows along its +X and +Y sensitive
axes. The arrows are worked out from where the chip's pads lie (`add_marks()` in `tools/vector_board_helpers.py`)
and agree with figure 23 of the ADXL335 data sheet (`04_PINMAP_AND_BOM.md`, "Which way the sensors point").

What changed in the update: "3VA" had been 0.8 mm high, under JLCPCB's 1.0 mm (error log E-53), and now stands
above its test pad at 1.0 mm; "USB-C", the axis line and the sensor letters with arrows on the back are new.
Copper was not touched. The update was made on a draft, checked, and published into the open PCB editor.
`stage_marks()` in `tools/layout_jlcpcb_vector.py` records the added texts.

**One label was wrong and was corrected the same evening:** the test pad TP10 is on the SYNC/RESET net of this
board, and its label read "DRDY" from the first silkscreen on (error log E-63). It now reads "SYNC". Found by
comparing every label with the net of the pad it stands beside; all the others agree. The change is that one
word: the board file differs from the one before in a single line. Checked again with the board-against-schematic
check and exported again; the files in `JLCPCB/fabrication/` are from the last run, 16:34.

## Checked against the physics

Figures are from the routed board (`JLCPCB/reports/physics.json`), 35 um copper, tracks only. Currents are assumptions.

| From | To | Net | Length, mm | Narrowest, mm | Resistance, mOhm | Vias | Assumed A | Drop, mV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| J1.A4 | F1.1 | /VBUS | 6.74 | 0.5 | 9.5 | 2 | 0.5 | 4.8 |
| J1.B4 | F1.1 | /VBUS | 0.92 | 0.5 | 0.9 | 0 | 0.5 | 0.5 |
| F1.2 | U8.1 | +5V | 29.96 | 0.5 | 32.4 | 2 | 0.5 | 16.2 |
| F1.2 | R5.1 | +5V | 16.41 | 0.5 | 19.0 | 2 | 0.03 | 0.6 |
| R5.2 | U9.1 | /5V_FILT | 6.28 | 0.3 | 9.2 | 0 | 0.03 | 0.3 |
| U8.5 | U1.2 | +3.3V | 5.4 | 0.5 | 5.3 | 0 | 0.5 | 2.6 |

A 0.5 mm outer track carries about 1.3 A for a 10 K rise by the IPC-2221 chart formula, and one 0.3 mm via about 1.5 A;
the largest current here is the module's, about 0.35 to 0.5 A in transmit bursts.

Decoupling, by copper (`byTrackMm`) or through the planes (distance from pin and capacitor to their vias):

| Pin | What | Capacitor | Straight, mm | By track, mm | Pin to via, mm | Capacitor to via, mm |
| --- | --- | --- | --- | --- | --- | --- |
| U1.2 | module 3V3 | C4.1 | 1.57 | 1.3 | 4.73 | 3.89 |
| U8.1 | U8 input | C1.1 | 3.29 | 5.42 | 1.12 | 0.88 |
| U8.5 | U8 output | C3.1 | 2.84 | 2.3 | 1.23 | 4.04 |
| U9.1 | U9 input | C6.1 | 6.27 | 7.2 | – | – |
| U9.5 | U9 output | C7.1 | 2.91 | 2.49 | 2.18 | 1.01 |
| U5.1 | ADC A AVDD | C17.1 | 1.35 | 1.3 | 0.65 | 0.7 |
| U5.20 | ADC A DVDD | C18.1 | 1.35 | 2.22 | 1.51 | 0.77 |
| U5.18 | ADC A CAP | C19.1 | 2.1 | 1.76 | – | – |
| U6.1 | ADC B AVDD | C27.1 | 1.93 | 1.57 | 1.29 | 0.76 |
| U6.20 | ADC B DVDD | C28.1 | 2.75 | – | 0.65 | 0.88 |
| U6.18 | ADC B CAP | C29.1 | 1.81 | 1.51 | – | – |
| U7.1 | ADC C AVDD | C37.1 | 1.92 | 1.84 | 2.13 | 0.82 |
| U7.20 | ADC C DVDD | C38.1 | 2.75 | – | 0.65 | 0.9 |
| U7.18 | ADC C CAP | C39.1 | 1.8 | 1.76 | – | – |
| U2.15 | sensor A VS | C11.1 | 1.81 | 1.62 | – | – |
| U3.15 | sensor B VS | C22.1 | 1.23 | 0.98 | – | – |
| U4.15 | sensor C VS | C32.1 | 1.54 | 1.37 | – | – |

The input capacitor of U9 (C6, also the capacitor of the 10 ohm filter) is 7.2 mm of track from the regulator's input
pin. The AP2112K's data sheet asks for an input capacitor close to the pin; this is the weakest point of the layout
and the first thing to move if the analogue rail is noisy on a real board.

Analogue signals (sensor output to converter input) are all on the front, with no vias, over the unbroken ground plane:

| Net | Track, mm | Vias |
| --- | --- | --- |
| /ACC_A_X | 6.3 | 0 |
| /ACC_A_Y | 6.3 | 0 |
| /ACC_A_Z | 7.1 | 0 |
| /ACC_B_X | 8.2 | 0 |
| /ACC_B_Y | 8.5 | 0 |
| /ACC_B_Z | 10.1 | 0 |
| /ACC_C_X | 8.1 | 0 |
| /ACC_C_Y | 8.3 | 0 |
| /ACC_C_Z | 10.1 | 0 |
| /VMID_A | 13.5 | 0 |
| /VMID_B | 15.3 | 0 |
| /VMID_C | 15.8 | 0 |

USB (full speed, 12 Mbit/s, one bit is 83 ns): D- runs 3.32 + 9.76 + 1.29 mm and D+ 6.8 + 9.76 + 1.29 mm from socket to module,
a difference of about 3.5 mm or 20 ps. The pair's impedance is not controlled and at this speed need not be.

Not calculated: impedance of any track, radiated emissions, the regulators' temperature on this copper (the schematic
stage's estimate stands: about 0.2 W in U8 at 100 mA average).

## Files for the manufacturer

In `JLCPCB/fabrication/`, exported on 2026-11-28 at 16:34 from the board as it is now:
`Claude Build JLCPCB-gerbers.zip` (eleven Gerber layers, plated and unplated drill files with their maps, the job
file), `bom.csv` (26 lines, each with a part number), `positions.csv` (85 parts, JLCPCB's column names),
`assembly-drawing-front.pdf`,
`schematic.pdf`, `design-rules-check.json`. Made by `make_fabrication()` in `tools/vector_board_helpers.py`, which
refuses to export unless the fills are current and the check shows nothing missing, no error and no difference
between board and schematic.

Board against the manufacturer's minimums:

| Feature | Board | Limit used | 
| --- | --- | --- |
| Track width | 0.2 mm | 0.09 mm |
| Clearance | 0.16 mm | 0.09 mm |
| Via hole | 0.3 mm | 0.15 mm |
| Hole to hole | 0.4267 mm | 0.2 mm |
| Copper to edge | 0.3099 mm | 0.2 mm |
| Silkscreen line / character height | 0.15 mm / 1.0 mm | 0.15 mm / 1.0 mm |

**Where the limits are from:** jlcpcb.com/capabilities/pcb-capabilities as reported by a web search on 2026-11-27 (multilayer, 1 oz): not read first-hand; check the page before ordering.

## To confirm before ordering

1. The limits above on JLCPCB's own capabilities page, and the stack-up they will use.
2. On the order form: 1.6 mm, 1 oz outer copper, any finish with a flat surface (ENIG or lead-free HASL), "Specify a
   location" for the order number (the back carries the text JLCJLCJLCJLC for it).
3. If JLCPCB also assembles: `positions.csv` is KiCad's export in JLCPCB's columns. **No rotation correction is applied.**
   Check every part with a pin 1 or a polarity in their placement preview: U1, U2 to U4, U5 to U7, U8, U9, U10, J1,
   D1 to D3. J1 and U1 have footprint origins 1.2 mm and 3.8 mm from the middle of their pads.
4. The parts on hand against the footprints (ledger gap U-08): USB-C socket, buttons, LEDs, the 0805 resistor kit.
5. The USB-C land pattern has pads 0.2 mm from the socket's two locating holes, as in every footprint for this part.

## Not verified

No board exists: nothing here is a measurement. The USB plug clearance, the antenna's performance with the ground
planes that close to its feed, the regulators' temperatures and the noise of the analogue rail are all still to be seen
on hardware. The stack-up name, JLCPCB's limits and the Type-C moulding width are not first-hand.
