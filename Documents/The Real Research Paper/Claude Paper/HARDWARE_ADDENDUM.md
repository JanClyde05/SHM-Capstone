# Hardware addendum: if the paper's instrument changes to the Claude Build

> **Status, 2026-11-28 (later the same day): the change was made.** The owner decided to go on with the ADXL335
> design, and `SHM_Research_Claude_Revision_v2_ADXL335.docx` applies this plan: 39 of the paragraphs listed in
> section 2 and the reference list, and six figures. What was actually written is in `CHANGES_V2_ADXL335.md`;
> what is still open (the title above all) is in `FLAGS_AND_CHANGES.md`, section 0. The text below is the plan as
> it was written before that decision, unchanged. One thing differs from it: the title was **not** changed,
> because it is the registered title; that is flag V2-1.

Written 2026-11-28. **Nothing in the revised paper was changed for this.** The paper still describes what was
defended: one board with an ESP32-S3 and three MPU-6050 sensors read in turn. This file is for the day you and your
adviser decide which hardware the final manuscript reports.

## 1. The fork

| | In the paper (defended) | Claude Build boards (`PCB Files/Claude Build`) |
| --- | --- | --- |
| Sensor | MPU-6050, a digital motion sensor (accelerometer and gyroscope) with its own 16-bit converter | ADXL335, an analog three-axis accelerometer |
| Conversion | inside each sensor | three ADS131M04 24-bit converters, one per sensor |
| Timing | the firmware polls the three sensors one after another | all nine axes are converted at the same instant, on one crystal-timed clock |
| Rate | set by the polling loop, about 100 Hz | 3906.25 samples per second from the converters, filtered in firmware to 100.16 |
| Scale | the MPU-6050's fixed counts per g | set by the analog chain; each axis needs a +1 g / -1 g calibration |
| State | a board exists in CAD (`PCB Files/GPT Build - PCB`) and firmware for it | a four-layer board finished in CAD, firmware that compiles; neither built |

What stays the same whichever is used: the site, one fixed station, ten-minute sessions, ten one-minute windows, the
Hann window, the spectrum, the largest peak in the declared band, the median of ten windows, the traffic groups, the
baseline and its review band, every statistical treatment, the scope (frequency indicators, not damage diagnosis).
**The method chapter survives the change; the instrument description does not.**

What I can say about which is better for the purpose, and how sure:
- Sampling at the same instant removes the small time offsets between sensors that sequential polling has. For
  finding a frequency in one channel that hardly matters; for comparing channels it does. This is from the two
  designs, not from a measurement.
- The ADXL335's noise density is 150 µg/√Hz on X and Y and 300 µg/√Hz on Z at 3 V (its datasheet, read in this
  project). The MPU-6050's product specification gives a higher figure, about 400 µg/√Hz as I recall it; **I did
  not re-read that document in this session, so check it before quoting either number in the paper.**
- Neither board has been built. A claim that one "performs better" has no evidence behind it yet.

## 2. If you switch: every place that names the present hardware

38 paragraphs, found by searching the revised file for the words MPU-6050, IMU, I2C, multiplexer, sequential,
poll, gyroscope and angular-rate (whole words; the title page and the approval sheet repeat the title).
Paragraph numbers are positions in the file, as in `CHANGES_BEFORE_AFTER.md`.

| Section | Paragraphs |
| --- | --- |
| Title page (third line of the title) | 2 |
| APPROVAL SHEET | 33 |
| ABSTRACT | 171, 177, 179 |
| 1.1 Introduction | 189, 190 |
| 1.3 Objective of the Study | 199 |
| 1.4 Conceptual Framework of the Study | 207, 208 |
| 1.5 Significance of the Study | 212, 217 |
| 1.6 Scope and Delimitation | 220, 226 |
| 1.7 Definition of Terms | 235 |
| 2.4.3 Low-Cost MEMS Accelerometers for Bridge Monitoring | 274 |
| 2.6. Synthesis and Study Gap | 298 |
| METHODOLOGY | 304 |
| 3.1 General Overview | 307 |
| 3.2 Study Area | 311 |
| 3.3 Research Design | 314 |
| 3.4 System Architecture and Materials | 319, 320, 325, 327 |
| 3.5 Field Measurement Units and Sampling Plan | 347, 349, 362 |
| 3.6 Research Instrument and Sensor Installation | 367, 368 |
| 3.7 Data Gathering Procedure | 373, 375, 378, 385, 389 |
| Data Quality Control and Acceptance Criteria | 464 |
| Summary of the Methodological Framework | 470 |
| REFERENCES | 541 |

Plus what a search cannot see: Figures 3.1 to 3.4 (system and data path, schematic, PCB layout and 3D view, firmware
flowchart) show the MPU-6050 board and its polling loop and would be redrawn. Table 1 lists the documentation of the
"final monitoring-system configuration" and would name the new parts.

## 3. Proposed wording for the places that carry the most weight

**Title.** "MEMS IMUs" is no longer accurate: the ADXL335 is a MEMS accelerometer without a gyroscope.
"...Using MEMS Accelerometers and ESP32" keeps the title otherwise as approved. A title change usually needs the
panel's consent; ask before anything else.

**Abstract, the hardware sentence (paragraph 177).** Now: "The design uses one PCB carrying an ESP32-S3 and three
co-located triaxial MPU-6050 IMU ICs ..." and "Arduino IDE firmware will poll the three channels sequentially,
timestamp the X, Y, and Z readings ...". Proposed: "The design uses one PCB carrying an ESP32-S3 and three
co-located triaxial ADXL335 MEMS accelerometers, each digitized by a 24-bit converter on a common clock ..." and
"Arduino IDE firmware will read the three channels at the same sampling instants, reduce the data to about 100
samples per second ...".

**Definition of terms (paragraph 235).** Replace the IMU entry by "MEMS accelerometer" and add
"simultaneous sampling: conversion of all channels at the same instant by converters that share one clock".

**System architecture (paragraphs 319, 320, 325, 327, and Table 1).** Sensor: ADXL335, ±3 g, analog outputs, 3.3 V. Converter:
ADS131M04, 24 bits, one per sensor, 8.000 MHz common clock, 3906.25 samples per second. Interface: SPI. Anti-alias
filtering: one analog pole near 54 Hz at each sensor output, the converter's own filter, a firmware filter before the
rate is reduced to 100.16 samples per second. Power and programming: one USB-C port. These numbers are in
`PCB Files/Claude Build/docs/05_SCHEMATIC_DESIGN_SUMMARY.md` and `06_SIMULATIONS_AND_CALCULATIONS.md`, with the
datasheet pages they come from.

**Sampling plan and acquisition (paragraphs 347, 349, 362, 373, 375, 378, 385, 389, 464, 470).** Every sentence that says the
channels are polled "sequentially" becomes "read at the same sampling instants". The timing-tolerance checks stay:
they now test the converter clock instead of the polling loop.

**Instrument and installation (paragraphs 367, 368).** Add the static calibration: each axis is turned to +1 g and
-1 g before field use and its scale and offset recorded. An analog sensor needs this; the paper's quality-control
section should name it as an acceptance step.

**Review of literature (paragraphs 274, 298).** The section on low-cost MEMS sensors stays valid. Where it
argues from the MPU-6050 in particular, add or swap sources on analog MEMS accelerometers with external converters.
I did not search for such sources; this is work still to do, and it should use papers you have read in full.

**References (paragraph 541).** The InvenSense MPU-6000/MPU-6050 product specification goes; the ADXL335 datasheet
(Analog Devices, Rev. B) and the ADS131M04 datasheet (Texas Instruments, SBAS890) come in.

## 4. If you do not switch

Then nothing in the paper changes, and the Claude Build is a second design candidate outside the manuscript. In
that case the board the paper describes (`PCB Files/GPT Build - PCB`) is the one to build, and the firmware in
`Code Files/GPT Build` is the one that matches it.

## 5. A middle way, if the panel allows

Keep the manuscript on the defended hardware through the pilot, and report the ADXL335 board as a design revision
in the chapter on results, with the reason (simultaneous sampling, lower noise floor) and a side-by-side stationary
test of both boards as its evidence. That needs both boards built.
