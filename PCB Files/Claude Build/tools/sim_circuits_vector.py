# Circuit simulations for "Claude Build" schematic revision C, run with KiCad's own ngspice.
#
# This file runs INSIDE Vector's kicad_script tool (file mode): it uses workspace.simulator(), which is
# KiCad's ngspice library, and the text() helper. It is not a standalone program.
# Before exec(): set PROJECT_DIR (str).
#
# It writes, into docs/simulations/:
#   s1 ... s5 netlists (*.cir), the curves (*.csv) and circuit_sim_summary.json
# The graphs are drawn from those CSV files by tools/sim_signal_chain.py (ordinary Python).
#
# Component values are the ones on the published schematic. Where a value is NOT from the schematic or a
# datasheet it is marked ASSUMED.

import csv
import json
import math
from pathlib import Path

sim_folder = Path(PROJECT_DIR) / "docs" / "simulations"
sim_folder.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------------------------------
# Values
# ---------------------------------------------------------------------------------------------------
R_FILT = 32e3            # ADXL335 internal output resistor, +/-15 % (datasheet table 1)
C_X = 100e-9             # C13.. : 100 nF C0G, 5 %
F_CLK = 8.0e6            # ADC master clock planned in firmware (80 MHz / 10)
R_IN = 330e3 * 4.096e6 / (F_CLK / 2)   # ADS131M04 input impedance, datasheet equation 4
R_DIV = 1e3              # R12 = R13 = 1 k
C_MID_REV_B = 1e-6       # C16 before this revision
C_MID = 4.7e-6           # C16 now
C_MID_DERATED = 4.3e-6   # ASSUMED: a 4.7 uF X5R 0603 loses about 8 % at 1.65 V bias
R_VS_REV_B = 10.0        # R11 before this revision
R_VS = 100.0             # R11 now
SENSOR_CURRENT = 350e-6  # ADXL335 supply current at 3 V (datasheet table 1)


def run_ac(netlist, nodes, start=0.01, stop=20e6, points=100):
    with workspace.simulator() as sim:
        sim.circuit(netlist)
        sim.command(f"ac dec {points} {start} {stop}")
        frequency = [abs(value) for value in sim.vector("frequency").values]
        curves = {node: list(sim.vector(f"v({node})").values) for node in nodes}
    return frequency, curves


def run_tran(netlist, nodes, step, stop):
    with workspace.simulator() as sim:
        sim.circuit(netlist)
        sim.command(f"tran {step} {stop}")
        time = [abs(value) for value in sim.vector("time").values]
        curves = {node: [value.real if isinstance(value, complex) else value for value in sim.vector(f"v({node})").values]
                  for node in nodes}
    return time, curves


def nearest(frequency, values, target):
    index = min(range(len(frequency)), key=lambda i: abs(math.log(frequency[i] / target)))
    return values[index]


def corner_frequency(frequency, gain):
    level = gain[0] / math.sqrt(2)
    for f_low, f_high, g_low, g_high in zip(frequency, frequency[1:], gain, gain[1:]):
        if g_low >= level > g_high:
            return f_low + (f_high - f_low) * (g_low - level) / (g_low - g_high)
    return None


def db(value):
    return round(20 * math.log10(max(value, 1e-15)), 2)


def save_netlist(name, netlist):
    (sim_folder / f"{name}.cir").write_text(netlist + "\n", encoding="utf-8")


def save_csv(name, header, columns):
    with (sim_folder / f"{name}.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        for row in zip(*columns):
            writer.writerow([f"{value:.6g}" for value in row])


summary = {"schematicRevision": "C", "engine": "ngspice through KiCad workspace.simulator()", "clockHz": F_CLK,
           "adcInputImpedanceOhm": round(R_IN, 1)}

# ---------------------------------------------------------------------------------------------------
# S1 - signal path: sensor output -> 32 k + 100 nF -> ADC differential input (AINxP - AINxN)
# ---------------------------------------------------------------------------------------------------
def signal_path(r_filt=R_FILT, c_x=C_X, r_in=R_IN, c_mid=C_MID, r_vs=R_VS, drive="sensor"):
    sensor_ac = "AC 1" if drive == "sensor" else "AC 0"
    supply_ac = "AC 1" if drive == "supply" else "AC 0"
    return f"""* S1/S2 one ADXL335 axis into one ADS131M04 channel (schematic rev C)
* drive = {drive}
VA va 0 DC 3.3 {supply_ac}
* sensor supply filter R11 + C11 || C12
R11 va vs {r_vs}
C11 vs 0 1.1u
* the sensor: zero-g level = VS/2 (ratiometric), acceleration signal V1 on top of it
E1 half 0 vs 0 0.5
V1 src half DC 0 {sensor_ac}
* internal output resistor and the external band-limit capacitor
RFILT src p {r_filt}
CX p 0 {c_x}
* ADS131M04 differential input impedance between AINxP (p) and AINxN (n)
RIN p n {r_in}
* mid-supply reference R12 / R13 / C16
R12 va n {R_DIV}
R13 n 0 {R_DIV}
C16 n 0 {c_mid}
.end"""


s1_cases = {
    "nominal": dict(),
    "rfilt_minus15_cx_minus5": dict(r_filt=R_FILT * 0.85, c_x=C_X * 0.95),
    "rfilt_plus15_cx_plus5": dict(r_filt=R_FILT * 1.15, c_x=C_X * 1.05),
    "no_adc_load": dict(r_in=1e12),
    "clock_4MHz_low_power_mode": dict(r_in=330e3 * 4.096e6 / 2.0e6),
}
save_netlist("s1_signal_path", signal_path())
s1_columns, s1_summary = [], {}
for label, arguments in s1_cases.items():
    frequency, curves = run_ac(signal_path(**arguments), ["p", "n"])
    gain = [abs(a - b) for a, b in zip(curves["p"], curves["n"])]
    if not s1_columns:
        s1_columns.append(frequency)
    s1_columns.append(gain)
    s1_summary[label] = {
        "dcGain": round(gain[0], 4),
        "minus3dB_Hz": round(corner_frequency(frequency, gain), 2),
        "relativeGain": {f"{f:g} Hz": round(nearest(frequency, gain, f) / gain[0], 4) for f in (1, 2, 5, 10, 20, 30, 50)},
        "dB_rel_dc": {f"{f:g} Hz": db(nearest(frequency, gain, f) / gain[0]) for f in (122.07, 224.14, 1953.1, 3906.25, 4.0e6)},
    }
save_csv("s1_signal_path", ["frequency_Hz"] + [f"gain_{label}" for label in s1_cases], s1_columns)
summary["S1_signal_path"] = s1_summary

# ---------------------------------------------------------------------------------------------------
# S2 - supply noise on +3.3VA seen at the ADC differential input (1 V AC on the rail)
# ---------------------------------------------------------------------------------------------------
s2_cases = {
    "revB_C16_1uF_R11_10R": dict(c_mid=C_MID_REV_B, r_vs=R_VS_REV_B),
    "revC_C16_4u7": dict(c_mid=C_MID),
    "revC_C16_4u3_derated": dict(c_mid=C_MID_DERATED),
    "revC_rfilt_minus15": dict(c_mid=C_MID, r_filt=R_FILT * 0.85),
    "revC_rfilt_plus15": dict(c_mid=C_MID, r_filt=R_FILT * 1.15),
    "no_reference_tracking": dict(c_mid=1.0),          # reference frozen: shows what the divider buys
}
save_netlist("s2_supply_rejection", signal_path(drive="supply"))
s2_columns, s2_summary = [], {}
for label, arguments in s2_cases.items():
    frequency, curves = run_ac(signal_path(drive="supply", **arguments), ["p", "n"], stop=1e5)
    gain = [abs(a - b) for a, b in zip(curves["p"], curves["n"])]
    if not s2_columns:
        s2_columns.append(frequency)
    s2_columns.append(gain)
    s2_summary[label] = {f"{f:g} Hz": db(nearest(frequency, gain, f)) for f in (0.1, 1, 2, 5, 10, 20, 50)}
save_csv("s2_supply_rejection", ["frequency_Hz"] + [f"gain_{label}" for label in s2_cases], s2_columns)
summary["S2_supply_noise_to_adc_input_dB"] = s2_summary

# ---------------------------------------------------------------------------------------------------
# S3 - sensor supply filter: +3.3VA -> R11 -> C11 || C12 -> VS
# Capacitor parasitics are ASSUMED typical 0402 values, not datasheet figures.
# ---------------------------------------------------------------------------------------------------
def supply_filter(r_vs, parasitics=True):
    esl, esr_1u, esr_100n = ("0.4n", "15m", "30m") if parasitics else ("1f", "1u", "1u")
    return f"""* S3 sensor supply filter (schematic rev C), R11 = {r_vs} ohm
* ASSUMED parasitics: ESL {esl}, ESR {esr_1u} (1 uF), ESR {esr_100n} (100 nF)
VA va 0 DC 3.3 AC 1
R11 va vs {r_vs}
C11 vs a1 1u
L11 a1 a2 {esl}
RC11 a2 0 {esr_1u}
C12 vs b1 100n
L12 b1 b2 {esl}
RC12 b2 0 {esr_100n}
I1 vs 0 DC {SENSOR_CURRENT}
.end"""


s3_cases = {
    "revB_10R": dict(r_vs=R_VS_REV_B),
    "revC_100R": dict(r_vs=R_VS),
    "revC_100R_ideal_capacitors": dict(r_vs=R_VS, parasitics=False),
}
save_netlist("s3_sensor_supply_filter", supply_filter(R_VS))
s3_columns, s3_summary = [], {}
for label, arguments in s3_cases.items():
    frequency, curves = run_ac(supply_filter(**arguments), ["vs"], start=10, stop=100e6)
    gain = [abs(value) for value in curves["vs"]]
    if not s3_columns:
        s3_columns.append(frequency)
    s3_columns.append(gain)
    s3_summary[label] = {
        "minus3dB_Hz": round(corner_frequency(frequency, gain), 1),
        "dB": {f"{f:g} Hz": db(nearest(frequency, gain, f)) for f in (50, 1e3, 50e3, 100e3, 1e6, 4e6, 8e6)},
    }
save_csv("s3_sensor_supply_filter", ["frequency_Hz"] + [f"gain_{label}" for label in s3_cases], s3_columns)
s3_summary["staticDrop_mV"] = {"revB_10R": round(R_VS_REV_B * SENSOR_CURRENT * 1e3, 2), "revC_100R": round(R_VS * SENSOR_CURRENT * 1e3, 2)}
summary["S3_sensor_supply_filter"] = s3_summary

# ---------------------------------------------------------------------------------------------------
# S4 - EN (reset) delay at power-up: R6 + C5, rail ASSUMED to rise in 0.2 ms
# ---------------------------------------------------------------------------------------------------
def enable_delay(r_pull):
    return f"""* S4 ESP32-S3 EN delay (schematic rev C: R6 = 4.3 k, C5 = 1 uF)
* ASSUMED: the +3.3V rail rises linearly in 0.2 ms
V33 v33 0 PWL(0 0 0.2m 3.3)
R6 v33 en {r_pull}
C5 en 0 1u
.end"""


save_netlist("s4_en_delay", enable_delay(4.3e3))
threshold = 0.75 * 3.3           # VIH_nRST, module datasheet table 6-3
s4_columns, s4_summary = [], {}
for label, r_pull in (("R6_4k3_as_drawn", 4.3e3), ("R6_10k_datasheet_example", 10e3)):
    time, curves = run_tran(enable_delay(r_pull), ["v33", "en"], "20u", "40m")
    crossing = next((t for t, v in zip(time, curves["en"]) if v >= threshold), None)
    rail_ready = next((t for t, v in zip(time, curves["v33"]) if v >= 3.0), None)
    s4_summary[label] = {
        "timeConstant_ms": round(r_pull * 1e-6 * 1e3, 2),
        "EN_reaches_0p75VDD_ms": round(crossing * 1e3, 2),
        "rail_reaches_3V0_ms": round(rail_ready * 1e3, 3),
        "marginAfterRail_ms": round((crossing - rail_ready) * 1e3, 2),
    }
    s4_columns.append((label, time, curves["en"], curves["v33"]))
with (sim_folder / "s4_en_delay.csv").open("w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle)
    writer.writerow(["case", "time_s", "v_en", "v_3v3"])
    for label, time, en, rail in s4_columns:
        for t, a, b in zip(time, en, rail):
            writer.writerow([label, f"{t:.6g}", f"{a:.6g}", f"{b:.6g}"])
s4_summary["requirement"] = "module datasheet table 4-6: rails stable at least 50 us before EN goes high; VIH_nRST = 0.75 x VDD (table 6-3)"
summary["S4_en_delay"] = s4_summary

# ---------------------------------------------------------------------------------------------------
# S5 - crosstalk between the three axes of one sensor through the shared reference VMID
# ---------------------------------------------------------------------------------------------------
def crosstalk(c_mid=C_MID):
    return f"""* S5 three channels of one ADS131M04 sharing VMID; only the X axis is driven
VA va 0 DC 3.3
E1 half 0 va 0 0.5
VX sx half DC 0 AC 1
VY sy half DC 0 AC 0
VZ sz half DC 0 AC 0
RX sx px {R_FILT}
CX px 0 {C_X}
RINX px n {R_IN}
RY sy py {R_FILT}
CY py 0 {C_X}
RINY py n {R_IN}
RZ sz pz {R_FILT}
CZ pz 0 {C_X}
RINZ pz n {R_IN}
R12 va n {R_DIV}
R13 n 0 {R_DIV}
C16 n 0 {c_mid}
.end"""


save_netlist("s5_axis_crosstalk", crosstalk())
frequency, curves = run_ac(crosstalk(), ["px", "py", "n"], stop=1e4)
x_reading = [abs(a - b) for a, b in zip(curves["px"], curves["n"])]
y_reading = [abs(a - b) for a, b in zip(curves["py"], curves["n"])]
ratio = [y / x for x, y in zip(x_reading, y_reading)]
save_csv("s5_axis_crosstalk", ["frequency_Hz", "x_reading", "y_reading", "y_over_x"], [frequency, x_reading, y_reading, ratio])
summary["S5_axis_crosstalk_dB"] = {f"{f:g} Hz": db(nearest(frequency, ratio, f)) for f in (0.1, 1, 10, 20, 50)}
summary["S5_note"] = "ADXL335 own cross-axis sensitivity is +/-1 % = -40 dB (datasheet table 1)"

(sim_folder / "circuit_sim_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
text(summary)
