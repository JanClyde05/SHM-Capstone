# 08 - How the simulations were made, and how to run or make one yourself

Written 2026-11-28. The results themselves, with graphs, are in `06_SIMULATIONS_AND_CALCULATIONS.md`. This file is
the method: what ran where, what you need to repeat it, and how to add a simulation of your own.

**A simulation is not a measurement.** Every circuit below is a simplified equivalent of part of the board, with
assumed values where the datasheets give none. They show that the arithmetic of the design holds; they do not show
that a built board works.

## 1. What there is

| ID | Kind | What it models | Engine |
| --- | --- | --- | --- |
| S1 | AC sweep | one sensor axis into one ADC channel: gain and corner frequency | ngspice |
| S2 | AC sweep | supply noise reaching the reading | ngspice |
| S3 | AC sweep | the sensor's supply filter (R11 with C11 and C12) | ngspice |
| S4 | Transient | the EN pin rising after power-up (R6, C5) | ngspice |
| S5 | AC sweep | leakage between axes through the shared mid-supply reference | ngspice |
| S6 | Formula | alias protection of analog filter, ADC filter and firmware filter | Python (numpy, scipy) |
| S7 | Numerical experiment | made-up bridge vibration plus the sensor's real noise level, through the board's chain, into a spectrum | Python (numpy, scipy) |
| Simulator | A program you can watch | the same made-up vibration, sample by sample, through the firmware's own filter and frequency rule, with the node's dashboard and the phone app running on top of it | a web page on this PC (section 7) |

## 2. How I ran them

Two scripts, both in `tools/`:

1. **`tools/sim_circuits_vector.py` (S1 to S5).** Runs inside Vector's KiCad tool. That tool offers
   `workspace.simulator()`, which is the ngspice library that KiCad 10.0.6 installs for its own simulator. The script
   writes each circuit as a SPICE netlist (plain text), loads it, gives ngspice one analysis command, reads the node
   voltages back and saves:
   - the netlist: `docs/simulations/s1_signal_path.cir` ... `s5_axis_crosstalk.cir`;
   - the curves: `docs/simulations/s1...s5 *.csv`;
   - the numbers quoted in `06`: `docs/simulations/circuit_sim_summary.json`.

   The circuits are **not** taken from the KiCad schematic by KiCad's simulator: the ADXL335 and the ADS131M04 have no
   SPICE models. Each is replaced by what its datasheet says it looks like from outside: the sensor as a voltage
   source at half its supply behind 32 kΩ, the ADC input as 337.9 kΩ between its two pins.

2. **`tools/sim_signal_chain.py` (graphs for S1 to S5, all of S6 and S7, the calculation table).** Ordinary Python.
   It reads the CSV curves, draws the figures in `docs/figures/`, evaluates the filter formulas, runs the numerical
   experiment with a fixed random seed and writes `docs/simulations/calculations.json`,
   `s7_synthetic_experiment.json` and `s7_synthetic_spectra.csv`.

Versions on the day: KiCad 10.0.6, Python 3.13.11, numpy 2.5.4, scipy 1.18.0, matplotlib 3.11.1.

The analysis commands, exactly as given to ngspice:

| ID | Netlist | Command | Quantity read |
| --- | --- | --- | --- |
| S1 | `s1_signal_path.cir` | `ac dec 100 0.01 20e6` | \(V(p) - V(n)\), the voltage across the ADC input |
| S2 | `s2_supply_rejection.cir` | `ac dec 100 0.01 1e5` | \(V(p) - V(n)\) for 1 V of ripple on the supply |
| S3 | `s3_sensor_supply_filter.cir` | `ac dec 100 10 100e6` | \(V(vs)\), the sensor's supply pin |
| S4 | `s4_en_delay.cir` | `tran 20u 40m` | \(V(en)\) and \(V(v33)\) |
| S5 | `s5_axis_crosstalk.cir` | `ac dec 100 0.01 1e4` | \(V(py) - V(n)\) against \(V(px) - V(n)\) |

`ac dec 100 0.01 20e6` means: small-signal sweep, 100 points per decade, from 0.01 Hz to 20 MHz.
`tran 20u 40m` means: time simulation in steps of 20 µs up to 40 ms.

## 3. Run them yourself

### 3.1 The Python part (S6, S7, all figures): works on any PC with Python

```
cd "D:\Antigravity\Projects\SHM-Capstone\PCB Files\Claude Build"
pip install -r tools\requirements.txt
python tools\sim_signal_chain.py
```

It overwrites the PNG files in `docs\figures\` and the three result files in `docs\simulations\`. Because the random
seed is fixed, the same numbers come out each time. This was run here, most recently on 2026-11-27 after the script
was changed to the firmware's filter.

### 3.2 The circuit part (S1 to S5): three ways

**a. In Vector (what I did).** Ask Vector to "run `tools/sim_circuits_vector.py` in the KiCad tool". Nothing else to
install. Run on 2026-11-27.

**b. With ngspice itself.** Install ngspice (ngspice.sourceforge.io; on Windows unpack the zip and put its `bin`
folder on the PATH). Ready-to-run copies of the five netlists are in `docs/simulations/standalone/`: each is the
netlist plus a short `.control` block holding the analysis command and a `wrdata` line. From inside that folder:

```
cd "D:\Antigravity\Projects\SHM-Capstone\PCB Files\Claude Build\docs\simulations\standalone"
ngspice -b s1_run.cir
python ..\..\..\tools\plot_ngspice_output.py s1_data.txt --db --title "S1 signal path"
```

`ngspice -b` runs the file and writes `s1_data.txt`; the plot script draws it to `s1_data.png`. For S4 use
`--linear --labels "3.3 V rail" "EN pin"` instead of `--db`.

What was and was not checked: the command lines inside those five files (`ac ...`, `tran ...`, `wrdata ...`) were
run on 2026-11-28 through KiCad's ngspice library, and the `*_data.txt` files beside them are the output of that
run (S1: gain 0.9123, corner 54.5 Hz; S4: EN at 75 % after 6.07 ms, as in `06`). The plot script was run on two of
them. **The `ngspice` program itself is not installed on this PC, so `ngspice -b ...` as typed above was not run
here.** Run it from inside the folder: ngspice cuts a file name at a space, and the path of this project has spaces.

**c. With LTspice** (free, from Analog Devices). Open a `.cir` file from `docs/simulations/` as a netlist, add one
line before `.end`, for example `.ac dec 100 0.01 20e6` (or `.tran 20u 40m` for S4), run, and plot `V(p)-V(n)`.
Not tried here.

KiCad's own simulator window (Inspect, Simulator) is of no use for these: it simulates the schematic, and the
schematic's chips have no models.

## 4. Make one of your own

The recipe, with S2 as the example ("what if the reference capacitor C16 were 10 µF?"):

1. Copy `docs/simulations/standalone/s2_run.cir` to a new name, say `my_c16_10u_run.cir`.
2. Change the value on the line you are asking about:
   `C16 n 0 4.7e-06` becomes `C16 n 0 10e-06`.
3. Change the output name in the `wrdata` line to `my_c16_10u_data.txt`.
4. `ngspice -b my_c16_10u_run.cir`, then `python ..\..\..\tools\plot_ngspice_output.py my_c16_10u_data.txt --db`.
5. Read the curve at the frequency you care about. For supply noise at 10 Hz the present board gives -31 dB.
6. Write down next to the result: what was changed, which values are assumed, and that it is a simulation.

How to read a netlist line: `R11 va vs 100.0` is a resistor named R11 between the nodes `va` and `vs`, 100 Ω.
`C11 vs 0 1.1u` is a capacitor from `vs` to ground (node `0`). `VA va 0 DC 3.3 AC 1` is a 3.3 V source that also
carries the 1 V test signal of the AC sweep. `E1 half 0 vs 0 0.5` is a source that outputs half the voltage of node
`vs`: that is how the sensor's "zero-g level equals half the supply" is modelled. Lines starting with `*` are comments.

To model another part of the board, start from the datasheet: what does the pin look like electrically (a source
behind a resistance, a load resistance, a capacitance)? Write that, and state it as an assumption.

For a question about sampling, filtering or noise rather than a circuit (like S6 and S7), copy a function from
`tools/sim_signal_chain.py`. The parts are: `scipy.signal.freqz` for a filter's response, a random-number generator
with a fixed seed for noise, `scipy.signal.welch` for the spectrum.

## 5. What each simulation assumes

| ID | Assumed, not from a datasheet |
| --- | --- |
| S1, S2, S5 | The ADC input as a plain 337.9 kΩ resistor (the datasheet's formula at an 8 MHz clock; its table says 300 kΩ typical). The sensor's 32 kΩ output resistor at its nominal value, with ±15 % as separate runs |
| S2 | That the sensor's zero-g level follows half its supply at every frequency |
| S3 | Capacitor parasitics: 0.4 nH, 15 mΩ (1 µF) and 30 mΩ (100 nF); a constant 350 µA load |
| S4 | The 3.3 V rail rising in a straight line in 0.2 ms |
| S7 | The whole "bridge": three modes at 2.40, 6.80 and 11.50 Hz with invented damping and amplitudes; white noise only |

## 6. Files

| File | What it is |
| --- | --- |
| `tools/sim_circuits_vector.py` | S1 to S5, for Vector's KiCad tool |
| `tools/sim_signal_chain.py` | figures, S6, S7, calculations; plain Python |
| `tools/plot_ngspice_output.py` | draws a `wrdata` file; plain Python |
| `tools/requirements.txt` | the three Python packages |
| `docs/simulations/*.cir`, `*.csv`, `*.json` | netlists, curves and results of the runs quoted in `06` |
| `docs/simulations/standalone/*_run.cir`, `*_data.txt` | netlists with their analysis command inside, and their output |
| `docs/figures/s1...s7 *.png` | the graphs |
| `Code Files/Claude Build/simulator/` | the simulator of section 7 |

## 7. The simulator: the whole method running on the PC (added 2026-11-28)

S1 to S7 give curves and numbers. The simulator gives something to watch: a ten-minute session of the node, with
its ten windows filling, its spectrum, its frequency table, the firmware's own dashboard and the SPAN phone app,
all fed by a made-up vibration signal. It is in `Code Files/Claude Build/simulator/`.

**To start it:** double-click `Code Files/Claude Build/simulator/Start_Simulator.bat`. It needs Python 3 and no
packages; it serves the folder to this PC only (`http://127.0.0.1:8765/simulator/`) and opens the browser.
Without Python, open `Code Files/Claude Build/simulator/index.html` directly: the Signal lab, the filter test and
the circuit curves work from the file; the node dashboard and the SPAN app pages need the small server.

| Page | What you see |
| --- | --- |
| Signal lab | The made-up bridge (three modes you can move), a disturbance you can switch on, a session at up to 60 times real speed, the last ten seconds of samples, the spectrum of the last minute, the ten windows |
| Node dashboard | The firmware's own web dashboard (`ui_assets.h`), talking to the simulated node through the same web routes |
| SPAN app | The phone app's pages, linked to the simulated node |
| Filter test | A 110 Hz tone sampled with and without the firmware's filter: without it a false peak appears at 9.84 Hz |
| Circuit simulations | The curves of S1 to S5, read from `docs/simulations/` |

What it shares with the firmware, what it does not, and what was checked: `Code Files/Claude Build/simulator/README.md`.
The short version: the filter taps, rates, scale and axis map are read from the firmware's source files, and the
session logic is the same; but it is JavaScript on a PC, not the compiled firmware, and **nothing in it is a
measurement or a property of Buntun Bridge.**

The same made-up signal can also run on a bare ESP32-S3 module with no sensors: the firmware's simulated build
(`Code Files/Claude Build/firmware/README.md`, "Simulated build").
