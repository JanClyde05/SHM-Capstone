# 05 - Schematic design summary (revision C)

Date: 2026-11-27. Author: Claude (AI assistant), working through Vector on KiCad 10.0.6.

**Status.** The schematic is at revision C and passes KiCad's electrical rules check with 0 errors and
0 warnings. The PCB is **not** laid out yet. No board has been built and no firmware exists for it. Everything
below is a design checked against datasheets and by simulation; none of it is a measurement.

Evidence words used here, as the repository's `AGENTS.md` asks: **verified** (read in the datasheet PDF kept in
`docs/datasheets/`, page given, or checked in CAD), **partially verified**, **unverified**.

![Schematic revision C](figures/schematic_rev_C_overview.png)

Full-size drawing: `previews/Claude Build rev C.pdf`.

---

## 1. The design in one paragraph

Three ADXL335 accelerometers turn motion into nine small voltages (X, Y, Z from each). Each accelerometer has
its own ADS131M04, a 24-bit converter that samples its three axes at the same instant. One 8 MHz clock from the
ESP32-S3 drives all three converters and one sync line aligns them, so all nine axes are sampled together at a
rate set by a crystal, not by software timing. The ESP32-S3 module reads the numbers over SPI, and from a few
minutes of them computes a spectrum whose peaks are the vibration frequencies of whatever the board is bolted
to. One USB-C port powers the board and programs the ESP32-S3 directly.

## 2. What was done

| Revision | What it was | Why it changed |
| --- | --- | --- |
| A | First complete schematic: the same architecture, with a 3-pin UART header, an AP7361C and an LP5907 regulator, 0603 parts, 19 test pads. Published, ERC 0 / 0. | - |
| B | Rebuilt around the parts already in the owner's stock (two AP2112K-3.3, 0402 values on hand, 1206 LEDs, the 3×4 mm buttons, a generic 16-pin USB-C). UART header removed. Three LEDs. Nine analog test pads removed. Pin map moved for the board. | Owner's requests: use the parts on hand, drop the programming header, add LED indicators. Fabricator target: DOST-ASTI EPDC, two layers. |
| C (now) | ADC logic supply moved to the analog rail; one self-test line per sensor; only one data-ready line wired; pin table revised a fourth time. Then, from the simulations in `06`: sensor supply resistors 10 Ω to 100 Ω, reference capacitors 1 µF to 4.7 µF. | Fewer nets crossing the board; two weaknesses found by simulation and fixed. |

98 symbols: 85 parts to solder, 10 test pads, 3 mounting holes. 98 nets. The full record of each step is in
`07_ACTIVITY_LOG.md`; what went wrong and how it was fixed is in `02_ERROR_LOG.md`.

## 3. How it works

```
USB-C 5 V --+-- fuse F1 -- +5V --+-- U8 AP2112K-3.3 -- +3.3V ------------------ ESP32-S3 module
            |                    +-- 10 ohm + 4.7 uF -- U9 AP2112K-3.3 -- +3.3VA --+-- 3 x ADS131M04
            +-- D+ / D- -- ESD array U10 -- 33 ohm -- ESP32-S3 native USB          +-- 100 ohm + 1.1 uF -- each ADXL335

each ADXL335 axis -- 32 kohm (inside the chip) --+-- ADC input (+)
                                                 +-- 100 nF C0G to ground
+3.3VA -- 1 kohm --+-- 1 kohm -- ground
                   +-- 4.7 uF to ground -- VMID -- ADC input (-) of all three axes

ESP32-S3 --> 8 MHz clock, SPI clock, data in, SYNC/RESET --> all three ADCs     one chip-select each
ESP32-S3 <-- data out (shared), data-ready from ADC A
```

### 3.1 One sensing channel (three identical copies: A, B, C)

![Sensor block](figures/schematic_rev_C_sensor_block.png)

| Part | What it does | Number that matters |
| --- | --- | --- |
| U2 ADXL335 | Converts acceleration on three axes to three voltages centred on half its supply. | 326.5 mV/g at this board's 3.265 V |
| R11 100 Ω, C11 1 µF, C12 100 nF | Private supply filter for the sensor. Keeps the ADC clock and other noise away from the sensor's 50 kHz internal clock. | -31 dB at 50 kHz (simulation S3) |
| C13, C14, C15: 100 nF C0G | With the 32 kΩ resistor inside the sensor, the low-pass filter on each axis. C0G because ordinary ceramics generate a voltage when shaken. | -3 dB at 54.5 Hz (simulation S1) |
| R12, R13 1 kΩ, C16 4.7 µF | Make VMID, half of the analog rail. The ADC measures each axis against it, so the reading is centred on zero and a slow supply change cancels. | -31 dB of supply ripple at 10 Hz (simulation S2) |
| U5 ADS131M04 | Samples X, Y, Z at the same instant, 24 bits each, and filters digitally. Its fourth channel is unused and grounded. | 3906.25 samples per second from an 8 MHz clock |
| C17, C18 1 µF, C19 220 nF | The converter's supply bypass and the capacitor its internal regulator needs. | datasheet values |
| R14 4.3 kΩ | In series with the self-test pin. Limits the current if the pin is driven while the sensor's supply is absent. | 0.7 mA worst case |

### 3.2 Power and USB

![Power block](figures/schematic_rev_C_power_block.png)

- **J1, R1, R2.** USB-C receptacle. A 5.1 kΩ resistor from each CC contact to ground tells the host that a
  device is attached, so it supplies 5 V. Each contact has its own resistor.
- **F1.** Self-resetting fuse, 0.75 A hold.
- **U10 USBLC6-2SC6.** Clamps static discharge on D+, D- and VBUS at the connector.
- **U8 AP2112K-3.3 with C1, C2.** The 3.3 V supply of the ESP32-S3 module (**+3.3V**).
- **R5 10 Ω, C6 4.7 µF, U9 AP2112K-3.3, C7.** A second, separate 3.3 V supply for the sensors and converters
  (**+3.3VA**). The radio's current bursts load U8, not this one.
- **R3, R4 33 Ω.** Series resistors in the USB data lines at the module.

### 3.3 ESP32-S3 module and its support parts

![ESP32 block](figures/schematic_rev_C_esp32_block.png)

![Support block](figures/schematic_rev_C_support_block.png)

- **C3 47 µF, C4 100 nF** at the module's supply pin.
- **R6, C5, SW1.** Hold the module in reset for 6 ms after power arrives; SW1 is the reset button.
- **SW2.** BOOT button on GPIO0, for forcing download mode over USB.
- **D1** lights when 5 V is present. **D2 (status)** and **D3 (activity)** are driven by firmware.
- **R8, R9, R10 33 Ω** at the module on the SPI clock, the data line and the 8 MHz clock, to take the edge off
  those signals before they travel to three converters.
- **R41-R44 330 kΩ to +3.3VA** and **R48-R50 330 kΩ to ground** give every converter input a defined level
  while the ESP32-S3 is in reset and its pins are floating.
- **R45, R52, R53 4.3 kΩ to ground** keep the three self-test lines off by default.
- **TP1-TP10.** Test pads: +5V, +3.3V, +3.3VA, two grounds, and SPI clock, data in, data out, 8 MHz clock, sync.
  X, Y and Z are probed on the pads of C13, C14, C15 (and C23-C25, C33-C35) with a 10 MΩ probe.
- **H1-H3.** Three M3 mounting holes.

### 3.4 Pin use on the ESP32-S3-WROOM-1-N16R8

| Signal | GPIO | Module pad | Goes to |
| --- | ---: | ---: | --- |
| ADC clock (8.000 MHz, 50 %) | 10 | 18 | CLKIN of U5, U6, U7 through R10 |
| SPI data to the ADCs | 11 | 19 | DIN of all three through R9 |
| SPI data from the ADCs | 12 | 20 | DOUT of all three |
| SPI clock | 13 | 21 | SCLK of all three through R8 |
| Data ready | 14 | 22 | DRDY of U5 only |
| Chip select A / B / C | 21 / 2 / 48 | 23 / 38 / 25 | CS of U5 / U6 / U7 |
| Sync and reset | 47 | 24 | SYNC/RESET of all three |
| Self-test A / B / C | 38 / 1 / 8 | 31 / 39 / 12 | ST of U2 / U3 / U4 through 4.3 kΩ |
| Status LED / activity LED | 40 / 39 | 33 / 32 | D2 / D3, high = on |
| USB D- / D+ | 19 / 20 | 13 / 14 | J1 through 33 Ω and U10 |
| BOOT | 0 | 27 | SW2 to ground |
| EN | - | 3 | SW1, R6, C5 |

GPIO35, 36 and 37 are used inside this module variant by its memory and are left alone (module datasheet p.12).
GPIO3, 45 and 46 set boot options and are left unconnected. **This pin table was chosen for a board layout
that is not finished and may still change** (section 8); the table in `04_PINMAP_AND_BOM.md` is the one to
code against, and it will be updated with the board.

## 4. What each datasheet asks for, and what the schematic does

Page numbers refer to the PDFs in `docs/datasheets/`. "Meets" means the schematic does what the datasheet
says. Deviations are listed with their reason; the two that cost something are repeated in section 4.6.

### 4.1 ADXL335 accelerometer (Analog Devices, Rev. B)

| The datasheet says | Page | The schematic | Status |
| --- | --- | --- | --- |
| Supply 1.8 V to 3.6 V | 3, 5 | 3.265 V (3.3 V rail less 35 mV in R11) | meets |
| One 0.1 µF capacitor close to the supply pins; where noise near the 50 kHz internal clock exists, add a resistor of 100 Ω or less and 1 µF or more | 11 | 100 nF + 1 µF + 100 Ω per sensor | meets |
| Capacitors **must** be added on XOUT, YOUT, ZOUT; bandwidth = 1 / (2π × 32 kΩ × C); 0.10 µF gives 50 Hz; never less than 4.7 nF | 11 | 100 nF on each axis | meets; 54.5 Hz once the ADC is connected |
| The 32 kΩ resistor varies ±15 %, and the bandwidth with it | 3, 11 | allowed for: 46 to 67 Hz | meets |
| Analog bandwidth no more than half the sampling frequency | 11 | 54 Hz against 1953 Hz at the ADC and 122 Hz after firmware filtering | meets |
| Output is ratiometric: sensitivity and zero-g level follow the supply; zero-g is half the supply | 12 | The ADC measures against half the analog rail (R12, R13, C16) | meets in principle; cancellation is frequency-limited, see `06` S2 |
| Self-test pin: open or grounded in normal use, to the supply to test; never above supply + 0.3 V, or add a clamp diode | 11 | Driven from a 3.3 V GPIO through 4.3 kΩ; 4.3 kΩ pull-down | **differs:** a series resistor instead of the clamp diode. The pin sits at 3.04 V when driven, below the 3.265 V supply; if the supply is missing the resistor limits the current to 0.7 mA |
| Self-test logic high 2.4 V, 60 µA | 3 | 3.04 V at the pin | meets |
| Exposed pad not connected inside, but solder it for mechanical integrity | 5, 13 | Pad on the footprint, tied to ground | meets; for a vibration sensor this joint is the mechanical coupling |
| NC pins not connected inside, may be tied to ground | 5 | Left open | meets |
| Ground connection must be low impedance | 11 | Four COM pins and the pad to ground | schematic meets; the rest is a PCB matter |

### 4.2 ADS131M04 converter (Texas Instruments, SBAS890D)

| The datasheet says | Page | The schematic | Status |
| --- | --- | --- | --- |
| Analog supply 2.7 V to 3.6 V; digital supply 2.7 V to 3.6 V with the internal regulator | 6 | Both from +3.3VA | meets |
| 1 µF on AVDD and on DVDD, close to the pins | 4, 90 | C17, C18 | meets |
| 220 nF on CAP when DVDD is above 2.7 V | 4, 90 | C19 | meets |
| Clock: continuous, 0.3 to 8.4 MHz in high-resolution mode (8.192 MHz nominal), 40 to 60 % duty, each half at least 49 ns | 6, 9, 19 | 8.000 MHz, 50 %, 62.5 ns halves, from the ESP32-S3 | meets **if** firmware produces it; firmware not written |
| A source-termination resistor at the clock source helps | 91 | R10 33 Ω | meets |
| Input range: any pin between -1.3 V and the supply; ±1.2 V between the two inputs at gain 1 | 6, 19 | 0.1 to 2.8 V at the pin; ±1.07 V for ±3.6 g | meets |
| Input resistance 330 kΩ × 4.096 MHz / f_MOD (300 kΩ typical in the table); **minimise the resistance of the circuit driving the inputs** | 7, 19 | Driven from the sensor's 32 kΩ | **differs:** gain 0.90 to 0.92 instead of 1. No buffer amplifier was added; see 4.6 |
| A first-order RC filter in front of each input is enough; example 1 kΩ + 1 kΩ with 10 nF | 75 | First-order: 32 kΩ with 100 nF | meets the intent with different values |
| C0G capacitors on the analog inputs | 91 | C0G on X, Y, Z; the VMID capacitor is X5R | **partly:** 4.7 µF is not made in C0G in a usable size. VMID is a DC node held by 500 Ω |
| Unused analog inputs: leave open or ground | 75 | Channel 3 both inputs to ground | meets |
| Do not float digital inputs | 75 | 330 kΩ to a defined level on every input | meets |
| Unused DRDY: leave open | 75 | DRDY of U6 and U7 open | meets |
| Several devices: same clock to all, SYNC/RESET pulsed together at least once, shared SPI with one chip-select each, DOUT is released when not selected, one DRDY is enough | 77 | Exactly this arrangement (the datasheet's Figure 9-3) | meets |
| Dedicated ground plane; digital tracks away from analog inputs; bypass capacitors close | 91 | - | PCB stage, not done |

### 4.3 ESP32-S3-WROOM-1-N16R8 (Espressif, module datasheet v1.8 and hardware design guidelines)

| The document says | Page | The schematic | Status |
| --- | --- | --- | --- |
| Supply 3.0 to 3.6 V, able to deliver at least 0.5 A | 27 | AP2112K-3.3, 600 mA minimum | meets electrically; heat is the limit, see 4.6 |
| Add an RC delay on EN, usually 10 kΩ and 1 µF, adjusted to the power-up timing; supply stable at least 50 µs before EN rises | 16, 41 | 4.3 kΩ and 1 µF: 6.1 ms (simulation S4) | meets the timing with a different value |
| GPIO0 pulled up inside; low at reset selects download mode | 13, 14 | Button to ground, nothing else | meets |
| GPIO3, 45, 46 are strapping pins | 13 | Not connected | meets |
| GPIO35, 36, 37 belong to the memory on R8 modules | 12 | Not connected | meets |
| GPIO19 = USB D-, GPIO20 = USB D+; reserve 22 or 33 Ω series resistors and capacitors to ground near the chip | guidelines 22 | 33 Ω; no capacitor positions | **partly:** resistors yes, capacitor positions no |
| 10 µF on the supply rail, plus 0.1 or 1 µF | guidelines 11, 25 | 47 µF + 100 nF + the regulator's 10 µF | meets |
| Series resistor (and capacitor) on the SPI clock near the module | guidelines 17 | 33 Ω on SCLK and MOSI; no capacitors | **partly** |
| R8 module variants: -40 to 65 °C ambient | 3 | - | a deployment limit: an enclosure in the sun can exceed 65 °C |
| Antenna needs clear space | guidelines | - | PCB stage |

### 4.4 AP2112K-3.3 regulators (Diodes Inc., DS39724 Rev. 2-2)

| The datasheet says | Page | The schematic | Status |
| --- | --- | --- | --- |
| Input up to 6 V | 3, 4 | 5 V from USB | meets |
| Stable with 1 µF ceramic, X5R or X7R, in and out | 1, 2 | 4.7 µF in, 10 µF or 4.7 µF out | meets |
| Enable is on above 1.5 V | 4 | EN tied to the input | meets |
| 600 mA minimum, 250 mV dropout at 600 mA | 1 | 1.7 V of headroom | meets |
| 65 dB ripple rejection at 100 Hz and 1 kHz; 50 µV rms output noise | 1, 4 | - | used in `06`; rejection below 100 Hz is not stated |
| 184 °C/W junction to air in SOT-23-5, 150 °C maximum | 3 | U8 dissipates 0.16 W at 95 mA | see 4.6 |

### 4.5 Not checked against a datasheet

| Item | Why | What it rests on |
| --- | --- | --- |
| USBLC6-2SC6 pin functions | ST's datasheet could not be downloaded | KiCad's library symbol (pins 1 and 6 = line 1, 3 and 4 = line 2, 2 = ground, 5 = VBUS). **Unverified first-hand.** |
| USB-C receptacle dimensions | The GCT drawing is an encrypted PDF; the owner's connector is a generic 16-pin part | A footprint adapted from KiCad's GCT USB4105 footprint. **Check the real connector against it before ordering boards.** |
| 5.1 kΩ on each CC contact | USB Type-C specification not read | Reported by a web search and by common practice. **Unverified first-hand.** |
| Fuse, buttons, LEDs | No datasheets fetched | Part numbers of equivalents; the owner's stock parts are unbranded |

### 4.6 The deviations that cost something

1. **No buffer between sensor and ADC.** TI asks for a low driving resistance; the ADXL335's 32 kΩ is inside
   the chip. Result: every reading is 8 to 10 % low, by an amount that varies part to part with the ±15 %
   resistor. It is a fixed scale factor per axis, removed by a +1 g / -1 g calibration. It has no effect on
   frequency. An op-amp buffer per axis would remove it and add nine amplifiers' worth of noise, offset and
   parts.
2. **Regulator heat.** The module can draw 355 mA at its transmit peak (module datasheet p.28). The SOT-23-5
   regulator would run at about +111 °C above ambient if that current were continuous. In normal use the
   average is far lower (+30 °C at the 95 mA receive current), but the firmware's radio use decides it. Measure
   on the first board; keep long transmissions out of the measurement window.
3. **Self-test protection by resistor, not diode.** Acceptable while both 3.3 V rails come from the same 5 V.

## 5. One measurement, start to finish

Steps 3 to 8 are the plan for firmware that is **not written yet**.

1. USB power arrives. Both regulators start. R6 and C5 hold the ESP32-S3 in reset for 6 ms.
2. While the ESP32-S3 is in reset its pins float; the 330 kΩ resistors keep the converters deselected.
3. Firmware starts an 8.000 MHz square wave on GPIO10 (80 MHz divided by 10, from the module's 40 MHz crystal).
4. It pulls SYNC/RESET low for more than 2048 clock periods: all three converters reset (ADC datasheet p.9).
5. It sets each converter over SPI: gain 1, oversampling 1024, channel 3 off.
6. It pulses SYNC/RESET low briefly: the three converters now take their samples at the same instants (p.77).
7. Every 256 µs the data-ready line of converter A falls. Firmware reads one frame from each converter:
   6 words of 24 bits, 108 µs for all three at a 4 MHz SPI clock.
8. Firmware low-pass filters and keeps one sample in sixteen: nine channels at 244.14 samples per second.
9. From a record of one to ten minutes it removes the average, computes an averaged spectrum (Welch), and
   reports the peaks.

## 6. Why this extracts a bridge's frequencies

A bridge that is excited by traffic or wind moves mostly at its own natural frequencies. The acceleration at
any point on it is therefore a sum of a few narrow-band oscillations buried in broadband motion and noise.
In a spectrum of that acceleration each natural frequency is a peak. The board has to deliver a record from
which that spectrum can be computed correctly. Six things are needed.

| What is needed | How the design provides it | Evidence |
| --- | --- | --- |
| 1. A sensor that responds at those frequencies | The ADXL335 responds from 0 Hz to 1600 Hz (X, Y) and 550 Hz (Z); the board's filter passes 0 to about 50 Hz | datasheet p.3; simulation S1. **Verified on paper.** |
| 2. Samples at exactly equal intervals | A delta-sigma converter samples on its own clock, not when software gets round to it. The clock is the module's crystal divided by a whole number. A frequency read from the spectrum is as accurate as the crystal: parts per million | module datasheet p.2 and p.9 (40 MHz crystal); the divide-by-10 clock is the firmware plan. **Partially verified.** |
| 3. No false peaks from aliasing | Three filters in a row. Anything that could fold into 0.1 to 20 Hz is reduced by at least 78 dB | `06` S6. **Calculated.** |
| 4. Noise low enough to see the peaks | The sensor's noise is 138 µg/√Hz (X, Y). The converter adds 340 times less. A vibration mode of 0.5 mg rms stands 15 dB clear of the noise in a 10-minute record | datasheet p.3, p.12; `06` C5, C7, S7. **Calculated and simulated.** |
| 5. Fine enough frequency steps | Step = 1 / record length: 0.017 Hz for 60 s segments | `06` C14. **Arithmetic.** |
| 6. All axes sampled together | One clock and one sync for the three converters, each sampling its three axes simultaneously | ADC datasheet p.1, p.77. **Verified on paper.** |

The numerical experiment (`06` S7) puts the whole chain together: invented vibration at 2.40, 6.80 and
11.50 Hz, the sensor's datasheet noise, this board's filter and sample rates. The spectrum gives back 2.42,
6.81 and 11.52 Hz.

![Simulated records](figures/s7_synthetic_bridge_spectra.png)

**How strong the vibration must be.** From the same experiment: modes of about 0.5 mg rms or more are found
reliably in ten minutes; 0.1 mg rms is at the edge; 0.05 mg rms is lost. The sensor sets this limit, not the
electronics. For scale, a web search reported 10 to 75 mg for footbridges under walking loads (**reported, not
read by me**); I have no checked figure for a road bridge under traffic. A bridge with no traffic on a calm day
may well be below what this sensor can see. The level on the actual bridge has to be measured.

**Which frequencies to expect.** Two span-to-frequency rules reported by a web search (**reported, not read by
me**; the capstone paper's own sources should be used for the thesis):
\(f \approx 82\,L^{-0.9}\) and \(f \approx 95.4\,L^{-0.933}\), \(L\) in metres. They give 5.5 to 5.8 Hz for a
20 m span, 2.4 to 2.5 Hz for 50 m and 1.3 Hz for 100 m. The board's 0.1 to 20 Hz band covers the first mode
and several higher ones for such spans. I did not find a target band stated in the project's `MD Files`.

**What three sensors on one board add.** They sit on one rigid board, so they see the same motion. Averaging
the three readings of the same direction lowers the noise by \(\sqrt{3}\) (138 to about 80 µg/√Hz) if their
noise is independent, which is expected but not measured. They do not give the shape of a vibration mode:
that needs boards at several points on the bridge.

**What the board cannot do.**
- It is not a seismic-grade instrument. The ADXL335 is a consumer part.
- Amplitudes are only as good as the calibration (section 4.6, item 1). Frequencies do not depend on it.
- The Z axis is twice as noisy as X and Y (datasheet p.3). Mounting the board so that X or Y points along the
  main motion gives the better record.
- One board gives frequencies at one point, not mode shapes.

## 7. Verified and not verified

| Claim | Status | Basis |
| --- | --- | --- |
| The schematic is electrically consistent | **verified in CAD** | KiCad 10.0.6 ERC: 0 errors, 0 warnings (`reports/erc_rev_C.json`); netlist read net by net |
| Pin numbers of the ADXL335, ADS131M04, ESP32-S3 module and AP2112K symbols | **verified** | against the datasheet pin tables |
| Component values against datasheet requirements | **verified**, with the deviations in 4.6 | section 4 |
| Filter response, supply rejection, reset timing, crosstalk | **simulated** | `06` S1 to S5 |
| The chain returns the right frequencies | **simulated with invented vibration** | `06` S7 |
| The owner's stock parts match the footprints (USB-C, buttons, LEDs) | **unverified** | must be measured against the footprints |
| The 0805 resistor kit holds 10 Ω, 100 Ω and 1 kΩ | **unverified** | assumed |
| Anything about the real board, real firmware or a real bridge | **unverified** | nothing built |

## 8. Open items

1. **PCB layout is not done.** Two placement trials exist, unrouted. On EPDC's rules (0.30 mm tracks, 0.254 mm
   gaps, vias about 1.0 mm across) the shared SPI bus as drawn is hard to bring to converters B and C on two
   layers. One option under study is to give each converter its own set of ESP32-S3 pins next to it, which
   would change the pin table and the firmware's SPI setup but nothing in sections 3.1, 4 or 6. It has not been
   adopted. See `07_ACTIVITY_LOG.md`.
2. Firmware for this board does not exist. The existing project firmware is for the MPU-6050 board.
3. Check the owner's USB-C connector, buttons and resistor kit against the schematic's footprints and values.
4. Two EPDC exceptions are already known from the footprints: the USB-C contact pitch and the 3.2 mm mounting
   holes. They are to be raised with EPDC when the board exists.

## 9. Files

| File | What it is |
| --- | --- |
| `Claude Build.kicad_sch` | The schematic, revision C |
| `previews/Claude Build rev C.pdf`, `.png` | The drawing |
| `reports/erc_rev_C.json` | Rules check of the published schematic |
| `Claude Build.net`, `BOM.csv` | Netlist and parts list exported from it |
| `docs/04_PINMAP_AND_BOM.md` | Pin table for firmware, nets, parts list with what is on hand and what to buy |
| `docs/06_SIMULATIONS_AND_CALCULATIONS.md` | Every simulation and calculation, with graphs |
| `docs/07_ACTIVITY_LOG.md` | Everything that was done, in order |
| `docs/02_ERROR_LOG.md` | What went wrong and what fixed it |
| `docs/03_RESEARCH_LEDGER.md` | Sources read and sources only reported |
| `tools/` | The scripts that drew the schematic and ran the simulations |
