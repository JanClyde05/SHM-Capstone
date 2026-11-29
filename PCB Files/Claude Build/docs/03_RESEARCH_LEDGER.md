# 03 - Research ledger

Checked 2026-11-27. "Read" means the PDF text was extracted and read in this session. "Reported" means a web
search summary said so and the page itself was not read.

## Documents read

| ID | Document | Revision | Where from | What it was used for |
| --- | --- | --- | --- | --- |
| S-01 | Analog Devices ADXL335 datasheet | Rev. B | web.archive.org copy of analog.com `/data-sheets/ADXL335.pdf` | Table 1 (p.3): 300 mV/g at 3 V ratiometric, 150/300 ug/rtHz, 32 kOhm +/-15 % output resistor, 350 uA, self-test levels. Table 2 (p.4): VS max 3.6 V. Table 3 (p.5): pinout, exposed pad note. p.11: decoupling, bandwidth formula, capacitor table, ST pin limit. p.12: behaviour at other supply voltages. p.13-14: land pattern numbers, package CP-16-14. |
| S-02 | Texas Instruments ADS131M04 datasheet | SBAS890D (May 2021) | ti.com | Table 5-1 pinout (TSSOP). 6.1/6.3 limits: AVDD and DVDD 2.7-3.6 V, input range AGND-1.3 V to AVDD, +/-VREF/gain, clock 0.3-8.4 MHz at 40-60 % duty. 6.5: 300 kOhm input at gain 1, 1.2 V reference, supply currents. Table 7-1 noise. 8.5.2 synchronisation. 9.1.1 unused pins. 9.1.2 anti-aliasing. 9.1.4 and Figure 9-3 multiple devices. 10.1-10.3 CAP 220 nF, any supply sequence, 1 uF bypass. 11.1 layout: C0G on inputs, source termination on the clock. |
| S-03 | Espressif ESP32-S3-WROOM-1 / WROOM-1U datasheet | v1.8 | espressif.com | Table 3-1 pin numbers and functions; note b (IO35-37 taken by octal PSRAM on R8 modules); note c (IO47/48 at 1.8 V only on R16V modules); section 4 strapping pins; section 9 peripheral schematic (22 uF + 0.1 uF, EN 10 k / 1 uF, EPAD soldering optional). |
| S-04 | Espressif ESP32-S3 hardware design guidelines | "master" build downloaded 2026-11-27 | docs.espressif.com | 1.3.8 SPI series resistor; 1.3.9 strapping; USB section: GPIO19 = D-, GPIO20 = D+, 22/33 ohm series resistors; module placement notes for layout. |
| S-05 | Texas Instruments LP5907 datasheet | SNVS798Q (July 2025) | ti.com | 2.2-5.5 V input, 250 mA, <6.5 uV rms, 82 dB PSRR at 1 kHz, +/-2 %; SOT-23-5 pins IN 1, GND 2, EN 3, N/C 4, OUT 5; 1 uF in and out, 1-10 uF output range. |
| S-06 | Diodes Inc. AP7361C datasheet | DS37274 Rev. 5-2 (Oct 2020) | diodes.com | SOT223 pins IN 1, GND 2, OUT 3; 2.2-6 V in; 360 mV dropout at 1 A; minimum 1 uF in, 2.2 uF out. |

## Not read first-hand (open)

| ID | Item | Why | What the design rests on instead |
| --- | --- | --- | --- |
| U-01 | STMicroelectronics USBLC6-2 datasheet | download blocked | KiCad 10 symbol `Power_Protection:USBLC6-2SC6`; GPT build record E-05 / SRC-07 |
| U-02 | GCT USB4105 drawing | PDF is encrypted | KiCad 10 footprint named for the part; GPT build record SRC-10 |
| U-03 | ADXL335 Figure 26 (land pattern) as a picture | no PDF renderer | the numbers in its text, see error log E-05 |
| U-04 | Littelfuse 1206L075/16WR, E-Switch TL3342, Wurth LED and header datasheets | not fetched | part numbers carried from the GPT build (fuse) or chosen by series; footprints are KiCad's generic ones |

## Part listings (reported by web search, not confirmed by reading the page)

| Part | Listing reported | Note |
| --- | --- | --- |
| ADXL335BCPZ-RL7 | LCSC C34439 in stock; DigiKey 0 in stock; Mouser in stock | confirm before ordering |
| ADS131M04IPWR | LCSC C2862562, 1,990 in stock at USD 4.93; DigiKey 3,603 at USD 8.09 | confirm before ordering |
| LP5907MFX-3.3/NOPB | LCSC C80670 | stock not reported |
| AP7361C-33E-13 | LCSC C500795 | stock not reported |
| USBLC6-2SC6 | LCSC C7519 | stock not reported |
| 1206L075/16WR | LCSC C371166 | stock not reported |
| USB4105-GF-A, ESP32-S3-WROOM-1-N16R8 | no listing found by the search | **not confirmed** |
| All resistors, capacitors, LEDs, J2, SW1/SW2 | not searched individually | **not confirmed**; manufacturer part numbers are standard series codes |
| GRM21B5C1H104JA01L (100 nF C0G 0805) | search named the part but cited pages for other parts | **not confirmed**; a 100 nF C0G in 0805 or 1206 from any maker is acceptable, X7R is not |

Stock cannot be confirmed from here. Check each listing on the day of ordering.

## Project files consulted (read only)

`AGENTS.md` (repository root), `MD Files/22_AI_FEEDBACK_AND_MISTAKE_LOG.md`, and in `PCB Files/GPT Build - PCB`:
`README.md`, `AGENTS.md`, `BOM.md`, `design/circuit_spec.json`, `docs/ELECTRICAL_DECISIONS.md`,
`docs/DOST_EPDC_MANUFACTURING_COMPATIBILITY_20261030.md`, and the schematic and 3D previews.

---

# Added with revisions B and C (2026-11-27)

The tables above are revision A's. LP5907 (S-05) and AP7361C (S-06) are no longer on the schematic.

## Documents read

| ID | Document | Revision | Where | What it was used for |
| --- | --- | --- | --- | --- |
| S-07 | Diodes Inc. AP2112 datasheet | DS39724 Rev. 2-2 (June 2017) | `docs/datasheets/AP2112.pdf` | p.1: 600 mA minimum, ±1.5 %, 250 mV dropout at 600 mA, 50 µV rms noise, 65 dB ripple rejection at 100 Hz and 1 kHz, stable with 1 µF. p.2: X5R or X7R capacitors; pin table. p.3: 6.5 V maximum, 150 °C junction, 184 °C/W in SOT-23-5. p.4: enable thresholds 1.5 V and 0.4 V, 20 µs start-up |
| S-08 | Richtek RT9013 datasheet | DS9013-10 (April 2011) | `docs/datasheets/RT9013.pdf` | Alternative for U9 on the same pads: 500 mA, 250 mV dropout at 500 mA, -50 dB ripple rejection at 10 kHz. Its input range ends at 5.5 V (p.1), close to a USB supply's upper limit, so the AP2112K (6 V) stays the first choice |
| S-09 | Owner's parts list | file dated in the repository | `Documents/Parts List I Currently Have/product_list_expense_breakdown.md` | Which parts are on hand; see `04_PINMAP_AND_BOM.md` |

## Pages reread for the summary (stage D)

Text search of the PDFs, page numbers as printed in `05_SCHEMATIC_DESIGN_SUMMARY.md` section 4.

| Document | Pages | Facts |
| --- | --- | --- |
| ADXL335 Rev. B | 3, 5, 10, 11, 12, 13 | sensitivity, zero-g, noise density, bandwidth, 32 kΩ ±15 %, self-test levels and current, supply range and current, pin table and notes, decoupling advice, bandwidth formula and capacitor table, minimum 4.7 nF, ST limit, noise formula, behaviour at other supplies, exposed pad |
| ADS131M04 SBAS890D | 1, 4, 6, 7, 8, 9, 16, 17, 19, 20, 21, 22, 36, 37, 44, 75, 77, 90, 91 | features, pin table, supply and clock limits, input range, input resistance (two figures, error log E-32), reference, supply currents, timing (reset and sync pulse lengths, clock halves), noise table 7-1, modulator and filter description, data rates, settling, frame of six 24-bit words, synchronisation, unused pins, anti-alias advice, multiple devices, CAP and bypass capacitors, layout advice |
| ESP32-S3-WROOM-1 v1.8 | 2, 3, 9, 11, 12, 13, 14, 16, 27, 28, 41 | 40 MHz crystal, temperature range of R8 modules, pin table and notes, strapping defaults, boot mode table, reset timing, supply range and 0.5 A, input thresholds, pull resistors, current in receive and transmit, EN RC advice |
| ESP32-S3 hardware design guidelines | 11, 17, 22, 25 | 10 µF on the supply, SPI series resistor, strapping, USB pins and series resistors |

## Taken second-hand

| ID | Item | Source used | Status |
| --- | --- | --- | --- |
| X-01 | EPDC manufacturing limits (2 layers, 1.6 mm, 35 µm, 0.30 mm track, 0.254 mm gap, 0.40 mm drill, 0.254 mm ring, 1.0 mm slot, 0.30 mm to edge, drills listed to 2.0 mm, paste-plated holes "not recommended for high-current use") | The GPT build's review `docs/DOST_EPDC_MANUFACTURING_COMPATIBILITY_20261030.md`, which read EPDC's Annex A (EPDC-MAN-PM-001 rev 02) | **partially verified:** this record does not show that I read the Annex A PDF itself. Confirm every limit with EPDC before ordering |

## Reported by web search in stage D (pages not read)

| ID | Reported | Sources the search listed | Used for |
| --- | --- | --- | --- |
| R-01 | Span-to-frequency rules \(f = 82 L^{-0.9}\) and \(f = 95.4 L^{-0.933}\); footbridge exponents between -0.6 and -1.4; comfort limits of 0.5 and 0.7 m/s² in the Eurocodes; walking-induced accelerations of 10 to 75 mg on footbridges | doi 10.1111/mice.12745; doi 10.1155/2014/925437; a copy of EN 1991-2:2003; a McGill University thesis on natural frequencies of bridges from ambient vibration; TRB record 1393-015 | A sense of scale in `05` section 6 only. **Not a design input and not a citation for the paper** |
| R-02 | ESP32-S3 has two 12-bit SAR ADCs, up to 20 channels | product pages of resellers | Background to decision D-01. Not in the module datasheet's text |
| R-03 | A USB Type-C device needs its own 5.1 kΩ from each CC pin to ground | product pages of resellers | R1, R2. Common practice; the specification itself was not read |

## Still open

| ID | Gap | What would close it |
| --- | --- | --- |
| U-01 to U-04 | as in revision A: USBLC6-2 datasheet, USB4105 drawing, the ADXL335 land pattern as a picture, fuse and switch datasheets | the documents, or measuring the parts |
| U-05 | Ripple rejection of the AP2112K below 100 Hz is not in its datasheet | a measurement of the analog rail on the first board |
| U-06 | Tolerance of the module's 40 MHz crystal is not in the pages read | Espressif's module documentation, or a measurement against a reference |
| U-07 | That the ESP32-S3 can send one output signal to several pins (needed only for the option in finding F-1) | Espressif's technical reference manual, GPIO matrix chapter |
| U-08 | The owner's generic USB-C connector, buttons, LEDs and resistor kit values | measuring them against the footprints and the parts list |
| U-09 | Stock and prices of the parts to buy | the distributor's page on the day of ordering |

# Added with the two boards, the firmware and the app (2026-11-28)

## Documents read

| Document | Where it is | What was taken from it |
| --- | --- | --- |
| DOST-ASTI EPDC, Annex A "Specifications and Limitations for PCB Fabrication and PCB Assembly", EPDC-MAN-PM-001 rev 02, 28 September 2026, one page | `D:\Antigravity\Projects\Road Accident Monitoring System\docs\For PCB Ordering - DOST\Annex A Manufacturing Specs_EPDC-MAN-PM-001_rev 2.pdf` (read with pypdf, text only) | FR4 only, 1.6 mm, 35 µm copper, 1 or 2 layers, at most 190 × 250 mm; pattern width 0.3 mm minimum, pattern space 0.254 mm minimum, hole 0.4 mm minimum, slot 1 mm minimum, annular ring 0.254 mm minimum, 0.3 mm from the routed outline to copper; silkscreen line 0.15 mm minimum, black or white; solder mask in nine colours; through-hole plating by "chemical-free, organic conductive polymer paste (not recommended for high current application)"; isolation "basic" or "rubout"; pad finish bare copper or immersion tin; Gerber RS-274X; drills 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.4, 1.5, 1.6, 1.8, 2.0 mm, sizes rounded to the nearest 0.1 mm. Assembly: consigned parts, polyimide stencil, 0201 minimum, every surface-mount kind except grid arrays, lead-free, IPC-A-610. **This closes the gap of revision B, where these limits were taken second-hand from the GPT build's notes.** |
| ADXL335 datasheet, self-test paragraph and specification table (again) | `docs/datasheets/ADXL335.pdf` | Self-test response -325 / +325 / +550 mV at 3 V (X / Y / Z), scaling with the cube of the supply |
| The approved analysis method of the project | `Code Files/GPT Build/docs/APPROVED_METHOD.md` | Symmetric Hann window, median of ten valid windows: used for the firmware and for the paper's method section |

## Reported by web search (pages not read)

| Subject | What the answer said | How it is used |
| --- | --- | --- |
| JLCPCB manufacturing limits, multilayer boards, 1 oz | track and space 0.09 mm, via hole 0.15 mm, hole to hole 0.2 mm, copper to edge 0.2 mm, silkscreen line 0.15 mm and character height 1.0 mm | The JLCPCB board is compared with them in `09`. **Check jlcpcb.com/capabilities before ordering** |
| Width of a USB-C plug's moulded body | about 12.35 mm (typical) | The plug clearance in `09`. Not measured on a cable |
| Phone apps taken as models for the app's screens | Flighty (Apple Design Award 2023, Interaction), the Tesla app's 3D vehicle home, Windy's layered map, Oura's progressive disclosure; Material Design 48 dp touch targets; WCAG contrast 4.5 : 1 | Design direction only (`Code Files/Claude Build/android_app/docs/DESIGN_NOTES.md`) |
| Android and a Wi-Fi network without internet | Android keeps traffic on mobile data unless the app binds its requests to the Wi-Fi network | The app binds its device requests to the Wi-Fi network. To be seen on a phone |

## Tools found on this PC and used

arduino-cli (inside the Arduino IDE 2 folder) with the esp32 core 3.3.5 and ArduinoJson 7.4.2; Android SDK platforms 35
and 36 with build-tools 35 and 36, JDK 17, Gradle 9.3.1 with the Android Gradle plugin 9.1.1 from the local cache;
Microsoft Word (for the paper's table of contents and PDF); Microsoft Edge without a window (pictures of drawings and
of the app's screens). No phone was attached. Standalone ngspice is not installed: the circuit simulations ran on the
ngspice library inside KiCad.

## Still open (new or changed)

| ID | Gap | What would close it |
| --- | --- | --- |
| U-07 | Changed: the EPDC firmware does send one SPI controller and one clock to three sets of pins through the GPIO matrix, and it compiles. Whether it works was not seen | The EPDC board, or any ESP32-S3 board with a logic analyser on the pins |
| U-10 | JLCPCB's limits, its four-layer stack-up and its part rotations were not read on its own pages | jlcpcb.com on the day of ordering; the placement preview of the order form |
| U-11 | Whether EPDC accepts the USB-C land pattern (0.26 mm pads, 0.24 mm gaps), drills or mills 3.2 mm holes, tents vias, and what current one of its paste-plated holes carries | A question to EPDC with `10_EPDC_VARIANT_STATUS.md` |
| U-12 | Whether pin 5 (VBUS) of the USBLC6-2SC6 may be left open. It would make the EPDC USB-C corner much simpler. The datasheet could not be downloaded (U-01) | ST's datasheet |
| U-13 | A real USB-C cable in the receptacle on the real outline (plug clearance) | The first board, or a paper print of the outline at 1 : 1 |

# Added on the afternoon and evening of 2026-11-28

## Documents read

| Document | Where it is | What was taken from it |
| --- | --- | --- |
| ADXL335 datasheet, Rev. B, page 12, figures 23 and 24 | `docs/datasheets/ADXL335.pdf`; both figures redrawn from the PDF's own drawing data: `docs/figures/adxl335_datasheet_fig23_axes_redrawn.png`, `adxl335_datasheet_fig24_orientation_redrawn.png` | The directions of the sensitive axes in the package: with pin 1 at the upper left, +X from pin 1 toward pin 4, +Y from pin 5 toward pin 8, +Z out of the top. Figure 24 agrees (X reads -1 g with the pin 1 mark at the top left, +1 g with it at the bottom right). Used for the firmware's axis map, the silkscreen arrows and the enclosure's marks |
| ESP32-S3-WROOM-1 module datasheet, page 41, note under figure 9-1 | `docs/datasheets/ESP32-S3-WROOM-1.pdf` (text read with pypdf) | "Soldering the EPAD to the ground of the base board is not a must, however, it can optimize thermal performance." Used in `10`, section 7 |
| Both board files and their check reports, read back on 2026-11-28 | `JLCPCB/Claude Build JLCPCB.kicad_pcb`, `EPDC/Claude Build EPDC.kicad_pcb`, `*/reports/drc.json` | Hashes, counts of parts, tracks and vias, smallest features, every silkscreen text with its height, the vias of each supply net, the parts on the back, the pads with a solid pour connection. The numbers in `09`, `10` and the two folder notes come from this read-back |
| Both boards as STEP models | `3D Files/Claude Build/enclosure/reference/` | Outline, hole positions, part heights and positions for the enclosure (`board-measurements.json`, `footprint-boxes.json`) |
| EPDC's "PCB Fabrication and Assembly Inquiry Form", EPDC-SM-FM-002, rev 2, 13 June 2025, one page | `Documents/For PCB Ordering - DOST/PCB-Manufacturing-and-Assembly-Inquiry-Form.pdf` (text read with pypdf) | The fields to fill in, among them "Double-sided Mount: Yes / No" and "Component Type: THT / SMT / Mixed"; Gerber files in RS-274X go to `EPDC.SM@asti.dost.gov.ph` |
| DOST-ASTI Citizen's Charter 2026, pages 14 to 19 and 31 to 33 | `Documents/For PCB Ordering - DOST/DOST-ASTI-Citizens-Charter 2026.pdf` (text read with pypdf) | Who may avail (students are named); the steps and their times (quotation in about 2 working days, service within 17 working days at most); the price list: fabrication by board area and layers (2 layers up to 6,781 mm²: ₱320 with green mask, 10 working hours), assembly per component (QFP/QFN ₱100, IC ₱60, THT ₱30, SMD of 2 to 4 leads ₱22), polyimide stencil (₱900 for one side up to 13,563 mm²), a 20 % lower "socialized rate", enclosure printing in ABS or PLA at ₱50 an hour. Used in `10`, section 9. The page layout is a table: the figures were read from extracted text, not from the page as a picture |
| Annex A of EPDC-MAN-PM-001 rev 02: a second copy | `Documents/For PCB Ordering - DOST/Annex A Manufacturing Specs_EPDC-MAN-PM-001_rev 2.pdf` | The same document as the one read earlier from the Road Accident Monitoring System folder; this copy is inside this repository |

## Reported by web search (pages not read)

| Subject | What the answer said | How it is used |
| --- | --- | --- |
| Which DPWH office has Buntun Bridge | The DPWH Cagayan 3rd District Engineering Office, Bagay Road, San Gabriel, Tuguegarao City, named as having the bridge in its jurisdiction in a newspaper report of 2025-10-13; the DPWH Regional Office II at the Regional Government Center, Carig Sur, Tuguegarao City | The two request letters in `Documents/Letters/DPWH Bridge Access Request/`. **The names of the present District Engineer and Regional Director were not found**: the letters leave them blank. The addresses are to be confirmed by a call or a visit |
| Which way the ADXL335's axes point | An answer that does not agree with the datasheet's figure 23 | Discarded (error log E-54) |
| Public data sets of bridge vibration for training the app's models | Z24 (KU Leuven), KW51 (Zenodo), Vänersborg (Zenodo), IPC-SHM 2020, NuBe-DBBM (simulated), a railway drive-by set, the SCSHM benchmark (on request); two method papers | `Code Files/Claude Build/android_app/docs/AI_DATASETS.md`, with what could and could not be confirmed for each. Nothing was downloaded |
| Size of a USB-C plug's moulded body | 12.35 mm wide and 6.5 mm high at most | The enclosure's cable bay and plug opening. Not read in the USB Type-C specification, not measured on a cable |

## Tools found on this PC and used (added)

FreeCAD 1.1.4 (the enclosure, through Vector); Node 24 (a driver for Microsoft Edge without a window, for checking
the simulator); Python 3.14 from python.org (the simulator's small file server; it has numpy but no scipy or
matplotlib). No slicer is installed: the enclosure's print files were not sliced.

## Still open (new or changed)

| ID | Gap | What would close it |
| --- | --- | --- |
| U-11 | Changed: the EPDC board is complete in CAD. The questions to EPDC are now seven (`10`, section 8): the USB-C land pattern, 3.2 mm holes, the two 0.65 mm holes, the current of a paste-plated hole, mask over vias, parts on both sides, reflow of LFCSP parts and of the module's pad | EPDC's written answer |
| U-14 | The signs and directions of the axis map are from the datasheet figure and the footprints; nothing has been measured | The calibration commands on the first board: `CAL SOLVE` reports a negative scale for an axis that is the other way round |
| U-15 | The names of the DPWH officials the letters go to; whether the district office or the regional office decides; whether the city or the traffic office must also be told | A call to the Cagayan 3rd District Engineering Office; the adviser |
| U-16 | Every entry of the data set note: licence, size, format, sampling rate, whether the download works | Opening each page; `AI_DATASETS.md`, section 5 |
| U-17 | Whether the enclosure prints as modelled: tolerances of the lap joint, the screw pilots, the sunk marks | A slicer and one print |
| U-18 | The simulator was checked only in a browser without a window, by script | A person opening `Start_Simulator.bat` and running a session |
