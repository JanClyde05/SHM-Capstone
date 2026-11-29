# 06 - Simulations and calculations (schematic revision C)

Date: 2026-11-27. Author: Claude (AI assistant), working through Vector on KiCad 10.0.6.

**What this is.** Every simulation and calculation run on the revision C schematic, with its circuit, its
assumptions, its numbers and its graph. **What it is not:** none of this is a measurement. No board has been
built, no firmware exists for this board, and nothing here has been checked on a bridge. A value that does not
come from a datasheet or from the schematic is marked **ASSUMED**.

## How to run them again

| Step | Script | Runs in | Writes |
| --- | --- | --- | --- |
| 1. Circuit simulations S1-S5 | `tools/sim_circuits_vector.py` | Vector's KiCad tool (it uses KiCad's own ngspice) | `docs/simulations/s1...s5 *.cir` (netlists), `*.csv` (curves), `circuit_sim_summary.json` |
| 2. Graphs, calculations, S6 and S7 | `tools/sim_signal_chain.py` | ordinary Python 3 with numpy, scipy, matplotlib: `python tools/sim_signal_chain.py` | `docs/figures/s1...s7 *.png`, `docs/simulations/calculations.json`, `s7_synthetic_experiment.json`, `s7_synthetic_spectra.csv` |

Step-by-step instructions, with what to install and what each command prints, are in
`08_HOW_TO_RUN_THE_SIMULATIONS.md`.

Versions used: KiCad 10.0.6 (ngspice as shipped with it), Python 3.13.11, numpy 2.5.4, scipy 1.18.0,
matplotlib 3.11.1. The random numbers in S7 use a fixed seed, so the same figures come out again.

## Summary

| ID | Question | Method | Answer | What it changed |
| --- | --- | --- | --- | --- |
| S1 | What does the ADC see of the sensor signal? | ngspice AC | gain 0.912 at DC, -3 dB at 54.5 Hz (45.7 to 66.6 Hz over tolerance) | nothing; the gain is a calibration constant |
| S2 | How much supply noise leaks into the reading? | ngspice AC | -22 dB at 10 Hz before, **-31 dB** now | **C16, C26, C36: 1 uF to 4.7 uF** |
| S3 | How well is the sensor's supply filtered? | ngspice AC | -11 dB at 50 kHz before, **-31 dB** now | **R11, R21, R31: 10 ohm to 100 ohm** |
| S4 | Does reset release late enough at power-up? | ngspice transient | 6.1 ms after power, against a 50 us minimum | nothing; R6 = 4.3 k confirmed |
| S5 | Do the three axes leak into each other through the shared reference? | ngspice AC | -57 dB, below the sensor's own -40 dB | nothing |
| S6 | Can out-of-band vibration fold into the band? | formula | at least -88 dB for anything that folds into 0.1 to 20 Hz | set the firmware: read at 3906.25 SPS, filter, keep one sample in 39 (100.16 SPS) |
| S7 | Do the frequencies come back out of a noisy record? | numerical experiment | 2.40 / 6.80 / 11.50 Hz put in, 2.42 / 6.81 / 11.52 Hz read back | shows the limit: modes weaker than about 0.1 mg rms are lost |

---

## S1 - Signal path: sensor output to ADC input

**Question.** The ADXL335 output comes through an internal 32 kΩ resistor. The ADS131M04 input is not an
open circuit. What gain and bandwidth result?

**Circuit** (`docs/simulations/s1_signal_path.cir`). One axis: the sensor as a source behind 32 kΩ, the
100 nF capacitor to ground, the ADC as a resistor between its two inputs, and the reference divider
(1 kΩ, 1 kΩ, 4.7 µF) on the negative input. The output is the voltage between the ADC's two inputs.

**Where the values come from.** 32 kΩ ±15 %: ADXL335 datasheet p.3. ADC input:
\(330\,k\Omega \times 4.096\,MHz / f_{MOD}\) (ADS131M04 datasheet p.19, equation 4) with
\(f_{MOD} = f_{CLKIN}/2 = 4.000\) MHz, which gives 337.9 kΩ. The same datasheet's table on p.7 says 300 kΩ
typical; with that value the gain would be 0.902 instead of 0.912. Neither figure is guaranteed.

| Case | Gain at DC | -3 dB | at 1 Hz | 5 Hz | 10 Hz | 20 Hz | 50 Hz |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nominal | 0.9123 | 54.5 Hz | 0.9998 | 0.9958 | 0.9835 | 0.9389 | 0.7357 |
| RFILT -15 %, C -5 % | 0.9242 | 66.6 Hz | 0.9999 | 0.9972 | 0.9889 | 0.9579 | 0.7989 |
| RFILT +15 %, C +5 % | 0.9006 | 45.7 Hz | 0.9998 | 0.9940 | 0.9768 | 0.9163 | 0.6735 |
| No ADC load (the datasheet formula) | 1.0000 | 49.7 Hz | 0.9998 | 0.9950 | 0.9804 | 0.9280 | 0.7041 |
| 4 MHz clock (ADC low-power mode) | 0.9541 | 52.1 Hz | 0.9998 | 0.9954 | 0.9821 | 0.9338 | 0.7205 |

The columns from 1 Hz on are relative to each row's own DC gain. Nominal attenuation further out: -7.9 dB at
122 Hz, -12.5 dB at 224 Hz, -31.1 dB at 1953 Hz, -37.1 dB at 3906 Hz, -97.3 dB at 4 MHz.
By formula the nominal corner is \(1/(2\pi\,(R_{FILT} \parallel R_{IN})\,C) = 54.44\) Hz; the simulation's
54.5 Hz is the same value within its frequency step. S6 and S7 use the formula.

![S1 signal path response](figures/s1_signal_path_response.png)

**Reading.**
- The ADC loads the sensor: the reading is about 9 % low at all frequencies. That is a fixed scale factor,
  found by a +1 g / -1 g flip of the board, together with the sensor's own ±10 % sensitivity tolerance.
- The filter also takes 1.6 % off at 10 Hz and 6 % off at 20 Hz. It changes the height of a spectral peak, not
  its frequency: the slope is 0.33 % per Hz at 10 Hz, which moves a 0.2 Hz wide peak by about
  \(0.0033 \times 0.1^2 = 0.00003\) Hz.
- Running the ADC from a 4 MHz clock halves the loading error. It is a firmware choice.

**Limits.** The sensor's own response (flat to 1.6 kHz on X and Y, 550 Hz on Z, datasheet p.3) is not modelled;
it is flat over the band shown. The ADC input is really a switched capacitor, modelled here as its average
resistance.

---

## S2 - Supply noise reaching the reading

**Question.** The sensor's zero-g output is half its supply (datasheet p.12: "ratiometric"). The ADC measures
each axis against a mid-supply reference, so that a change of the supply moves both sides together and cancels.
How well does it cancel inside the band?

**Circuit** (`s2_supply_rejection.cir`). The S1 circuit with 1 V AC on the +3.3VA rail and no acceleration
signal. The sensor's zero-g level follows its supply pin; the reference follows the rail through its divider.

| Volts at the ADC input per volt on the rail (dB) | 0.1 Hz | 1 Hz | 2 Hz | 5 Hz | 10 Hz | 20 Hz | 50 Hz |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| If the ADC read against a fixed voltage | -6.8 | -6.8 | -6.8 | -6.8 | -7.0 | -7.4 | -9.5 |
| Before: C16 = 1 µF | -62.2 | -42.2 | -36.2 | -28.2 | -22.3 | -16.8 | -11.0 |
| **Revision C: C16 = 4.7 µF** | -71.2 | -51.2 | -45.2 | -37.3 | **-31.4** | -26.1 | -21.7 |
| Revision C, capacitor at 4.3 µF (ASSUMED loss at 1.65 V bias) | -69.6 | -49.6 | -43.6 | -35.6 | -29.8 | -24.4 | -19.8 |
| Revision C, RFILT -15 % | -77.1 | -57.1 | -51.1 | -43.2 | -37.3 | -31.9 | -27.0 |
| Revision C, RFILT +15 % | -67.8 | -47.8 | -41.8 | -33.9 | -28.1 | -22.9 | -18.9 |

![S2 supply rejection](figures/s2_supply_rejection.png)

**Reading.** The cancellation is perfect only at DC. With C16 = 1 µF the reference followed a supply change
in 0.5 ms (500 Ω × 1 µF) while the filtered sensor output took 2.9 ms (29 kΩ × 100 nF), so in between the two
disagreed. With 4.7 µF the reference takes 2.35 ms and the two move together: 9 dB less leakage at 10 Hz.
The sensor's ±15 % resistor tolerance now sets the limit, not the capacitor.

In numbers, at 10 Hz: 1 mV of ripple on +3.3VA read as 257 µg before and reads as 90 µg now
(\(1\,mV \times 10^{-31.4/20} / 297.9\,mV/g\)). The 1 mV is only a unit for the conversion: the ripple on the
real rail is not known until it is measured.

**What changed.** C16, C26, C36 from 1 µF 0402 to 4.7 µF 0603 (a value already in the owner's stock).

**Limits.** The model assumes the zero-g level is exactly half the supply at every frequency in the band. The
datasheet states this for DC ("nominally equal to VS/2"), not as a frequency response.

---

## S3 - Sensor supply filter

**Question.** The ADXL335 datasheet (p.11) warns that noise on the supply at its 50 kHz internal clock, or any
harmonic of it, causes measurement errors, and suggests a resistor of 100 Ω or less with 1 µF or more. The
three ADCs take an 8 MHz clock and share the +3.3VA rail. How much does the filter in front of each sensor
remove?

**Circuit** (`s3_sensor_supply_filter.cir`). +3.3VA, R11, then C11 (1 µF) and C12 (100 nF) to ground, sensor
drawn as a 350 µA load. Each capacitor has a series inductance of 0.4 nH and a series resistance of 15 mΩ
(1 µF) or 30 mΩ (100 nF). **These parasitics are ASSUMED typical 0402 values**, not datasheet figures, and the
board's own track inductance is not included, so above a few MHz the real filter will be worse than the curve.

| | -3 dB | 50 kHz | 100 kHz | 1 MHz | 4 MHz | 8 MHz | Voltage lost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before: R11 = 10 Ω | 14.5 kHz | -11.2 dB | -16.9 dB | -36.9 dB | -50.2 dB | -56.6 dB | 3.5 mV |
| **Revision C: R11 = 100 Ω** | 1.45 kHz | **-30.8 dB** | -36.8 dB | -56.9 dB | -70.2 dB | -76.6 dB | 35 mV |
| Revision C, ideal capacitors | 1.45 kHz | -30.8 dB | -36.8 dB | -56.8 dB | -68.8 dB | -74.8 dB | |

![S3 sensor supply filter](figures/s3_sensor_supply_filter.png)

**What changed.** R11, R21, R31 from 10 Ω to 100 Ω: 20 dB more filtering at every frequency above 1.5 kHz, at
the datasheet's own upper value. The cost is 35 mV of supply: the sensor runs from 3.265 V, its sensitivity is
1 % lower (326.5 mV/g) and its zero-g level sits 17.5 mV below the reference, a constant offset of 16 mV at
the ADC.

---

## S4 - Reset release at power-up

**Question.** The module must not leave reset before its supply is stable: at least 50 µs after the rail
settles (ESP32-S3-WROOM-1 datasheet p.16, table 4-6), and reset is released when EN passes 0.75 × VDD (p.28).
The datasheet's example values are 10 kΩ and 1 µF (p.41, "usually"); the schematic uses 4.3 kΩ and 1 µF
because that value is in stock in 0402.

**Circuit** (`s4_en_delay.cir`). A 3.3 V rail that rises in 0.2 ms (**ASSUMED**; the regulator's start-up time is
20 µs with no load, AP2112 datasheet p.4), R6, C5.

| | Time constant | EN reaches 0.75 × VDD | Margin after the rail reaches 3.0 V |
| --- | ---: | ---: | ---: |
| R6 = 4.3 kΩ (as drawn) | 4.3 ms | 6.07 ms | 5.88 ms |
| 10 kΩ (datasheet example) | 10.0 ms | 13.97 ms | 13.78 ms |

![S4 EN delay](figures/s4_en_delay.png)

**Reading.** 5.9 ms is 118 times the 50 µs minimum. By formula, \(t = RC\,\ln 4 = 5.96\) ms.

---

## S5 - Crosstalk between axes through the shared reference

**Question.** The three axes of one sensor are measured against the same VMID node. The ADC draws a small
current from that node for each channel. Does a signal on X show up on Y?

**Circuit** (`s5_axis_crosstalk.cir`). Three S1 channels sharing one divider, only X driven.

| Y reading relative to X | 0.1 Hz | 1 Hz | 10 Hz | 20 Hz | 50 Hz |
| --- | ---: | ---: | ---: | ---: | ---: |
| | -57.4 dB | -57.4 dB | -57.5 dB | -57.7 dB | -58.9 dB |

![S5 axis crosstalk](figures/s5_axis_crosstalk.png)

**Reading.** 0.13 % of X appears on Y and Z. The sensor's own cross-axis sensitivity is ±1 % (-40 dB,
datasheet p.3), seven times larger. No change. A larger divider resistance would make this worse; 1 kΩ + 1 kΩ
is kept.

---

## S6 - Anti-alias protection of the whole chain

**Question.** Sampling folds anything above half the sample rate back into the band. What protects the
0.1 to 20 Hz band?

**Method.** A formula, not a circuit simulation. Three filters in a row:
1. the analog filter of S1 (single pole at 54.4 Hz);
2. the ADC's own digital filter at an oversampling ratio of 1024, taken as a standard sinc3 response,
   \(\left|\sin(\pi f\,OSR/f_{MOD}) / (OSR\,\sin(\pi f/f_{MOD}))\right|^3\). The datasheet (p.22) says the
   filter is sinc3 at this setting, with notches at multiples of the data rate and a response that repeats at
   multiples of \(f_{MOD}\). Its own response plots were not digitised;
3. the firmware's low-pass filter followed by keeping one sample in 39: a 352-tap Kaiser-window FIR, flat within
   0.002 dB to 20 Hz and at least 83 dB down from 80.16 Hz upward (`Code Files/Claude Build/tools/make_decimator.py`
   designs it, `firmware/SHM_Claude/decimator_coeffs.h` holds it). The firmware is written and compiles; **it has
   not run on a board.** The first version of this section assumed a divide by 16 to 244.14 SPS; see the note below.

| Frequency that would fold onto 20 Hz | Analog | Digital | Total |
| --- | ---: | ---: | ---: |
| 80.16 Hz (at the firmware's divide by 39) | -5.0 dB | -92.1 dB (FIR) | -97.1 dB |
| 3886.25 Hz (at the ADC's output rate) | -37.1 dB | -137.3 dB (sinc3) | -174 dB |
| Near 4 MHz (the modulator rate, where the digital filter does not help) | -97.3 dB | 0 | -97.3 dB |
| Loss inside the band, at 20 Hz | -0.55 dB | -0.001 dB | |

Over the whole 0.1 to 20 Hz band: everything that can fold in at the firmware's divide by 39 lies at 80.16 Hz or
above, where the FIR gives at least 83 dB and the analog filter at least 5 dB, so at least -88 dB together;
-174 dB at the ADC's output rate; -97 dB near the modulator rate.

> **Changed on 2026-11-28.** This section first described a plan: divide by 16 to 244.14 SPS with
> `scipy.signal.decimate`'s default filter (-83.6 dB at 224.14 Hz, -78 dB worst case). The firmware written since
> divides by 39 to 100.16 SPS, the rate the project's analysis code was built around, with its own filter.
> `tools/sim_signal_chain.py` was changed to that filter and run again; the table, the figure and S7 are from that run.

![S6 anti-alias chain](figures/s6_anti_alias_chain.png)

**Reading.** This is why the ADC is read at 3906.25 samples per second and reduced in firmware, rather than set
directly to its slowest rate of 244 SPS. At the slowest setting the ADC's last filter stage is a plain average
of 16 samples (sinc3 at 1024 followed by sinc1, datasheet p.22), which gives only 21 dB at 224 Hz: 34 dB
together with the analog filter. The firmware filter gives 97 dB at its own folding frequency and brings the rate
down to 100.16 SPS.

---

## S7 - Numerical experiment: vibration in, frequencies out

**Question.** With the sensor's real noise level, does a spectrum of the sampled data show the vibration
frequencies, and how weak can the vibration be?

**Method.** Made-up vibration, real noise level, model of this board:
- **Vibration (ASSUMED, invented for the test):** three modes at 2.40, 6.80 and 11.50 Hz with damping ratios
  of 1.5 %, 1.5 % and 2 %, each the response of a resonator to random excitation, as traffic excites a bridge.
- **Sensor noise:** white, 45 µV/√Hz on X and Y and 90 µV/√Hz on Z (datasheet p.3 and p.12: 150 and
  300 µg/√Hz at 3 V, constant in volts), which is 137.8 and 275.7 µg/√Hz at this board's 3.265 V.
- **Board:** 326.5 mV/g, the S1 filter (gain 0.912, 54.4 Hz), ADC noise of 5.35 µV rms (datasheet table 7-1,
  4 kSPS, gain 1), 3906.25 samples per second, the firmware's filter and divide by 39 to 100.16 SPS.
- **Analysis:** 10 minutes of data, Welch spectrum with 60 s segments (Hann window, half overlap, 19
  averages), so one frequency step is \(1/60 = 0.0167\) Hz. A peak counts when it stands 6 dB above its
  surroundings; its position is refined with a parabola through three points.

| Case | Put in | Read back | Error | Height above the noise | Noise floor |
| --- | --- | --- | --- | --- | ---: |
| A: 2.0 / 1.0 / 0.5 mg rms, X or Y axis | 2.40, 6.80, 11.50 Hz | 2.415, 6.813, 11.516 Hz | +0.015, +0.013, +0.016 Hz | 32.8, 23.8, 15.0 dB | 130 µg/√Hz |
| B: the same on the Z axis | 2.40, 6.80, 11.50 Hz | 2.404, 6.804, 11.399 Hz | +0.004, +0.004, -0.101 Hz | 27.7, 17.6, 8.7 dB | 258 µg/√Hz |
| C: ten times weaker, X or Y | 2.40, 6.80, 11.50 Hz | 2.398, 6.736 Hz; third not found | -0.002, -0.064 Hz | 13.6, 6.3 dB | 125 µg/√Hz |

![S7 spectra](figures/s7_synthetic_bridge_spectra.png)

![S7 time and spectrum](figures/s7_time_versus_spectrum.png)

**Reading.**
- The noise floor the analysis finds (125 to 130 µg/√Hz) matches the datasheet figure that went in
  (137.8 µg/√Hz), so the chain model adds nothing of its own.
- A mode of 0.5 mg rms or more is found within about 0.02 Hz in 10 minutes on X or Y.
- A mode of 0.1 mg rms is at the edge (6.3 dB, 0.06 Hz off); 0.05 mg rms is lost in the noise. Longer records
  lower this limit slowly: the scatter of the noise floor falls with the square root of the number of averages.
- The Z axis has twice the noise. For the weakest vibration, an X or Y axis should point along the motion.

**Limits.** The modes, their damping and their amplitudes are invented. The noise is white with the typical
datasheet density: no drift, no low-frequency (1/f) noise, no temperature effect, no interference, no effect of
how the board is fixed to the structure. A real bridge response is not stationary. This shows that the
arithmetic of the chain works; it does not show that the board works.

---

## Calculations

Source: `docs/simulations/calculations.json`, written by `tools/sim_signal_chain.py`.

| # | Quantity | Formula | Value |
| --- | --- | --- | --- |
| C1 | Sensor supply | \(3.3\,V - 100\,\Omega \times 350\,\mu A\) | 3.265 V |
| C2 | Sensitivity | \(300\,mV/g \times 3.265/3\) | 326.5 mV/g at the sensor; × 0.9123 = 297.9 mV/g at the ADC |
| C3 | Zero-g level, reference, offset | \(V_S/2\); \(3.3/2\); difference × 0.9123 | 1.6325 V; 1.650 V; -16.0 mV at the ADC (-54 mg) |
| C4 | Noise density | \(150\,\mu g/\sqrt{Hz} \times 300\,mV/g = 45\,\mu V/\sqrt{Hz}\), then ÷ 326.5 mV/g | 137.8 µg/√Hz (X, Y); 275.7 µg/√Hz (Z) |
| C5 | Sensor noise, 0 to 20 Hz | density × \(\sqrt{20}\) | 0.616 mg rms (X, Y); 1.233 mg rms (Z) |
| C6 | Sensor noise, whole filter band | density × \(\sqrt{1.6 \times 54.4}\) (datasheet p.11) | 1.286 mg rms (X, Y); 2.573 mg rms (Z) |
| C7 | ADC noise, 0 to 20 Hz | \(5.35\,\mu V \times \sqrt{20/1953}\) ÷ 297.9 mV/g | 1.8 µg rms: 340 times below the sensor |
| C8 | Thermal noise of the 32 kΩ, 0 to 20 Hz | \(\sqrt{4kTR \times 20}\) ÷ 326.5 mV/g | 0.3 µg rms |
| C9 | ADC full scale | \(1.2\,V / 0.9123 / 326.5\,mV/g\) | ±4.03 g; the sensor itself stops at ±3 g (minimum) |
| C10 | One ADC count | \(2.4\,V / 2^{24}\) | 143 nV = 0.48 µg |
| C11 | Sample rates from an 8.000 MHz clock | \(f_{CLK}/2/OSR\) | 3906.25 SPS (OSR 1024), 976.56 (4096), 244.14 (16384) |
| C12 | Time to read all three ADCs | 3 × 6 words × 24 bits at 4 MHz | 108 µs of a 256 µs sample period |
| C13 | Clock half period | \(0.5 / 8\,MHz\) | 62.5 ns (the ADC needs 49 ns, datasheet p.9) |
| C14 | Frequency step | \(1/T\) | 0.1 Hz for 10 s; 0.0167 Hz for 60 s; 0.0033 Hz for 300 s |
| C15 | Self-test pin voltage | \(3.3\,V - 4.3\,k\Omega \times 60\,\mu A\) | 3.04 V; the sensor needs 2.4 V (datasheet p.3) |
| C16 | Self-test step at the ADC | datasheet value × \((3.265/3)^3\) × 0.9123 | X -382 mV, Y +382 mV, Z +647 mV (typical) |
| C17 | Analog rail load | 3 × (3.5 + 0.4) mA + 3 × 0.35 mA + 3 × 1.65 mA | 17.7 mA |
| C18 | Analog regulator heat | \((5 - 0.18 - 3.3)\,V \times 17.7\,mA\); × 184 °C/W | 27 mW; +5 °C |
| C19 | Digital regulator heat | \((5 - 3.3)\,V \times I\); × 184 °C/W | 95 mA: 0.16 W, +30 °C. 130 mA (ASSUMED average with Wi-Fi): 0.22 W, +41 °C. 355 mA continuous: 0.60 W, +111 °C |
| C20 | LED currents | \((V - V_f)/R\), \(V_f\) = 2.0 V ASSUMED | power 0.70 mA; status and activity 1.3 mA (0.3 mA with a 3.0 V blue or white LED) |
| C21 | Current from USB | C17 + module + LEDs | about 150 mA typical, about 376 mA at the transmit peak; fuse holds 750 mA |

**Two results to keep in mind.**
- **C16 with a board lying flat:** a worst-case Z offset (±300 mV at 3 V, datasheet p.3) plus 1 g of gravity
  plus the Z self-test step comes to about 1.23 V at the ADC, just over its 1.2 V range. The Z self-test
  reading can clip in that corner case. X and Y cannot. This was already noted for revision A.
- **C19:** the digital regulator in SOT-23-5 cannot carry the 355 mA transmit peak continuously: 111 °C of rise
  on a 40 °C day is 151 °C, above its 150 °C limit (AP2112 datasheet p.3). Transmit bursts are short and the
  average is far lower, but the 184 °C/W figure is for no copper area and the real average current depends on
  firmware. Measure the regulator's temperature on the first board.

## What an earlier revision simulated

Revision A's design log (`01_DESIGN_LOG.md`, section 4) has a table from the same kind of simulation with a
300 kΩ ADC input: gain 0.902, 56 Hz, crosstalk -56 dB. Revision C's S1 and S5 replace it; the difference is the
ADC input value explained under S1.
