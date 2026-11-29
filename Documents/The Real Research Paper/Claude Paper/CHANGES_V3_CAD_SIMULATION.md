---
title: Claude Paper - what version 3 adds to version 2
type: change-list
project: SHM-Capstone / Claude Build
status: every paragraph that differs between version 2 and version 3, old and new
updated: 2026-11-28
tags: [shm-capstone, claude-build, paper, thesis, change-list]
---

# Version 3 against version 2

Made by comparing the two files paragraph by paragraph (`work/build_v3.py` builds version 3 from version 2;
this list is from the finished files, not from the script). Paragraph numbers are those of version 2, counted
through the whole file with tables included, as in `CHANGES_V2_ADXL335.md`.

**Nothing of version 2's wording was changed** except five numbers that had to follow the new figures and
tables (section 2), and one paragraph's alignment (section 3). Everything else is added text.

## 1. Added

### 1.1 Chapter I, 1.6 Scope and Delimitation: a new last paragraph

After paragraph 226 of version 2.

> Before fabrication, the design is examined by computer-aided design checks and by simulation (Sections 3.4.1 to 3.4.3). These show that the drawings agree with one another and that the designed signal chain behaves as calculated. They are not measurements, and they do not replace the bench and field evaluation of the assembled board. A companion mobile application (Section 3.4.5) presents the session summaries on a phone and adds the descriptive indicators of Section 3.10.1; it takes no measurement of its own and makes no statement about structural condition.

### 1.2 Chapter I, 1.7 Definition of Terms: two new terms after "Baseline Frequency Range"

After paragraph 228 of version 2.

> Computer-Aided Design (CAD): The drawing of the circuit schematic, the printed circuit board, and the enclosure with design software that also checks the drawings against stated rules. In this study, a passed check means that the drawings are consistent with one another; it is not a test of hardware.

> Design Simulation: A calculation of how the designed circuit or processing chain would respond to a stated input, made before hardware exists. In this study, simulation results are design evidence and are reported apart from measurements.

### 1.3 Chapter II: a new subsection after 2.2.2

After paragraph 256 of version 2.

**2.2.3 Engineering Uses of an Identified Frequency** (heading)

> Bridge engineers put an identified frequency to several distinct uses, and each needs different supporting information. The first is tracking: a frequency identified repeatedly at the same place and under comparable conditions forms a reference against which later values are read (Farrar & Worden, 2007; Magalhães et al., 2012; Cross et al., 2013). Because temperature and traffic move bridge frequencies during normal service, the reference has to state the conditions under which it was obtained (Peeters & De Roeck, 2001; Sohn, 2007; Wang et al., 2022). The second use follows from the dependence of a modal frequency on stiffness and mass: for one mode with unchanged mass, a small relative change in frequency corresponds to about twice that relative change in the stiffness of the mode. A shift can therefore be expressed as an equivalent change in global stiffness. The expression does not locate a cause, and the reviews cited in Section 2.2.1 describe frequency as a global quantity from which a particular damage cannot be inferred by itself (Salawu, 1997; Doebling et al., 1996; Fan & Qiao, 2011).

> The third use is the calibration of analysis models. Frequencies measured on the structure are compared with those of a numerical model, and uncertain stiffness, mass, and support properties are adjusted until the two agree; the adjusted model then serves the assessment (Brownjohn et al., 2001; Soyoz & Feng, 2009). The fourth use concerns the dynamic effect of traffic. Bridge design codes add a dynamic allowance to the static truck load; the amplification depends on the maximum span or the natural frequency among many other parameters, and national codes do not agree on its value (Paultre et al., 1992). In standardized tests of 226 highway bridges in Switzerland, a bridge showed a pronounced dynamic response to a passing truck only when its lowest natural frequency lay in the frequency region of one of the vehicle’s own modes and when speed and pavement roughness excited that motion of the vehicle (Cantieni, 1983). Where the fundamental frequency of a bridge lies is therefore part of judging how strongly heavy vehicles can excite it. The frequency observed during a passage also depends on the vehicle itself (Cantero et al., 2017, 2019; Kim et al., 2003).

> A fifth use is a check of plausibility. The first bending frequency of a bridge is strongly related to the length of its longest span, and empirical relations between the two have been derived from tested and analyzed bridges (Cantieni, 1983; Karimi et al., 2022). Such relations give the order of magnitude to expect and help to recognize a peak that belongs to a higher mode or to a vehicle. Other uses, among them mode shapes, damping, cable forces, and the comfort of pedestrians, require several measurement points, other test methods, or other bridge types and are outside this study. For the present study the consequence is practical: a session frequency is reported together with its conditions, its shift from the local baseline, and the equivalent stiffness change of Section 3.10.1, and none of these is treated as a diagnosis.

### 1.4 Chapter III: five new subsections at the end of 3.4, after Figure 3.4

After paragraph 344 of version 2.

**3.4.1 Computer-Aided Design of the Circuit Boards** (heading)

> The schematic and the board layouts were drawn in KiCad 10.0.6. The schematic is generated by a script, so that every symbol, value, and connection can be reproduced from one source file; it was checked with the electrical rules check of the software and by reading the exported netlist against the intended circuit. Two layouts were made from it, both on the same three-lobe outline of 79.5 × 50.5 mm, drawn mirror-symmetric. The four-layer layout of Figure 3.3 keeps one inner layer as an unbroken ground plane and one as the analog supply plane, and every sensor output runs to its converter on the front layer, without a via, over that ground plane. The two-layer layout of Figure 3.5 was drawn to the published limits of a local fabrication service, the Electronics Product Development Center of DOST-ASTI. Its schematic gives each converter its own SPI, clock, and synchronization lines, driven from one SPI controller and one clock source in the microcontroller, because the shared bus proved impractical to route to all three converters within those limits on two layers. Both layouts carry function labels in silkscreen at every test pad, indicator, button, and connector, the letters A, B, and C at the three accelerometers, and, on the back, the directions of each sensor’s X and Y axes.

*(a picture)*

*Figure 3.5. Two-layer board variant: PCB layout and 3D CAD view* (caption; picture `work/v3_figures/figure_3_5_two_layer_board.png`)

> Each layout was then checked with the design rules check of the software, with the manufacturer’s limits entered as rules, and compared with its schematic. Table 2 gives the results. A passed check means that the copper agrees with the schematic and keeps the stated widths and distances; it says nothing about whether the circuit works. The two-layer layout is complete in the software, but six of its features lie below or outside the printed limits of the service and must be accepted in writing before the board can be made. Until then the four-layer board is the one planned for fabrication. The manufacturing files, namely the Gerber and drill files, the parts list, and the placement file, were exported only from boards that had passed both checks.

*Table 2. Computer-aided design checks of the two board layouts* (caption)

| Item | Four-layer layout | Two-layer layout |
| --- | --- | --- |
| Schematic | Revision C, 98 parts; electrical rules check: 0 errors, 0 warnings | Revision D, 91 parts; electrical rules check: 0 errors, 0 warnings |
| Copper layers | Four: signals, ground plane, analog supply plane, signals | Two: signals and a ground pour on each side |
| Converter wiring | One SPI bus, one clock line, and one synchronization line shared by the three converters | One SPI, clock, and synchronization line for each converter, driven from one controller and one clock source |
| Tracks and vias | 1,066 track segments; 239 vias with 0.3 mm holes | 1,037 track segments; 162 vias with 0.4 mm holes |
| Narrowest track and smallest clearance | 0.20 mm and 0.16 mm | 0.26 mm and 0.24 mm, both beside the USB-C receptacle |
| Design rules check | 0 unconnected, 0 errors, 4 silkscreen warnings | 0 unconnected, 0 errors, 4 silkscreen warnings |
| Board compared with schematic | 0 differences | 0 differences |
| Open before fabrication | The manufacturer’s limits and layer build-up to be confirmed on its own pages | Six points to be accepted by the service: pad and track dimensions at the USB-C receptacle, the 3.2 mm mounting holes, the 0.65 mm locating holes, the supply path through paste-plated vias, and two parts on the back |
| State | Manufacturing files exported; not fabricated | Manufacturing files exported; not fabricated |

**3.4.2 Enclosure Design** (heading)

> The enclosure was modeled in FreeCAD 1.1.4 as two printable parts: a base in which the board rests on three bosses, and a lid. Three M3 screws pass through the lid, the mounting holes of the board, and into the bosses, so that they close the case and clamp the board (Figure 3.6). Every dimension is driven from one table of named parameters, and a change of a board dimension or a wall thickness rebuilds the model. The wall follows the board outline with a gap of 1.2 mm and a thickness of 2.4 mm; with its three fixing ears the case measures 112.6 × 78.2 × 16.1 mm. The lid has pin holes over the two buttons, light holes over the three indicators, and sunk marks that give the letters of the three accelerometers and the directions of the node’s X and Y axes, so that the mounted orientation can be read and recorded on site. One base serves both board variants; the lid exists in two versions because a button and two indicators sit elsewhere on the two-layer board.

> The model was checked against the three-dimensional models of both boards exported from the layout software. The solids do not intersect, and the largest USB-C plug body clears the lid, the base, and the board by 0.55 to 0.65 mm. That clearance is too small for a printed wall, so the case is left open at the cable under one wing of the board and is therefore not sealed against rain. The parts have been neither sliced nor printed. For measurement the case must sit rigidly on the structure, because a case that can rock adds a resonance of its own to every record; the first resonance of the board in its case has been neither calculated nor measured.

*(a picture)*

*Figure 3.6. Enclosure CAD model* (caption; picture `work/v3_figures/figure_3_6_enclosure.png`)

**3.4.3 Design Simulation** (heading)

> Because no board existed when the design was fixed, three kinds of simulation were used to examine it, each for a different question. Table 3 summarizes them. None of them is a measurement, and a value that came neither from a data sheet nor from the schematic is an assumption and is stated as one.

*Table 3. Design simulations and their results* (caption)

| Simulation | Technique | Result |
| --- | --- | --- |
| S1. Gain and bandwidth from the sensor output to the converter input | Circuit simulation with ngspice, frequency domain | Gain 0.912; −3 dB at 54.5 Hz (45.7 to 66.6 Hz over component tolerance) |
| S2. Supply ripple reaching a reading | Circuit simulation, frequency domain | −31 dB at 10 Hz after the reference capacitors were raised from 1 µF to 4.7 µF; −22 dB before |
| S3. Filtering of each sensor’s supply at its 50 kHz internal clock | Circuit simulation, frequency domain | −31 dB after the series resistors were raised from 10 Ω to 100 Ω; −11 dB before |
| S4. Release of the module’s enable input at power-up | Circuit simulation, time domain | 6.1 ms after the supply, against a required minimum of 50 µs |
| S5. Leakage between the axes through the shared reference | Circuit simulation, frequency domain | −57 dB, below the sensor’s own cross-axis sensitivity |
| S6. Vibration above the band folding into it | Calculation of the three filters in series | At least −88 dB for anything that can fold into 0.1 to 20 Hz |
| S7. Recovery of known frequencies from a noisy record | Numerical experiment: ten minutes of an invented three-mode vibration with data-sheet noise | 2.40, 6.80, and 11.50 Hz read back as 2.42, 6.81, and 11.52 Hz; modes weaker than about 0.1 mg rms are lost |
| Node simulator | The firmware’s coefficients and rules, run in a web browser on an invented signal | Session medians 11.45 to 11.46, 6.74 to 6.79, and 2.375 Hz for 11.5, 6.8, and 2.4 Hz put in; a 110 Hz tone gives a false peak at 9.83 Hz only with the firmware filter switched off |
| Simulated firmware build and simulated node in the application | The same signal model compiled into the firmware and carried in the application | The build compiles and has not been run; the application completed a simulated session on the test phone |

> Circuit simulation. Five small circuits taken from the schematic were analyzed with ngspice, the SPICE simulator supplied with KiCad, in the frequency domain or in the time domain. The simulated path from the sensor output to the converter input has a gain of 0.912 and its −3 dB point at 54.5 Hz, between 45.7 and 66.6 Hz over the tolerances of the sensor’s output resistance and the capacitor; the gain is a fixed scale factor that the +1 g and −1 g calibration removes (Figure 3.7a). Two of the simulations changed the design before layout. The capacitor on each mid-supply reference was raised from 1 µF to 4.7 µF, which lowered the simulated leakage of supply ripple into a reading at 10 Hz from −22 dB to −31 dB, and the series resistor of each sensor’s supply filter was raised from 10 Ω to 100 Ω, which raised the simulated attenuation at the sensor’s 50 kHz internal clock from 11 dB to 31 dB.

*(a picture)*

*Figure 3.7. Simulated signal path and calculated anti-alias protection* (caption; picture `work/v3_figures/figure_3_7_signal_chain_simulation.png`)

> Numerical simulation of the signal chain. The protection against aliasing was calculated from the three filters in series: the analog filter, the converter’s own digital filter, and the 352-coefficient filter of the firmware. Anything that can fold into the band from 0.1 to 20 Hz when the data are reduced to 100.16 samples per second is attenuated by at least 88 dB (Figure 3.7b). This calculation fixed the sampling plan of Section 3.4, which converts at 3,906.25 samples per second and reduces the rate in firmware instead of setting the converter to its slowest rate. A numerical experiment then passed an invented vibration of three modes at 2.40, 6.80, and 11.50 Hz, with the noise density of the sensor’s data sheet, through a model of the chain and analyzed ten minutes of the result. With mode amplitudes of 2.0, 1.0, and 0.5 mg rms the three frequencies were read back within 0.02 Hz on an X or Y axis; with amplitudes ten times smaller the third mode was lost in the noise (Figure 3.8). The experiment indicates the smallest vibration the design can be expected to resolve, about 0.1 mg rms for a mode in ten minutes. It does not show that the board works.

*(a picture)*

*Figure 3.8. Numerical experiment: spectra of simulated 10-minute records* (caption; picture `work/v3_figures/figure_3_8_numerical_experiment.png`)

> Simulation of the whole node. A simulator program runs in a web browser on a personal computer. It generates the invented vibration at the converters’ rate and passes it through the firmware’s own filter coefficients, sampling rates, window, peak-selection rule, and session logic, which a script reads from the firmware source. It serves the result through the same web routes as the node, so that the node’s dashboard and the mobile application run on it unchanged (Figure 3.9). In a simulated 600-second session the medians were 11.45 to 11.46 Hz, 6.74 to 6.79 Hz, and 2.375 Hz for 11.5, 6.8, and 2.4 Hz put in. A test tone of 110 Hz appeared as a false peak at 9.83 Hz when the firmware filter was switched off and did not appear when it was on. The same signal model is compiled into a simulated build of the firmware, in which it takes the place of the converter driver so that the rest of the firmware can be exercised on a bare ESP32-S3 module, and it is carried in the mobile application, which uses it when no node answers. The simulated build compiles and has not yet been run. The simulator computes in JavaScript with double precision and the firmware in C++ with single precision, so agreement between them does not test the compiled firmware. Records made by any of the three are labeled as simulated and are kept apart from measured records.

*(a picture)*

*Figure 3.9. Node simulator after a simulated 10-minute session* (caption; picture `work/v3_figures/figure_3_9_system_simulator.png`)

**3.4.4 Concept Prototype with Bought Modules** (heading)

> To try the method before the fabricated board is available, a second and simpler board was prepared for etching by hand on one copper layer. It carries an ESP32-S3 SuperMini module and three GY-61 modules, each of which holds one ADXL335 with its filter capacitors, and it reads the nine axis outputs with the microcontroller’s own 12-bit converter. Its pads measure 2.4 × 1.8 mm and its design rules ask for tracks of 1.0 mm or wider, the narrowest the researcher reports having etched. The schematic passed the electrical rules check, and the parts were placed with their three-dimensional models (Figure 3.10); the outline and the routing are left to hand layout. The model of the microcontroller module in Figure 3.10 is a file shared in the public library of EasyEDA by the user shadowtechdefender.

*(a picture)*

*Figure 3.10. Concept prototype with bought modules: 3D CAD view* (caption; picture `work/v3_figures/figure_3_10_concept_prototype.png`)

> The prototype differs from the instrument in ways that matter. Its converter resolves about 2.3 mg per step, against about 0.5 µg for the 24-bit converters; its nine channels are converted one after another and not at the same instants; and its module has 2 MB of working memory against 8 MB, so that it analyzes one 60-second window at a time and does not keep the raw record of a session. It is therefore a test of the concept, of the firmware logic, and of the handling of the modules, and no result from it enters the data of this study. The prototype has not been etched, and its firmware build has not been written.

**3.4.5 Companion Mobile Application** (heading)

> A companion application for Android phones, named SPAN, presents the node’s data in the field. Its pages are stored inside the application. It uses the internet only to obtain the map of a bridge once; after that the bridge and its surroundings are drawn on the phone from OpenStreetMap data, and the session functions work offline. The application shows the pinned bridge as a three-dimensional model on its mapped centre line, on which the operator marks the station of the device. It starts, follows, and saves a session through the node’s own web routes, and it keeps every finished session by bridge and station together with the descriptive indicators of Section 3.10.1 (Figure 3.11). An assistant inside the application, called VIBE, accepts typed or spoken requests to open a screen, start a session, count vehicles, or explain a displayed number. It works from fixed rules and from notes written from the project’s documents; it is not a trained language model, and it does not judge the condition of the bridge.

*(a picture)*

*Figure 3.11. Companion mobile application on the test phone* (caption; picture `work/v3_figures/figure_3_11_companion_application.png`)

> When no node answers, the application runs the simulated node of Section 3.4.3 and labels every resulting record as simulated. Version 0.2.0 was installed on one Android 14 phone, on which the bridge model, a simulated session, and the saving and display of records were exercised. It has not yet been used with a real node. The application adds no measurement: every number it shows is either received from the node or computed from the node’s session summary.

### 1.5 Chapter III: a new subsection at the end of 3.10

After paragraph 454 of version 2.

**3.10.1 Descriptive Engineering Indicators** (heading)

> For the engineer who reads a record, the companion application restates a valid session frequency in three further ways. They are restatements of the frequency and of its local baseline. They are not additional measurements, and they carry no threshold. The first is the period of vibration, the reciprocal of the frequency. The second is the shift of the session estimate \(f_i\) from the mean \(\bar{x}\) of the earlier valid sessions at the same station, given in hertz, as a percentage of that mean, and in multiples of their standard deviation \(s\):

Equation (5): \( d_i = f_i - \bar{x}, \qquad z_i = \dfrac{d_i}{s} \)

> The third is the change in stiffness to which the shift would correspond if it had no other cause. For one mode idealized as a mass \(M\) on a stiffness \(K\), the natural frequency is given by Equation (6), and a small change at constant mass gives Equation (7):

Equation (6): \( f = \dfrac{1}{2\pi}\sqrt{\dfrac{K}{M}} \)

Equation (7): \( \dfrac{\Delta K}{K} \approx 2\,\dfrac{d_i}{\bar{x}} \)

> Equation (7) holds only if the peak belongs to the same mode in both records and if mass, temperature, and traffic are comparable. A passing or parked vehicle changes the mass, and temperature changes the stiffness without any damage (Section 2.3.1). The value is therefore labeled an equivalent stiffness change and is reported with the traffic group and the conditions of the session. The application also notes whether the session frequency is of the size to be expected for the span on which the node sits and whether it lies in the frequency region of heavy vehicles’ own vibration (Section 2.2.3); both are notes on plausibility. A shift is shown only when at least three earlier valid sessions of the same station exist. None of these indicators is a load rating, a condition rating, or a statement that the bridge is safe or damaged; such judgments belong to the inspection system of the bridge owner.

### 1.6 References: after Brownjohn (2007)

After paragraph 504 of version 2.

> Brownjohn, J. M. W., Xia, P.-Q., Hao, H., & Xia, Y. (2001). Civil structure condition assessment by FE model updating: Methodology and case studies. Finite Elements in Analysis and Design, 37(10), 761–775. https://doi.org/10.1016/S0168-874X(00)00071-8

### 1.7 References: after Cantero et al. (2019)

After paragraph 507 of version 2.

> Cantieni, R. (1983). Dynamic load tests on highway bridges in Switzerland: 60 years experience of EMPA (EMPA Report No. 211). Swiss Federal Laboratories for Materials Testing and Research. https://www.dora.lib4ri.ch/empa/item/empa:16409

### 1.8 References: after International Organization for Standardization (2021)

After paragraph 541 of version 2.

> Karimi, F., Akbari, R., & Maalek, S. (2022). A simple conceptual model for estimating the first bending natural frequency of bridge superstructures. Shock and Vibration, 2022, Article 1202384. https://doi.org/10.1155/2022/1202384

### 1.9 References: after Patinio (2025)

After paragraph 569 of version 2.

> Paultre, P., Chaallal, O., & Proulx, J. (1992). Bridge dynamics and dynamic amplification factors—A review of analytical and experimental findings. Canadian Journal of Civil Engineering, 19(2), 260–278. https://doi.org/10.1139/l92-032

## 2. Changed numbers

Five paragraphs of version 2 were changed, each in one number, because seven figures and two tables now stand
before the ones they name.

| Paragraph | Old | New |
| --- | --- | --- |
| 204 (section 1.4) | "... and summarized in Figure 3.5." | "... and summarized in Figure 3.12." |
| 350 (caption) | "Table 2. Minimum field information recorded for each measurement session" | "Table 4. ..." |
| 381 (caption) | "Table 3. Vibration-acquisition protocol summary" | "Table 5. ..." |
| 403 (caption) | "Table 4. Pilot-derived traffic-group rules" | "Table 6. ..." |
| 441 (caption) | "Figure 3.5. Field Data Collection and Evaluation Flowchart" | "Figure 3.12. ..." |

No sentence of version 2 names Table 2, 3 or 4 outside its own caption, and Figure 3.5 was named once (paragraph
204): searched in the whole file.

## 3. One alignment corrected

Paragraph 342, "Figure 3.4 shows the firmware's session control and window processing ...", was centred and had
no first-line indent, alone among the paragraphs of running text. It is so in the defended draft too. It is now
set like the other paragraphs. Its words are unchanged.

## 4. Lists and contents

| Part | Change |
| --- | --- |
| Table of contents | Recalculated by Word: seven new entries (2.2.3, 3.4.1 to 3.4.5, 3.10.1), and the page numbers of everything after page 11 |
| List of Tables | Entries 2 to 4 renumbered 4 to 6; two new entries; every page number set from the PDF; two of the four spare lines removed |
| List of Figures | Entry 3.5 renumbered 3.12; seven new entries; every page number set from the PDF; the seven spare lines removed |

Checked against the PDF: all 63 contents entries, all 6 table entries and all 14 figure entries stand on the page
the lists give.

## 5. Size

| | Version 2 | Version 3 |
| --- | --- | --- |
| Pages | 80 | 96 |
| Words (Word's count) | 15,384 | 19,058 |
| Figures | 7 | 14 |
| Tables | 4 | 6 |
| Numbered equations | 4 | 7 |
| Reference entries | 102 | 106 |

## 6. How it was made

`work/build_v3.py` reads version 2, inserts the new paragraphs, tables, equations and pictures as XML written in
the forms the paper already uses (the same paragraph settings, the table format of Table 1, the equation layout
of Equations (1) to (4), the caption forms), and writes version 3. `work/export_pdf_v3.ps1` has Word recalculate
the contents and export the PDF. The page numbers of the two lists are in `work/v3_list_pages.json`, read from
the PDF after a first export. Version 2 was not modified: it has the size and time stamp it had before (3,860,094 bytes, 2026-11-28 16:22).
