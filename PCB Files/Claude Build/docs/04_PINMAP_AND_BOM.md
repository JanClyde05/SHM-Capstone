# 04 - Pin map, nets and parts list (JLCPCB board: schematic revision C; EPDC board: revision D)

Taken from the netlist exported from the published schematic on 2026-11-27
(schematic SHA-256 `f140a618068bee1c5f21d64b17803d562b36f3571785098696f3772bd63e0abd`).
Revision A's version of this file is kept in `archive/04_PINMAP_AND_BOM_revA.md`.

> **Updated 2026-11-28.** The table below is the JLCPCB board (`JLCPCB/Claude Build JLCPCB.kicad_sch`, revision C,
> SHA-256 `e951cee2608b4b90841e4718374a23cddbd273ce3d4281dabd618bb297fbd629`): the board is laid out with exactly
> these pins, and `Code Files/Claude Build/firmware/SHM_Claude/board.h` uses them. The EPDC board has its own pin
> table, in the section "EPDC board (revision D)" further down. The hash in the line above is that of the
> single-project schematic this file was first written from (now in `archive/single_project_stage/`).

## ESP32-S3-WROOM-1-N16R8 pin contract for firmware

| Net | GPIO | Module pad | Direction | Goes to |
| --- | ---: | ---: | --- | --- |
| MCU_ADC_CLK -> ADC_CLK | 10 | 18 | out | CLKIN of U5, U6, U7 through R10 33R; 8.000 MHz, 50 % duty; 330 k to GND (R50) |
| MCU_MOSI -> ADC_MOSI | 11 | 19 | out | DIN of all three through R9 33R; 330 k to GND (R49) |
| ADC_MISO | 12 | 20 | in | DOUT of all three (released unless selected) |
| MCU_SCLK -> ADC_SCLK | 13 | 21 | out | SCLK of all three through R8 33R; 330 k to GND (R48) |
| ADC_DRDY | 14 | 22 | in | DRDY of U5 only, active low. DRDY of U6 and U7 is not connected |
| ADC_CS_A | 21 | 23 | out | U5 chip select, 330 k to +3.3VA (R41) |
| ADC_SYNC | 47 | 24 | out | SYNC/RESET of all three, active low, 330 k to +3.3VA (R44) |
| ADC_CS_C | 48 | 25 | out | U7 chip select, 330 k to +3.3VA (R43) |
| ADC_CS_B | 2 | 38 | out | U6 chip select, 330 k to +3.3VA (R42) |
| ACC_ST_A | 38 | 31 | out | self-test of U2 through R14 4k3; 4k3 to GND (R45) |
| ACC_ST_B | 1 | 39 | out | self-test of U3 through R24 4k3; 4k3 to GND (R52) |
| ACC_ST_C | 8 | 12 | out | self-test of U4 through R34 4k3; 4k3 to GND (R53) |
| LED_STATUS | 40 | 33 | out | D2 through R47 1 k, high = on |
| LED_ACT | 39 | 32 | out | D3 through R51 1 k, high = on |
| USB_DM / USB_DP | 19 / 20 | 13 / 14 | - | USB-C through R3 / R4 33R and the ESD array U10 |
| BOOT | 0 | 27 | in | SW2 to GND; the pin's own pull-up, no resistor |
| EN | - | 3 | in | SW1 to GND; R6 4k3 to +3.3V, C5 1 uF |

Not connected on purpose: GPIO3, 45, 46 (strapping pins); GPIO35, 36, 37 (the module's memory); GPIO4, 5, 6, 7,
9, 15, 16, 17, 18, 41, 42 and the UART0 pins 43 and 44 (free). D1 is not a firmware pin: it lights from +5V.

Firmware for the converters (**written and compiled, not run on hardware**; `ads131m04.cpp`, `acquisition.cpp`): drive 8.000 MHz on GPIO10 (80 MHz
divided by 10); hold ADC_SYNC low for more than 2048 clock periods to reset all three; set gain 1 and an
oversampling ratio of 1024 on each over SPI; pulse ADC_SYNC low for 1 to 2047 clock periods to align them; then
on each ADC_DRDY falling edge read U5, U6 and U7 in turn (six 24-bit words each). Channels 0, 1, 2 are X, Y, Z;
channel 3 is grounded and can be switched off. Reset and sync pulse lengths are from the ADS131M04 timing table
(p.9); the frame of six 24-bit words from p.36 and p.37. The firmware filters and keeps one sample in 39 for
100.16 samples per second (`06_SIMULATIONS_AND_CALCULATIONS.md`, S6) and uses SPI mode 1 (clock idle low, data
taken on the falling edge).

Scale, before calibration: 297.9 mV per g at the ADC (`06`, C2), so
\(g = \text{counts} \times 1.2 / 2^{23} / 0.2979\). Calibrate each axis with a +1 g / -1 g flip
(the firmware's `CAL` commands, `Code Files/Claude Build/firmware/README.md`).
Which way each sensor's X, Y and Z point on the board: the next section.

## Which way the sensors point, and the node frame (added 2026-11-28)

Both boards carry the three accelerometers in the same places with the same rotations, so this holds for both.
Board seen from the front (component side), antenna up:

| Sensor | Part | Where | Footprint rotation | Chip +X points | Chip +Y points | Chip +Z points |
| --- | --- | --- | ---: | --- | --- | --- |
| A (sensor 1 in every record) | U2 | lower lobe | 90° | right | up | out of the front face |
| B (sensor 2) | U3 | right wing | 180° | up | left | out of the front face |
| C (sensor 3) | U4 | left wing | 0° | down | right | out of the front face |

How this was worked out: figure 23 of the ADXL335 data sheet (Rev. B, page 12) shows the package from above with
its pin 1 mark and the two arrows AX and AY; with pin 1 at the upper left, +X runs from pin 1 toward pin 4 and +Y
from pin 5 toward pin 8, and +Z comes out of the top. Figure 24 (output against orientation to gravity) agrees:
it shows -1 g on X with the pin 1 mark at the top left and +1 g with the mark at the bottom right. The footprint
rotations were read from both board files. The figures as redrawn from the PDF's own drawing data:
`figures/adxl335_datasheet_fig23_axes_redrawn.png`, `figures/adxl335_datasheet_fig24_orientation_redrawn.png`.
**A web search had given a different answer; the data sheet's figure was used** (error log E-54).
**Not yet confirmed on hardware:** the firmware's calibration reports a negative scale for any axis that is the
other way round.

![ADXL335 data sheet figure 23, redrawn](figures/adxl335_datasheet_fig23_axes_redrawn.png)

**Node frame.** Every stored record is in one frame for the whole node, which is sensor A's own:
X to the right, Y up (toward the antenna), Z out of the front face.

| Sensor | Node X | Node Y | Node Z |
| --- | --- | --- | --- |
| A | + chip X | + chip Y | + chip Z |
| B | - chip Y | + chip X | + chip Z |
| C | + chip Y | - chip X | + chip Z |

In the firmware this is `SHM_NODE_AXES` in `board.h`. The same arrows are on the back silkscreen of both boards
(under each sensor, in the chip's own axes) and on the lid of the enclosure (the node frame). When the node is
mounted on the bridge, write down which way node X, Y and Z point: along the span, across it, vertical.

## EPDC board (revision D): pin contract for firmware

From `EPDC/Claude Build EPDC.net` and the pads of U1 on `EPDC/Claude Build EPDC.kicad_pcb`, read on 2026-11-28
(schematic SHA-256 `6057bc04232806874a230cfef06d81dac7e36645c291f302537c0fe3f1d133e9`). Each converter has its own
SPI port, clock line and SYNC/RESET line, so that each can be wired on the front of a two-layer board with no bus
vias (finding F-1 in `07_ACTIVITY_LOG.md`). The firmware selects this table with `SHM_BOARD_EPDC`.
The EPDC board is complete in CAD and waits for EPDC's answer on six points (`10_EPDC_VARIANT_STATUS.md`); the
pins below are those of its routed tracks.

| Signal | Converter A (U5) | Converter B (U6) | Converter C (U7) |
| --- | --- | --- | --- |
| Clock, 8.000 MHz (33R in series) | GPIO10, pad 18 | GPIO38, pad 31 | GPIO6, pad 6 |
| MOSI | GPIO11, pad 19 | GPIO39, pad 32 | GPIO7, pad 7 |
| MISO | GPIO12, pad 20 | GPIO40, pad 33 | GPIO15, pad 8 |
| SCLK | GPIO13, pad 21 | GPIO41, pad 34 | GPIO16, pad 9 |
| Chip select | GPIO21, pad 23 | GPIO42, pad 35 | GPIO17, pad 10 |
| SYNC/RESET (330 k to GND: R41, R42, R43) | GPIO47, pad 24 | GPIO2, pad 38 | GPIO18, pad 11 |
| Sensor self-test | GPIO9, pad 17 | GPIO48, pad 25 | GPIO8, pad 12 |

| Other signal | GPIO | Module pad |
| --- | ---: | ---: |
| ADC_DRDY (converter A only) | 14 | 22 |
| LED_STATUS (D2) | 4 | 4 |
| LED_ACT (D3) | 1 | 39 |
| USB D- / D+ | 19 / 20 | 13 / 14 |
| BOOT / EN | 0 / - | 27 / 3 |

Parts the EPDC schematic does not have: R44, R45, R48, R49, R50, R52 and R53 (91 parts against 98).
On the EPDC board R42 and R43 (the SYNC/RESET pull-downs of converters B and C) are on the **back**; every other
part of both boards is on the front.
How one SPI controller and one clock source reach three sets of pins: the ESP32-S3's GPIO matrix sends the same
output signal to several pins, and the firmware switches which MISO pin the controller listens to before each read
(`ads131m04.cpp`). **It compiles; it has not been tried on hardware** (ledger gap U-07).

## Sensor channel nets (A shown; B and C are the same with U3/U6 and U4/U7)

| Net | Members |
| --- | --- |
| VS_A | C11.1, C12.1, R11.2, U2.14, U2.15 |
| VMID_A | C16.1, R12.2, R13.1, U5.4, U5.5, U5.8 |
| ACC_A_X | C13.1, U2.12, U5.3 |
| ACC_A_Y | C14.1, U2.10, U5.6 |
| ACC_A_Z | C15.1, U2.8, U5.7 |
| Net-(U2-ST) | R14.2, U2.2 |
| Net-(U5-CAP) | C19.1, U5.18 |

ADC pins: 3 / 4 = channel 0 (X) plus / minus, 6 / 5 = channel 1 (Y), 7 / 8 = channel 2 (Z), 10 / 9 = channel 3
(both to GND). U2 pins 3, 5, 6, 7 and the exposed pad 17 are GND.

## Supplies

| Net | Members |
| --- | --- |
| VBUS | F1.1, J1.A4, J1.A9, J1.B4, J1.B9, U10.5 |
| +5V | C1.1, F1.2, R46.1, R5.1, TP1.1, U8.1, U8.3 |
| 5V_FILT | C6.1, R5.2, U9.1, U9.3 |
| +3.3V | C2.1, C3.1, C4.1, R6.1, TP2.1, U1.2, U8.5 |
| +3.3VA | C17.1, C18.1, C27.1, C28.1, C37.1, C38.1, C7.1, R11.1, R12.1, R21.1, R22.1, R31.1, R32.1, R41.1, R42.1, R43.1, R44.1, TP3.1, U5.1, U5.20, U6.1, U6.20, U7.1, U7.20, U9.5 |

## Test pads

| Pad | Net | Pad | Net |
| --- | --- | --- | --- |
| TP1 | +5V | TP6 | ADC_SCLK |
| TP2 | +3.3V | TP7 | ADC_MOSI |
| TP3 | +3.3VA | TP8 | ADC_MISO |
| TP4, TP5 | GND | TP9 | ADC_CLK |
| | | TP10 | ADC_SYNC |

The table is the JLCPCB board (silkscreen: 5V, 3V3, 3VA, GND, GND, SCK, MOSI, MISO, CLK, SYNC). **On the EPDC board
TP6 to TP9 are converter A's own lines** (ADC_SCLK_A, ADC_MOSI_A, ADC_MISO_A, ADC_CLK_A; converters B and C have no
test pads) **and TP10 is ADC_DRDY**, labelled DRDY. Read from both board files on 2026-11-28.

X, Y and Z of each sensor are probed on the pads of C13, C14, C15 (A), C23, C24, C25 (B), C33, C34, C35 (C).
These are 32 kOhm nodes: use a 10 MOhm probe, not a 1 MOhm input.

## Parts list (revision C, from the single-project stage's `BOM.csv`; the current file is `JLCPCB/fabrication/bom.csv`)

85 parts to solder, 10 test pads, 3 mounting holes. The part numbers are equivalents of the right value and
size; the owner's stock parts are mostly unbranded.

| References | Qty | Value | Rating | Footprint | Equivalent part | LCSC | Stock |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| C1, C6, C7, C16, C26, C36 | 6 | 4.7uF | X5R 16V 10% | C_0603_1608Metric | GRM188R61C475KAAJD |  | on hand: 0603 4.7uF 16V X5R (10 pcs) |
| C2 | 1 | 10uF | X5R 16V 10% | C_0603_1608Metric | GRM188R61C106KAALD |  | on hand: 0603 10uF 16V X5R (10 pcs) |
| C3 | 1 | 47uF | X5R 10V 20% | C_0805_2012Metric | GRM21BR61A476ME15L |  | on hand: 0805 47uF 10V X5R (10 pcs) |
| C4, C12, C22, C32 | 4 | 100nF | X7R 16V 10% | C_0402_1005Metric | GRM155R71C104KA88D |  | on hand: 0402 100nF (100 pcs) |
| C5, C11, C17, C18, C21, C27, C28, C31, C37, C38 | 10 | 1uF | X5R 10V 10% | C_0402_1005Metric | GRM155R61A105KE15D |  | on hand: 0402 1uF (100 pcs) |
| C13, C14, C15, C23, C24, C25, C33, C34, C35 | 9 | 100nF C0G | C0G/NP0 50V 5% - do not substitute X7R | C_0805_2012Metric | GRM21B5C1H104JA01L |  | to buy |
| C19, C29, C39 | 3 | 220nF | X5R 10V 10% | C_0402_1005Metric | GRM155R61A224KE19D |  | to buy |
| D1 | 1 | PWR |  | LED_1206_3216Metric | 1206 LED |  | on hand: 1206 LED kit (any colour) |
| D2 | 1 | STATUS |  | LED_1206_3216Metric | 1206 LED |  | on hand: 1206 LED kit (any colour) |
| D3 | 1 | ACT |  | LED_1206_3216Metric | 1206 LED |  | on hand: 1206 LED kit (any colour) |
| F1 | 1 | 0.75A hold PTC | 0.75 A hold, 1.5 A trip, 16 V | Fuse_1206_3216Metric | 1206L075/16WR | C371166 | to buy |
| H1, H2, H3 | 3 | M3 |  | MountingHole_3.2mm_M3 |  |  | - |
| J1 | 1 | USB-C 16P |  | USB_C_Receptacle_16P_USB2_14Pad_Slot1.0mm | USB4105-GF-A |  | on hand: Type-C 16P horizontal (20 pcs) - check it against the footprint |
| R1, R2 | 2 | 5k1 | 1% 1/16W | R_0402_1005Metric | RC0402FR-075K1L |  | to buy |
| R3, R4, R8, R9, R10 | 5 | 33R | 1% 1/16W | R_0402_1005Metric | RC0402FR-0733RL |  | on hand: 0402 33R 1% (100 pcs) |
| R5 | 1 | 10R | 1% 0.125W | R_0805_2012Metric | RC0805FR-0710RL |  | on hand: 0805 1% resistor kit (check the value is in it) |
| R6, R14, R24, R34, R45, R46, R52, R53 | 8 | 4k3 | 1% 1/16W | R_0402_1005Metric | RC0402FR-074K3L |  | on hand: 0402 4.3k 1% (100 pcs) |
| R11, R21, R31 | 3 | 100R | 1% 0.125W | R_0805_2012Metric | RC0805FR-07100RL |  | on hand: 0805 1% resistor kit (check the value is in it) |
| R12, R13, R22, R23, R32, R33, R47, R51 | 8 | 1k | 1% 0.125W | R_0805_2012Metric | RC0805FR-071KL |  | on hand: 0805 1% resistor kit (check the value is in it) |
| R41, R42, R43, R44, R48, R49, R50 | 7 | 330k | 1% 1/16W | R_0402_1005Metric | RC0402FR-07330KL |  | on hand: 0402 330k 1% (100 pcs) |
| SW1 | 1 | RESET |  | SW_SPST_TS-1088-xR020 | TS-1088-AR02016 |  | on hand: 3x4x2 mm 2-pin SMD tactile switch (30 pcs) |
| SW2 | 1 | BOOT |  | SW_SPST_TS-1088-xR020 | TS-1088-AR02016 |  | on hand: 3x4x2 mm 2-pin SMD tactile switch (30 pcs) |
| TP1 | 1 | +5V |  | TestPoint_Pad_D1.5mm |  |  | - |
| TP2 | 1 | +3.3V |  | TestPoint_Pad_D1.5mm |  |  | - |
| TP3 | 1 | +3.3VA |  | TestPoint_Pad_D1.5mm |  |  | - |
| TP4, TP5 | 2 | GND |  | TestPoint_Pad_D1.5mm |  |  | - |
| TP6 | 1 | ADC_SCLK |  | TestPoint_Pad_D1.0mm |  |  | - |
| TP7 | 1 | ADC_MOSI |  | TestPoint_Pad_D1.0mm |  |  | - |
| TP8 | 1 | ADC_MISO |  | TestPoint_Pad_D1.0mm |  |  | - |
| TP9 | 1 | ADC_CLK |  | TestPoint_Pad_D1.0mm |  |  | - |
| TP10 | 1 | ADC_SYNC |  | TestPoint_Pad_D1.0mm |  |  | - |
| U1 | 1 | ESP32-S3-WROOM-1-N16R8 |  | ESP32-S3-WROOM-1_NoVias | ESP32-S3-WROOM-1-N16R8 |  | to buy |
| U2, U3, U4 | 3 | ADXL335BCPZ |  | Analog_LFCSP-16-1EP_4x4mm_P0.65mm_EP2.35x2.35mm | ADXL335BCPZ-RL7 | C34439 | to buy |
| U5, U6, U7 | 3 | ADS131M04IPWR |  | TSSOP-20_4.4x6.5mm_P0.65mm_Pad0.38 | ADS131M04IPWR | C2862562 | to buy |
| U8 | 1 | AP2112K-3.3 |  | SOT-23-5 | AP2112K-3.3TRG1 |  | on hand: AP2112K-3.3 (10 pcs) |
| U9 | 1 | AP2112K-3.3 |  | SOT-23-5 | AP2112K-3.3TRG1 |  | on hand: AP2112K-3.3 (10 pcs); RT9013-33GB fits the same pads |
| U10 | 1 | USBLC6-2SC6 |  | SOT-23-6 | USBLC6-2SC6 | C7519 | on hand: USBLC6-2SC6 (20 pcs) |

### To buy

| Qty | Value | Footprint | Part | LCSC | For |
| ---: | --- | --- | --- | --- | --- |
| 9 | 100nF C0G | C_0805_2012Metric | GRM21B5C1H104JA01L |  | C13, C14, C15, C23, C24, C25, C33, C34, C35 |
| 3 | 220nF | C_0402_1005Metric | GRM155R61A224KE19D |  | C19, C29, C39 |
| 1 | 0.75A hold PTC | Fuse_1206_3216Metric | 1206L075/16WR | C371166 | F1 |
| 2 | 5k1 | R_0402_1005Metric | RC0402FR-075K1L |  | R1, R2 |
| 1 | ESP32-S3-WROOM-1-N16R8 | ESP32-S3-WROOM-1_NoVias | ESP32-S3-WROOM-1-N16R8 |  | U1 |
| 3 | ADXL335BCPZ | Analog_LFCSP-16-1EP_4x4mm_P0.65mm_EP2.35x2.35mm | ADXL335BCPZ-RL7 | C34439 | U2, U3, U4 |
| 3 | ADS131M04IPWR | TSSOP-20_4.4x6.5mm_P0.65mm_Pad0.38 | ADS131M04IPWR | C2862562 | U5, U6, U7 |

The nine 100 nF capacitors must be C0G (also written NP0). X7R or X5R of the same value will work
electrically and will add noise when the board is shaken. LCSC numbers were reported by a web search in the
revision A stage and stock was not confirmed: check each listing on the day of ordering.

### To check before ordering boards

- The 0805 resistor kit holds 10 ohm (1), 100 ohm (3) and 1 kohm (8).
- The 0603 4.7 uF count: six are needed, ten are listed.
- The USB-C connector against the footprint `SHM_Claude:USB_C_Receptacle_16P_USB2_14Pad_Slot1.0mm`.
- The buttons against `Button_Switch_SMD:SW_SPST_TS-1088-xR020`.
- LED colours: with a 3.0 V blue or white LED, D2 and D3 get only about 0.3 mA from 3.3 V; red, yellow or green
  get about 1.3 mA.
