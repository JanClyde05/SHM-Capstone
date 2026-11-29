# 01 - Design log (revision A, with the changes of revisions B and C)

Date: 2026-11-27. Tool: KiCad 10.0.6 driven from Vector. Author of this log: Claude (AI assistant).
Evidence labels follow the repository rule: verified / partially verified / unverified.

> **The schematic now in KiCad is revision C.** Sections 1 to 6 are the record of revision A and are kept as
> written: their part numbers, values, pins and counts are revision A's. Section 7 lists what changed in
> revisions B and C and why. For today's values use `04_PINMAP_AND_BOM.md`, for the explanation
> `05_SCHEMATIC_DESIGN_SUMMARY.md`, for the simulations `06_SIMULATIONS_AND_CALCULATIONS.md`.

## 1. What the owner asked for

- ESP32-S3-WROOM-1-N16R8, three ADXL335 ICs, on one board.
- Purpose: extract bridge vibration frequencies (resonant frequencies and other useful ones).
- Power from the board's USB-C port, which is also the programming port. Native USB, no CH343 or similar.
- Test points for the PCB stage. Board optimised for sensing, or similar to `PCB Files/GPT Build - PCB`.
- A fabrication-ready board is the end goal; **schematic first**. Problems are to be researched and fixed directly.
- Logs as MD files.

## 2. What was built

One A3 sheet, seven blocks, 105 symbols: 83 assembled parts, 19 test pads, 3 mounting holes.

| Block | Contents |
| --- | --- |
| Sensor A / B / C (identical) | ADXL335 (U2/U3/U4), 10R + 1 uF + 100 nF supply filter, three 100 nF C0G band-limit capacitors, VS/2 reference divider, ADS131M04 (U5/U6/U7) with its three bypass capacitors, three analog test pads |
| USB-C / power | USB4105-GF-A, 5.1 k on each CC, USBLC6-2SC6, 0.75 A polyfuse, AP7361C-33E (+3.3V digital), 4R7 + 4.7 uF filter into LP5907-3.3 (+3.3VA analog), 22R on D+/D- |
| ESP32-S3 | Module, 22 uF + 100 nF, all nets by name |
| Support | EN delay and RESET button, BOOT button, power and status LEDs, 33R source termination on SCLK/MOSI/CLK, pull-ups on the three chip selects and SYNC, pull-downs on self-test/SCLK/MOSI/CLK, 3-pin UART header, five digital test pads, three M3 holes |

## 3. Decisions and their reasons

### D-01 A dedicated ADC per accelerometer instead of the ESP32's own ADC (engineering choice, not an owner requirement)

The ADXL335 is an analog part: something has to digitise nine voltages. The obvious circuit wires them to the
ESP32-S3 ADC1 pins. That was rejected for a board "optimised for sensing":

- ADXL335 sensitivity at this board's 3.28 V supply is about 328 mV/g. A 12-bit ESP32-S3 ADC over about 3.1 V has
  \(3.1/4096 = 0.76\) mV per count, which is **2.3 mg per count** before its own noise and non-linearity.
  Ambient bridge vibration is often only a few mg, i.e. one or two counts.
- With a slow successive-approximation ADC the only anti-alias protection is the single 50 Hz RC pole
  (about -9 dB at 150 Hz), so the sensor's wide-band noise folds back into the band of interest.
- The ADS131M04 (TI SBAS890D) is a 24-bit delta-sigma converter with four simultaneously sampled channels.
  At OSR 16384 its input noise is 1.90 uV rms (Table 7-1), about **6 ug rms** here: roughly 200 times below the
  accelerometer's own noise, so the sensor, not the electronics, sets the floor. Its digital filter does the
  anti-aliasing, and sampling is hardware-timed from a crystal-derived clock, which is what a frequency estimate
  depends on.
- Datasheet section 9.1.4 / Figure 9-3 describes exactly this arrangement: several devices on one SPI bus with
  separate chip selects, a common clock and a common SYNC/RESET strobe, sampling simultaneously.

Cost of the choice: three TSSOP-20 parts (about USD 5-8 each at the listings found), and new firmware (SPI
driver, 8 MHz clock output). The existing MPU-6050 firmware does not carry over either way, because the
ADXL335 has no digital interface.

If the owner prefers the simple circuit, the fallback is: delete U5-U7 and their passives and route the nine
filtered outputs to GPIO1-GPIO9 (ADC1). That is a different, lower-resolution board and is not what is drawn.

### D-02 Analog chain values

- **Sensor supply 3.3 V from its own low-noise regulator.** ADXL335 noise is fixed in volts, so noise in g falls
  as the supply rises (datasheet p.12: 120 ug/rtHz at 3.6 V, 150 at 3 V, 270 at 2 V). 3.3 V gives about
  137 ug/rtHz and leaves 0.3 V to the 3.6 V absolute maximum (LP5907 tolerance is +/-2 %, 3.37 V worst case).
- **LP5907MFX-3.3 (U9)**, 6.5 uV rms, 82 dB PSRR at 1 kHz, fed from +5V through R5 4R7 + C6 4.7 uF (7.2 kHz
  corner). The ESP32's Wi-Fi current bursts load the *digital* regulator U8, not this one.
- **Per-sensor 10R + 1 uF + 100 nF** (14.5 kHz corner) between +3.3VA and each ADXL335: the datasheet (p.11) asks
  for extra filtering where noise exists near the 50 kHz internal clock; the ADC modulators share the rail.
- **CX = CY = CZ = 100 nF**: the datasheet's own test condition, 50 Hz by \(f = 1/(2\pi \cdot 32\,k\Omega \cdot C)\).
  **C0G dielectric** on these nine capacitors: they sit on a 32 kOhm node on a board that is being shaken, and
  X7R ceramics are piezoelectric. TI's layout guidance also asks for C0G on the ADC inputs.
- **Pseudo-differential input about VMID = VS/2.** The ADC range is +/-1.2 V (internal 1.2 V reference, gain 1);
  the sensor output is VS/2 +/- 0.98 V for +/-3 g. Measuring against a 1k/1k divider from the *same filtered
  supply node* centres the signal and cancels the ratiometric zero-g level's dependence on the supply.
- **No buffer amplifiers.** The ADC input is about 300 kOhm at gain 1 (datasheet 6.5), against the sensor's
  32 kOhm output resistor. The effect is a fixed gain of about 0.90, which a +/-1 g flip calibration absorbs
  together with the sensor's own +/-10 % sensitivity tolerance. It does not affect frequency extraction.
- **Fourth ADC channel unused**, both inputs to AGND (datasheet 9.1.1).
- **Exposed pad of the ADXL335 soldered and tied to GND.** The datasheet says it is not internally connected
  but must be soldered for mechanical integrity; for a vibration sensor that solder joint is the coupling.
- **Self-test wired**: GPIO7 drives all three ST pins through 1 k each, 100 k pull-down. One line gives an
  in-field functional check of all nine axes without touching the board.

### D-03 Digital side

- SPI on the ESP32-S3's native FSPI pins (GPIO11 MOSI, GPIO12 SCLK, GPIO13 MISO); chip selects on GPIO10/9/14;
  data-ready on GPIO4/5/6 (the same pins the old firmware used for the three IMU interrupts); 8 MHz ADC clock
  from GPIO21; SYNC/RESET on GPIO47. None of them is a strapping pin, a PSRAM pin (35/36/37) or a USB pin.
- 33R source termination at the ESP32 on SCLK, MOSI and the ADC clock (Espressif guideline 1.3.8; TI layout
  section 11.1 asks for source termination on the clock).
- 10 k pull-ups on the three chip selects and on SYNC/RESET, 100 k pull-downs on SCLK, MOSI and the clock: while
  the ESP32 is in reset or in download mode its pins float, and the ADC datasheet forbids floating digital
  inputs; two chip selects floating low together would also put two DOUT drivers on MISO.
- EN: 10 k / 1 uF and a button (Espressif module datasheet, section 9). BOOT: 10 k and a button on GPIO0.
- USB: D-/D+ on GPIO19/20 through 22R (Espressif guideline 1.3.13 says 22/33 ohm initial value), USBLC6-2SC6
  at the connector, 5.1 k on each CC pin separately.
- 3-pin UART0 header kept from the reference board as a recovery/debug port.

### D-04 Kept from the reference design

USB4105-GF-A, USBLC6-2SC6, the 1206L075/16WR fuse, AP7361C-33E-13, TL3342 buttons, 0603 passives, a 1x3 UART
header, three M3 holes and one sensor per board lobe. The three-lobe outline itself is a layout decision.

## 4. Checks done

| Check | Result |
| --- | --- |
| KiCad 10.0.6 ERC on the published schematic, all severities | **0 errors, 0 warnings** (`reports/erc_rev_A.json`) |
| Drawing check (pins joined only by a label while close together; loose wire ends, bare pins) | none |
| Netlist exported and read net by net against the intended pin table | matches; 96 nets, 105 parts, every part has a footprint |
| Every symbol pin has a footprint pad of the same number, and the reverse | true for all 17 footprint types sampled, including J1 shell `SH` and U1 pad 41 |
| ADXL335 symbol against datasheet Rev. B Table 3 | 16 pins + EP match |
| ADS131M04 symbol against SBAS890D Table 5-1 (TSSOP column) | 20 pins match |
| ESP32-S3-WROOM-1 symbol against module datasheet v1.8 Table 3-1 | 41 pins match |
| LP5907 SOT-23-5 and AP7361C SOT-223 pin numbers against their datasheets | match |

### Simulation (KiCad's ngspice, one sensor channel with the other two loading VMID)

Assumptions: sensor output modelled as a source behind 32 kOhm, ADC input as 300 kOhm between the input pair.

| Case | Gain at the ADC | -3 dB | at 10 Hz | at 25 Hz | X-to-Y leakage through VMID |
| --- | --- | --- | --- | --- | --- |
| Nominal | 0.902 | 56 Hz | -0.14 dB | -0.82 dB | -56 dB |
| Rfilt -15 % | 0.916 | 65 Hz | -0.11 dB | -0.63 dB | -56 dB |
| Rfilt +15 % | 0.889 | 49 Hz | -0.18 dB | -1.03 dB | -57 dB |

Leakage of -56 dB (0.15 %) is below the sensor's own +/-1 % cross-axis sensitivity.

### Calculations

| Quantity | Formula | Value |
| --- | --- | --- |
| Sensor supply | \(3.3 - 10\,\Omega\,(0.35 + 1.64)\) mA | 3.28 V |
| Sensitivity | \(300 \cdot V_S/3\) mV/g | 328.0 mV/g at the sensor, 296.0 mV/g at the ADC |
| Sensor noise, X/Y | \(137\,\mu g/\sqrt{Hz} \cdot \sqrt{1.6 \cdot 56}\) | 1.3 mg rms (2.6 mg on Z) |
| ADC noise | 1.90 uV / 296 mV/g | 6.4 ug rms |
| ESP32 internal ADC, for comparison | \((3.1/4096)/0.328\) | 2.31 mg per count |
| Full scale | \(3 g \cdot 296\) mV/g | 0.888 V of the 1.2 V range |
| Sample rate with an 8.000 MHz clock | \(f_{CLK}/(2 \cdot OSR)\) | 244.14 SPS (OSR 16384), 488.28 SPS (OSR 8192) |
| Self-test step at the ADC | datasheet values x \((V_S/3)^3\) x 0.902 | X -0.383 V, Y +0.383 V, Z +0.649 V |
| Analog rail load | 3 x (0.35 + 1.64 + 4.0 max) mA | 18.0 mA; LP5907 dissipates 30.5 mW |
| Digital regulator heat | \((5 - 3.3) \cdot I\), SOT-223 110 C/W | 0.204 W and about 22.4 C rise at an assumed 120 mA average; 0.68 W during a 400 mA burst |
| LED currents | \((3.3 - 2.0)/R\) | power 0.59 mA, status 1.3 mA |
| EN delay | \(RC\) | 10.0 ms |
| Capacitance on VBUS | C1 + C6 | 9.4 uF nominal (USB allows 10 uF; C6 sits behind 4R7) |

Limits of these numbers: typical datasheet values, 25 C, no tolerance stack. The 120 mA average and 400 mA
burst are assumptions about the firmware's radio use, not measurements. The ADC input impedance is a typical
value at 8.192 MHz; it is not guaranteed.

## 5. Known limits of this design

- The ADXL335 is a consumer-grade part. Its 1.3 mg rms noise floor (50 Hz band) will show traffic-excited
  vibration and narrow resonance peaks after spectral averaging, but it is not a seismic-grade sensor. That
  is a property of the chosen sensor, not something the board can remove.
- Z self-test can clip the +/-1.2 V range when the board lies flat and the Z zero-g offset is at its worst
  case (+0.30 V offset, +0.30 V for 1 g, +0.65 V self-test). X and Y do not. Firmware should treat a clipped Z
  self-test as "moved the right way", or run it with the board on edge.
- Three sensors on one rigid board see the same motion. They give redundancy and noise averaging, not a
  spatial array.

## 6. Open items before PCB layout

1. **Fabricator.** Not yet chosen by the owner. DOST-ASTI EPDC (reviewed in the GPT build folder: 2 layers,
   0.30 mm track, 0.254 mm space, 0.40 mm hole) cannot make three footprints here as they stand: the USB-C
   signal pads (0.30 mm pads on 0.50 mm pitch, 0.20 mm gap), the 0.60 mm shell slots, and the 0.20 mm vias in
   the library ESP32 pad. An ordinary 2- or 4-layer offshore process can. The layout rules depend on this.
2. **Design rules were not written into the project file** because KiCad had the project open (it writes its
   own copy back on close). They go in at the start of layout.
3. Owner confirmation of D-01 (external ADCs) and of three mounting holes / the three-lobe outline.
4. USB4105-GF-A and USBLC6-2SC6 drawings were not read in this session (see the research ledger).
5. Stock and exact distributor numbers for the passives, LEDs, header and buttons are unconfirmed.
6. Firmware: new hardware profile and an ADS131M04 driver. Nothing in `Code Files/` was changed.

## 7. Changes after revision A

### 7.1 Revision B: the owner's parts, no header, LEDs, EPDC's rules

| Item | Revision A | Revision B and C | Reason and effect |
| --- | --- | --- | --- |
| Digital regulator U8 | AP7361C-33E, SOT-223 | AP2112K-3.3, SOT-23-5 | In the owner's stock. 600 mA minimum (datasheet p.1). Smaller package: 184 °C/W instead of 110, see `06` C19 |
| Analog regulator U9 | LP5907-3.3: 6.5 µV rms, 82 dB at 1 kHz | AP2112K-3.3: 50 µV rms (10 Hz to 100 kHz), 65 dB at 100 Hz and 1 kHz | In stock. Noisier, but 50 µV rms over that band is about 0.16 µV/√Hz if it is white, against the sensor's 45 µV/√Hz. RT9013-33 fits the same pads |
| Filter in front of U9 | 4.7 Ω + 4.7 µF | 10 Ω + 4.7 µF (3.4 kHz) | Kit value |
| Module bulk capacitor C3 | 22 µF | 47 µF 0805 | In stock |
| USB series resistors R3, R4 | 22 Ω | 33 Ω 0402 | In stock; the guideline allows 22 or 33 Ω |
| EN pull-up R6 | 10 kΩ | 4.3 kΩ 0402 | In stock. Reset still releases 5.9 ms after the rail (`06` S4) |
| BOOT pull-up R7 | 10 kΩ | removed | GPIO0 has its own pull-up (module datasheet p.13) |
| Pull-ups and pull-downs on the ADC lines | 10 kΩ and 100 kΩ | 330 kΩ 0402 | In stock. They only hold a level while the ESP32-S3 is in reset |
| LEDs | two, 0603 | three, 1206: power from +5V through 4.3 kΩ; status and activity through 1 kΩ | Owner asked for indicators; 1206 kit in stock |
| Buttons | TL3342 | 3 × 4 mm two-pin, on KiCad's TS-1088 footprint | In stock. **Check the real button against the footprint** |
| USB-C connector | GCT USB4105-GF-A | generic 16-pin, project footprint | In stock. **Check the real connector against the footprint** |
| UART header J2 | 3-pin | removed | Owner: programming is over USB |
| Analog test pads | nine | removed | Space. Probe on the filter capacitors' pads |
| Passive sizes | 0603 throughout | 0402, 0603 and 0805 as stocked | - |
| Pin table | FSPI pins, three data-ready lines | chosen by where each module pad sits on the board | Two-layer routing |
| Footprints | KiCad's own | three project footprints | EPDC's limits; error log E-19 to E-21 |

### 7.2 Revision C

| Item | Before | Revision C | Reason |
| --- | --- | --- | --- |
| ADC logic supply (DVDD) | digital rail +3.3V | analog rail +3.3VA | The digital rail then exists only at the module. The pull-ups go to +3.3VA as well, so no ADC input is held above its own supply |
| Data-ready | one line per converter | converter A only | The converters are synchronised; the datasheet (p.77) says one is enough |
| Self-test | one line for all three sensors, 1 kΩ each | one line per sensor (GPIO38, 1, 8), 4.3 kΩ in series, 4.3 kΩ to ground | No net crossing the whole board; each sensor testable alone |
| Reference divider R12, R13 | fed from the sensor's filtered supply node | fed from +3.3VA | With R11 at 100 Ω the divider's 1.65 mA would cost another 165 mV. Result: a constant 16 mV offset at the ADC |
| R11, R21, R31 | 10 Ω | 100 Ω | Simulation S3; error log E-25 |
| C16, C26, C36 | 1 µF 0402 | 4.7 µF 0603 | Simulation S2; error log E-24 |

Correction to D-02 above: measuring against half the supply cancels the supply dependence of the zero-g level
completely only at DC. Inside the band the cancellation is 31 dB at 10 Hz in revision C (`06` S2).

### 7.3 What stands from revision A

D-01 (a converter per accelerometer), the 100 nF C0G band-limit capacitors, no buffer amplifiers, the grounded
fourth channel, the soldered exposed pad, the 33 Ω resistors at the module, the fuse and the ESD array, three M3
holes, one sensor per lobe.

### 7.4 Section 6's open items today

| # | Item | Now |
| --- | --- | --- |
| 1 | Fabricator | Owner: EPDC if it can be made there, otherwise JLCPCB. EPDC's limits are the design rules. Known exceptions: USB-C contact gaps of 0.24 mm, 3.2 mm mounting holes |
| 2 | Design rules in the project | Written (`.kicad_pro` and `.kicad_dru`); error log E-22 |
| 3 | Owner's confirmation of the converters and the outline | Given |
| 4 | USB4105 and USBLC6-2 documents | Still not read |
| 5 | Stock | Owner's parts list used; what to buy is in `04` |
| 6 | Firmware | Still nothing for this board |
| new | PCB layout | Not done; error log E-23 and E-26 |
