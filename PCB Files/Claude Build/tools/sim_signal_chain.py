"""Signal-chain calculations and graphs for "Claude Build" (schematic revisions C and D share this analogue chain).

Ordinary Python (numpy, scipy, matplotlib). Run from anywhere:

    python tools/sim_signal_chain.py

It does three things:
  1. Calculations from datasheet numbers and schematic values  -> docs/simulations/calculations.json
  2. Graphs of the circuit simulations that tools/sim_circuits_vector.py ran in KiCad's ngspice
     (it reads docs/simulations/s1..s5 *.csv)                   -> docs/figures/s1..s5 *.png
  3. A numerical experiment: made-up bridge-like vibration plus the sensor's datasheet noise is passed
     through a model of this board (filter, ADC rate, decimation) and the frequencies are read back
     from the spectrum                                          -> docs/figures/s6, s7 *.png, s7 *.csv, *.json

Nothing here is a measurement of a real board or a real bridge. Every number that is not from a datasheet
or the schematic is marked ASSUMED.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal

PROJECT = Path(__file__).resolve().parent.parent
SIM = PROJECT / "docs" / "simulations"
FIG = PROJECT / "docs" / "figures"
SIM.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------------------------------------------
# Datasheet numbers (document, page) and schematic values
# ----------------------------------------------------------------------------------------------------
RAIL = 3.3                      # +3.3VA, AP2112K-3.3 (+/-1.5 %, AP2112 datasheet p.1)
R_VS = 100.0                    # R11/R21/R31
I_SENSOR = 350e-6               # ADXL335 supply current at 3 V (ADXL335 Rev. B p.3)
SENS_AT_3V = 0.300              # V/g at VS = 3 V, ratiometric (p.3)
NOISE_XY_AT_3V = 150e-6         # g/sqrt(Hz) at 3 V (p.3); the noise is constant in volts (p.12)
NOISE_Z_AT_3V = 300e-6
R_FILT = 32e3                   # internal output resistor, +/-15 % (p.3)
C_X = 100e-9                    # C13.. 100 nF C0G
F_CLK = 8.0e6                   # ADC clock planned in firmware: 80 MHz / 10 (ASSUMED until firmware exists)
F_MOD = F_CLK / 2               # ADS131M04 SBAS890D p.20
R_IN = 330e3 * 4.096e6 / F_MOD  # ADC input impedance, equation 4, p.19
R_TH_MID = 500.0                # R12 || R13
C_MID = 4.7e-6                  # C16/C26/C36
V_REF = 1.2                     # ADC internal reference, full scale +/-1.2 V at gain 1 (p.19)
ADC_NOISE = {250: 1.90e-6, 500: 2.39e-6, 1000: 3.38e-6, 2000: 4.25e-6, 4000: 5.35e-6}   # V rms, gain 1, table 7-1 p.16
OSR_ADC = 1024                  # sinc3 only (p.22)
DECIMATE = 39                   # firmware FIR decimation (Code Files/Claude Build/firmware/SHM_Claude/decimator_coeffs.h)
THETA_JA = 184.0                # AP2112K SOT-23-5, degC/W, no heatsink (AP2112 p.3)
I_MODULE = {"receive": 0.095, "transmit peak 802.11b": 0.355}   # A, ESP32-S3-WROOM-1 v1.8 table 6-4 p.28

VS = RAIL - R_VS * I_SENSOR
SENS = SENS_AT_3V * VS / 3.0
NOISE_XY_V = NOISE_XY_AT_3V * SENS_AT_3V
NOISE_Z_V = NOISE_Z_AT_3V * SENS_AT_3V
DC_GAIN = R_IN / (R_IN + R_FILT + R_TH_MID)
TAU = (R_FILT * (R_IN + R_TH_MID) / (R_FILT + R_IN + R_TH_MID)) * C_X
F_CORNER = 1 / (2 * np.pi * TAU)
FS_ADC = F_MOD / OSR_ADC
FS_OUT = FS_ADC / DECIMATE


def db(value):
    return float(20 * np.log10(np.maximum(value, 1e-15)))


def sinc3(freq, osr=OSR_ADC):
    """Magnitude of the ADS131M04 sinc3 filter (three cascaded averages of `osr` modulator samples)."""
    x = np.pi * np.asarray(freq, dtype=float) / F_MOD
    denominator = osr * np.sin(x)
    safe = np.where(np.abs(denominator) < 1e-12, 1.0, denominator)
    ratio = np.where(np.abs(denominator) < 1e-12, 1.0, np.sin(osr * x) / safe)
    return np.abs(ratio) ** 3


FIR_TAPS = signal.firwin(352, 48.0, window=("kaiser", 8.0), fs=FS_ADC)          # the firmware's own low-pass, same design call


def fir_gain(freq):
    folded = np.mod(np.asarray(freq, dtype=float), FS_ADC)
    _, h = signal.freqz(FIR_TAPS, worN=2 * np.pi * folded / FS_ADC)
    return np.abs(h)


def rc_gain(freq):
    """Analog low-pass relative to its DC gain."""
    return 1 / np.sqrt(1 + (2 * np.pi * np.asarray(freq, dtype=float) * TAU) ** 2)


# ----------------------------------------------------------------------------------------------------
# 1. Calculations
# ----------------------------------------------------------------------------------------------------
def calculations():
    noise_xy = NOISE_XY_V / SENS
    noise_z = NOISE_Z_V / SENS
    band = 20.0
    i_analog = 3 * (3.5e-3 + 0.4e-3) + 3 * I_SENSOR + 3 * RAIL / 2e3
    p_u9 = (5.0 - 10.0 * i_analog - RAIL) * i_analog
    result = {
        "sensor": {
            "VS_V": round(VS, 4),
            "sensitivity_mV_per_g": round(SENS * 1e3, 1),
            "zero_g_V": round(VS / 2, 4),
            "reference_VMID_V": RAIL / 2,
            "static_offset_at_ADC_mV": round((VS / 2 - RAIL / 2) * DC_GAIN * 1e3, 1),
            "noise_density_ug_rtHz": {"X,Y": round(noise_xy * 1e6, 1), "Z": round(noise_z * 1e6, 1)},
        },
        "filter": {
            "formula": "f = 1 / (2 pi (RFILT || RIN) C),  gain = RIN / (RIN + RFILT + 500 ohm)",
            "ADC_input_impedance_kohm": round(R_IN / 1e3, 1),
            "dc_gain": round(DC_GAIN, 4),
            "corner_Hz": round(F_CORNER, 2),
            "datasheet_unloaded_Hz": round(1 / (2 * np.pi * R_FILT * C_X), 2),
        },
        "range_and_resolution": {
            "ADC_full_scale_at_sensor_g": round(V_REF / DC_GAIN / SENS, 2),
            "sensor_range_g": "+/-3 minimum, +/-3.6 typical (ADXL335 p.3): the sensor, not the ADC, sets the range",
            "one_ADC_count_nV": round(2 * V_REF / 2 ** 24 * 1e9, 1),
            "one_ADC_count_ug": round(2 * V_REF / 2 ** 24 / DC_GAIN / SENS * 1e6, 2),
        },
        "noise_budget_0_to_20_Hz": {
            "formula": "rms = density x sqrt(bandwidth)",
            "sensor_XY_mg_rms": round(noise_xy * np.sqrt(band) * 1e3, 3),
            "sensor_Z_mg_rms": round(noise_z * np.sqrt(band) * 1e3, 3),
            "ADC_ug_rms": round(ADC_NOISE[4000] * np.sqrt(band / (FS_ADC / 2)) / DC_GAIN / SENS * 1e6, 2),
            "RFILT_thermal_ug_rms": round(np.sqrt(4 * 1.380649e-23 * 300 * R_FILT * band) / SENS * 1e6, 3),
            "sensor_full_filter_band_XY_mg_rms": round(noise_xy * np.sqrt(1.6 * F_CORNER) * 1e3, 3),
            "sensor_full_filter_band_Z_mg_rms": round(noise_z * np.sqrt(1.6 * F_CORNER) * 1e3, 3),
        },
        "sampling": {
            "clock_Hz": F_CLK, "modulator_Hz": F_MOD,
            "data_rates_SPS": {str(osr): F_MOD / osr for osr in (64, 128, 256, 512, 1024, 2048, 4096, 8192, 16384)},
            "ADC_rate_used_SPS": FS_ADC, "output_rate_SPS": FS_OUT, "output_nyquist_Hz": FS_OUT / 2,
            "sample_period_us": round(1e6 / FS_ADC, 1),
            "spi_bits_per_sample_all_three": 3 * 6 * 24,
            "spi_time_at_4MHz_us": round(3 * 6 * 24 / 4e6 * 1e6, 1),
            "clock_half_period_ns": round(0.5 / F_CLK * 1e9, 1),
            "frequency_resolution_Hz": {f"{t:g} s record": round(1 / t, 4) for t in (10, 30, 60, 120, 300, 600)},
        },
        "alias_protection_dB": {
            f"band folding onto 20 Hz at the firmware decimation ({FS_OUT - 20:.2f} Hz)": {
                "analog": round(db(rc_gain(FS_OUT - 20)), 1), "fir": round(db(fir_gain(np.array([FS_OUT - 20]))[0]), 1)},
            "band folding onto 20 Hz at the ADC rate (3886.25 Hz)": {
                "analog": round(db(rc_gain(FS_ADC - 20)), 1), "sinc3": round(db(sinc3(np.array([FS_ADC - 20]))[0]), 1)},
            "near the modulator frequency (4 MHz), analog filter only": round(db(rc_gain(F_MOD)), 1),
            "droop at 20 Hz": {"analog": round(db(rc_gain(20.0)), 2), "sinc3": round(db(sinc3(np.array([20.0]))[0]), 4)},
        },
        "self_test": {
            "formula": "response scales with VS cubed (ADXL335 p.12); ST pin = 3.3 V - 4.3 k x 60 uA",
            "ST_pin_V": round(3.3 - 4.3e3 * 60e-6, 2), "logic_high_needed_V": 2.4,
            "expected_change_at_ADC_mV": {axis: round(value * (VS / 3.0) ** 3 * DC_GAIN, 0)
                                          for axis, value in (("X", -325), ("Y", 325), ("Z", 550))},
        },
        "supplies": {
            "analog_rail_mA": round(i_analog * 1e3, 1),
            "U9_dissipation_mW": round(p_u9 * 1e3, 1), "U9_rise_C": round(p_u9 * THETA_JA, 1),
            "U8_formula": "P = (5 V - 3.3 V) x I,  rise = P x 184 C/W",
            "U8": {name: {"mA": round(current * 1e3), "W": round((5.0 - RAIL) * current, 3),
                          "rise_C": round((5.0 - RAIL) * current * THETA_JA, 0)}
                   for name, current in {**I_MODULE, "ASSUMED average with Wi-Fi 130 mA": 0.130}.items()},
        },
        "indicators_mA": {
            "D1 power (5 V, 4.3 k, ASSUMED Vf 2.0 V)": round((5.0 - 2.0) / 4.3e3 * 1e3, 2),
            "D2, D3 (3.3 V, 1 k, ASSUMED Vf 2.0 V)": round((3.3 - 2.0) / 1e3 * 1e3, 2),
            "D2, D3 with a blue or white LED (ASSUMED Vf 3.0 V)": round((3.3 - 3.0) / 1e3 * 1e3, 2),
        },
    }
    (SIM / "calculations.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


# ----------------------------------------------------------------------------------------------------
# 2. Graphs of the ngspice results
# ----------------------------------------------------------------------------------------------------
def read_csv(name):
    with (SIM / f"{name}.csv").open(encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    header, body = rows[0], rows[1:]
    return header, body


def columns(name):
    header, body = read_csv(name)
    data = np.array([[float(value) for value in row] for row in body])
    return {title: data[:, index] for index, title in enumerate(header)}


def plot_s1():
    data = columns("s1_signal_path")
    f = data["frequency_Hz"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 4.8))
    styles = {
        "gain_nominal": ("Nominal: 32 k, 100 nF, ADC input 338 k", "#1f77b4", "-", 2.2),
        "gain_rfilt_minus15_cx_minus5": ("RFILT -15 %, C -5 %", "#2ca02c", "--", 1.3),
        "gain_rfilt_plus15_cx_plus5": ("RFILT +15 %, C +5 %", "#d62728", "--", 1.3),
        "gain_no_adc_load": ("No ADC load (datasheet formula case)", "gray", ":", 1.5),
    }
    for key, (label, colour, style, width) in styles.items():
        left.semilogx(f, 20 * np.log10(data[key]), style, color=colour, lw=width, label=label)
        right.semilogx(f, data[key], style, color=colour, lw=width, label=label)
    left.axhline(db(data["gain_nominal"][0]) - 3.01, color="#1f77b4", lw=0.7, ls="-.")
    left.set_xlim(0.1, 1e7)
    left.set_ylim(-110, 5)
    left.set_title("S1  Sensor output to ADC input: full range")
    left.set_xlabel("Frequency (Hz)")
    left.set_ylabel("Gain (dB)")
    left.grid(True, which="both", alpha=0.25)
    left.legend(fontsize=8, loc="lower left")
    right.set_xlim(0.1, 200)
    right.set_ylim(0, 1.05)
    right.axvspan(0.1, 20, color="#2ca02c", alpha=0.08)
    right.set_title("S1  The band that matters (linear gain)")
    right.set_xlabel("Frequency (Hz)")
    right.set_ylabel("Gain (V at ADC per V from the sensor)")
    right.grid(True, which="both", alpha=0.25)
    right.annotate("0.912 at DC: the 338 k ADC input\nloads the 32 k sensor output", (0.3, 0.912), (0.25, 0.55),
                   arrowprops=dict(arrowstyle="->", color="k"), fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG / "s1_signal_path_response.png", dpi=140)
    plt.close(fig)


def plot_s2():
    data = columns("s2_supply_rejection")
    f = data["frequency_Hz"]
    fig, axis = plt.subplots(figsize=(10.5, 4.8))
    styles = {
        "gain_no_reference_tracking": ("If the ADC read against a fixed voltage (no tracking)", "gray", ":", 1.5),
        "gain_revB_C16_1uF_R11_10R": ("Before: C16 = 1 uF", "#d62728", "-", 1.6),
        "gain_revC_C16_4u7": ("Rev C: C16 = 4.7 uF", "#1f77b4", "-", 2.2),
        "gain_revC_rfilt_minus15": ("Rev C, RFILT -15 %", "#1f77b4", "--", 1.0),
        "gain_revC_rfilt_plus15": ("Rev C, RFILT +15 %", "#1f77b4", "-.", 1.0),
    }
    for key, (label, colour, style, width) in styles.items():
        axis.semilogx(f, 20 * np.log10(np.maximum(data[key], 1e-12)), style, color=colour, lw=width, label=label)
    axis.axvspan(0.1, 20, color="#2ca02c", alpha=0.08)
    axis.set_xlim(0.05, 1e4)
    axis.set_ylim(-80, 0)
    axis.set_title("S2  How much of a disturbance on +3.3VA reaches the ADC reading")
    axis.set_xlabel("Frequency of the disturbance on the analog rail (Hz)")
    axis.set_ylabel("ADC differential input per volt on the rail (dB)")
    axis.grid(True, which="both", alpha=0.25)
    axis.legend(fontsize=8.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG / "s2_supply_rejection.png", dpi=140)
    plt.close(fig)


def plot_s3():
    data = columns("s3_sensor_supply_filter")
    f = data["frequency_Hz"]
    fig, axis = plt.subplots(figsize=(10.5, 4.8))
    axis.semilogx(f, 20 * np.log10(data["gain_revB_10R"]), color="#d62728", lw=1.6, label="Before: R11 = 10 ohm")
    axis.semilogx(f, 20 * np.log10(data["gain_revC_100R"]), color="#1f77b4", lw=2.2, label="Rev C: R11 = 100 ohm")
    axis.semilogx(f, 20 * np.log10(data["gain_revC_100R_ideal_capacitors"]), color="#1f77b4", lw=1.0, ls=":",
                  label="Rev C with ideal capacitors (no ESR / ESL)")
    for x, label, y in ((50e3, "50 kHz\nsensor clock", -8), (4e6, "4 MHz\nmodulator", -22), (8e6, "8 MHz\nADC clock", -8)):
        axis.axvline(x, color="gray", ls=":", lw=1)
        axis.text(x * 1.08, y, label, fontsize=8, color="dimgray")
    axis.set_xlim(10, 1e8)
    axis.set_ylim(-90, 3)
    axis.set_title("S3  Sensor supply filter: +3.3VA to the ADXL335 VS pins (capacitor ESR and ESL are assumed)")
    axis.set_xlabel("Frequency (Hz)")
    axis.set_ylabel("VS per volt on +3.3VA (dB)")
    axis.grid(True, which="both", alpha=0.25)
    axis.legend(fontsize=8.5, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "s3_sensor_supply_filter.png", dpi=140)
    plt.close(fig)


def plot_s4():
    header, body = read_csv("s4_en_delay")
    fig, axis = plt.subplots(figsize=(10.5, 4.6))
    colours = {"R6_4k3_as_drawn": "#1f77b4", "R6_10k_datasheet_example": "#ff7f0e"}
    names = {"R6_4k3_as_drawn": "EN with R6 = 4.3 k (as drawn)", "R6_10k_datasheet_example": "EN with 10 k (datasheet example value)"}
    rail_drawn = False
    for case in colours:
        rows = [row for row in body if row[0] == case]
        t = np.array([float(row[1]) for row in rows]) * 1e3
        en = np.array([float(row[2]) for row in rows])
        rail = np.array([float(row[3]) for row in rows])
        if not rail_drawn:
            axis.plot(t, rail, color="gray", lw=1.2, label="+3.3V rail (assumed 0.2 ms rise)")
            rail_drawn = True
        axis.plot(t, en, color=colours[case], lw=2, label=names[case])
        crossing = t[np.argmax(en >= 0.75 * 3.3)]
        axis.plot([crossing], [0.75 * 3.3], "o", color=colours[case])
        axis.annotate(f"{crossing:.1f} ms", (crossing, 0.75 * 3.3), textcoords="offset points", xytext=(6, -14), fontsize=9)
    axis.axhline(0.75 * 3.3, color="k", ls="--", lw=0.8)
    axis.text(31, 0.75 * 3.3 + 0.05, "reset released above 0.75 x VDD", fontsize=8.5)
    axis.set_xlim(0, 40)
    axis.set_ylim(0, 3.5)
    axis.set_title("S4  Power-up: the EN pin follows the supply through R6 and C5")
    axis.set_xlabel("Time after power is applied (ms)")
    axis.set_ylabel("Volts")
    axis.grid(True, alpha=0.25)
    axis.legend(fontsize=8.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG / "s4_en_delay.png", dpi=140)
    plt.close(fig)


def plot_s5():
    data = columns("s5_axis_crosstalk")
    fig, axis = plt.subplots(figsize=(10.5, 4.2))
    axis.semilogx(data["frequency_Hz"], 20 * np.log10(data["y_over_x"]), color="#1f77b4", lw=2,
                  label="Y reading caused by a signal on X, through the shared VMID")
    axis.axhline(-40, color="#d62728", ls="--", lw=1.2, label="ADXL335 own cross-axis sensitivity, +/-1 % (datasheet)")
    axis.axvspan(0.1, 20, color="#2ca02c", alpha=0.08)
    axis.set_xlim(0.05, 1e4)
    axis.set_ylim(-110, -30)
    axis.set_title("S5  Crosstalk between the axes of one sensor through the shared reference")
    axis.set_xlabel("Frequency (Hz)")
    axis.set_ylabel("dB relative to the driven axis")
    axis.grid(True, which="both", alpha=0.25)
    axis.legend(fontsize=8.5, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "s5_axis_crosstalk.png", dpi=140)
    plt.close(fig)


# ----------------------------------------------------------------------------------------------------
# 3. Anti-alias chain and the end-to-end numerical experiment
# ----------------------------------------------------------------------------------------------------
def plot_s6():
    f = np.logspace(-1, np.log10(8e6), 6000)
    analog = rc_gain(f)
    with_sinc = analog * sinc3(f)
    total = with_sinc * fir_gain(f)
    fig, axis = plt.subplots(figsize=(11.5, 5.2))
    axis.semilogx(f, 20 * np.log10(np.maximum(analog, 1e-12)), color="#1f77b4", lw=2,
                  label=f"Analog: ADXL335 32 k + 100 nF C0G, loaded by the ADC (corner {F_CORNER:.1f} Hz)")
    axis.semilogx(f, 20 * np.log10(np.maximum(with_sinc, 1e-12)), color="#ff7f0e", lw=1.2,
                  label=f"+ ADS131M04 sinc3 filter, OSR {OSR_ADC} ({FS_ADC:.2f} SPS)")
    axis.semilogx(f, 20 * np.log10(np.maximum(total, 1e-12)), color="#2ca02c", lw=1.0,
                  label=f"+ firmware FIR low-pass and divide by {DECIMATE} ({FS_OUT:.2f} SPS)")
    axis.axvspan(0.1, 20, color="#2ca02c", alpha=0.10)
    axis.text(0.13, -18, "band of interest\n0.1 to 20 Hz", color="#1b6e1b", fontsize=9)
    for x, label in ((FS_OUT / 2, f"{FS_OUT / 2:.0f} Hz\noutput Nyquist"), (FS_ADC, "3906 Hz\nADC rate"), (F_MOD, "4 MHz\nmodulator")):
        axis.axvline(x, color="gray", ls=":", lw=1)
        axis.text(x * 1.06, -150, label, fontsize=8, color="dimgray")
    axis.set_ylim(-200, 5)
    axis.set_xlim(0.1, 8e6)
    axis.set_xlabel("Frequency of the vibration or interference at the sensor output (Hz)")
    axis.set_ylabel("Gain relative to DC (dB)")
    axis.set_title("S6  Anti-alias protection of the whole chain (calculated from the schematic values)")
    axis.grid(True, which="both", alpha=0.25)
    axis.legend(loc="lower left", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG / "s6_anti_alias_chain.png", dpi=140)
    plt.close(fig)


MODES = [(2.40, 0.015), (6.80, 0.015), (11.50, 0.020)]     # ASSUMED bridge-like modes: frequency in Hz, damping ratio
RECORD_SECONDS = 600.0
SEGMENT_SECONDS = 60.0
CASES = {
    "A: 2.0 / 1.0 / 0.5 mg rms per mode, X or Y axis": ([2.0e-3, 1.0e-3, 0.5e-3], NOISE_XY_V),
    "B: the same vibration on the Z axis (noisier axis)": ([2.0e-3, 1.0e-3, 0.5e-3], NOISE_Z_V),
    "C: ten times weaker (0.2 / 0.1 / 0.05 mg rms), X or Y axis": ([0.2e-3, 0.1e-3, 0.05e-3], NOISE_XY_V),
}


def modal_response(rng, frequency, damping, rms_g, samples):
    """Narrow-band random response of one mode: white noise through a resonator, scaled to rms_g."""
    w0 = 2 * np.pi * frequency
    b, a = signal.bilinear([w0 ** 2], [1.0, 2 * damping * w0, w0 ** 2], fs=FS_ADC)
    settle = int(20 * FS_ADC)
    out = signal.lfilter(b, a, rng.standard_normal(samples + settle))[settle:]
    return out * (rms_g / out.std())


def acquire(rng, accel_g, noise_density_v):
    """Sensor output -> loaded RC filter -> ADC samples at FS_ADC -> FIR decimation. Returns g."""
    samples = accel_g.size
    volts = accel_g * SENS + rng.standard_normal(samples) * noise_density_v * np.sqrt(FS_ADC / 2)
    b, a = signal.bilinear([DC_GAIN], [TAU, 1.0], fs=FS_ADC)
    volts = signal.lfilter(b, a, volts) + rng.standard_normal(samples) * ADC_NOISE[4000]
    out = signal.decimate(volts, DECIMATE, ftype=signal.dlti(FIR_TAPS, [1.0]), zero_phase=True)
    return out / (SENS * DC_GAIN)


def welch(samples_g):
    nperseg = int(SEGMENT_SECONDS * FS_OUT)
    return signal.welch(samples_g - samples_g.mean(), fs=FS_OUT, window="hann", nperseg=nperseg, noverlap=nperseg // 2)


def pick_peaks(frequency, psd, band=(0.5, 40.0), count=3, prominence_db=6.0):
    mask = (frequency >= band[0]) & (frequency <= band[1])
    f, p = frequency[mask], psd[mask]
    floor = np.median(p)
    step = f[1] - f[0]
    peaks, _ = signal.find_peaks(10 * np.log10(p), prominence=prominence_db, distance=int(0.5 / step))
    best = sorted(peaks[np.argsort(p[peaks])[::-1][:count]])
    found = []
    for k in best:
        shift = 0.0
        if 0 < k < f.size - 1:                              # parabola through the three bins around the peak
            y0, y1, y2 = np.log(p[k - 1]), np.log(p[k]), np.log(p[k + 1])
            shift = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
        found.append({"Hz": round(float(f[k] + shift * step), 3), "dB_above_floor": round(float(10 * np.log10(p[k] / floor)), 1)})
    return found, float(np.sqrt(floor))


def experiment():
    rng = np.random.default_rng(20261127)                  # fixed seed: the figures can be reproduced exactly
    n_adc = int(RECORD_SECONDS * FS_ADC)
    results, spectra, snippet = {}, {}, None
    for label, (levels, noise_density) in CASES.items():
        accel = sum(modal_response(rng, f0, zeta, level, n_adc) for (f0, zeta), level in zip(MODES, levels))
        samples = acquire(rng, accel, noise_density)
        frequency, psd = welch(samples)
        found, floor = pick_peaks(frequency, psd)
        spectra[label] = (frequency, psd)
        results[label] = {
            "true_Hz": [mode[0] for mode in MODES],
            "found": found,
            "errors_Hz": [round(entry["Hz"] - min((m[0] for m in MODES), key=lambda m: abs(m - entry["Hz"])), 3) for entry in found],
            "noise_floor_ug_rtHz": round(floor * 1e6, 1),
            "record_rms_mg": round(float(samples.std()) * 1e3, 3),
        }
        if snippet is None:
            snippet = samples
    with (SIM / "s7_synthetic_spectra.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["frequency_Hz"] + [f"asd_g_per_rtHz_case_{label[0]}" for label in CASES])
        frequency = next(iter(spectra.values()))[0]
        for index, value in enumerate(frequency):
            writer.writerow([f"{value:.5f}"] + [f"{np.sqrt(spectra[label][1][index]):.6e}" for label in CASES])
    summary = {
        "what": "numerical experiment, not a measurement",
        "assumed_modes_Hz_and_damping": MODES, "record_s": RECORD_SECONDS, "segment_s": SEGMENT_SECONDS,
        "frequency_resolution_Hz": round(1 / SEGMENT_SECONDS, 4), "adc_rate_SPS": FS_ADC, "output_rate_SPS": FS_OUT,
        "sensor_noise_ug_rtHz": {"X,Y": round(NOISE_XY_V / SENS * 1e6, 1), "Z": round(NOISE_Z_V / SENS * 1e6, 1)},
        "cases": results,
    }
    (SIM / "s7_synthetic_experiment.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    fig, axes = plt.subplots(3, 1, figsize=(11, 9.5), sharex=True)
    for axis, (label, (frequency, psd)) in zip(axes, spectra.items()):
        axis.semilogy(frequency, np.sqrt(psd) * 1e6, color="#1f77b4", lw=0.9)
        for f0, _ in MODES:
            axis.axvline(f0, color="#d62728", ls="--", lw=0.8, alpha=0.7)
        for entry in results[label]["found"]:
            k = np.argmin(np.abs(frequency - entry["Hz"]))
            axis.annotate(f'{entry["Hz"]:.2f} Hz', (frequency[k], np.sqrt(psd[k]) * 1e6), textcoords="offset points",
                          xytext=(6, 4), fontsize=9, color="#1b6e1b")
        axis.set_xlim(0, 30)
        axis.set_ylim(40, 4e4)
        axis.set_ylabel("ug / sqrt(Hz)")
        axis.set_title(label, fontsize=10)
        axis.grid(True, which="both", alpha=0.25)
    axes[-1].set_xlabel("Frequency (Hz).  Red dashed lines: the mode frequencies put into the simulation (2.40, 6.80, 11.50 Hz)")
    fig.suptitle("S7  Simulated 10-minute records through the board's signal chain, Welch spectrum with 60 s segments", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "s7_synthetic_bridge_spectra.png", dpi=140)
    plt.close(fig)

    # the same record in time and in frequency: why the spectrum is needed
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(11, 6.8))
    seconds = np.arange(snippet.size) / FS_OUT
    window = (seconds >= 100) & (seconds < 120)
    top.plot(seconds[window], snippet[window] * 1e3, color="#1f77b4", lw=0.6)
    top.set_title("S7  Case A in time: 20 s of one axis. The modes overlap and the noise hides the weaker ones.", fontsize=10)
    top.set_xlabel("Time (s)")
    top.set_ylabel("Acceleration (mg)")
    top.grid(True, alpha=0.25)
    frequency, psd = spectra[next(iter(CASES))]
    bottom.semilogy(frequency, np.sqrt(psd) * 1e6, color="#1f77b4", lw=0.9)
    for entry in results[next(iter(CASES))]["found"]:
        k = np.argmin(np.abs(frequency - entry["Hz"]))
        bottom.annotate(f'{entry["Hz"]:.2f} Hz', (frequency[k], np.sqrt(psd[k]) * 1e6), textcoords="offset points",
                        xytext=(6, 4), fontsize=9, color="#1b6e1b")
    bottom.set_xlim(0, 30)
    bottom.set_title("The same 10-minute record as a spectrum: each mode is a peak.", fontsize=10)
    bottom.set_xlabel("Frequency (Hz)")
    bottom.set_ylabel("ug / sqrt(Hz)")
    bottom.grid(True, which="both", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG / "s7_time_versus_spectrum.png", dpi=140)
    plt.close(fig)
    return summary


def main():
    result = {"calculations": calculations()}
    missing = [name for name in ("s1_signal_path", "s2_supply_rejection", "s3_sensor_supply_filter", "s4_en_delay", "s5_axis_crosstalk")
               if not (SIM / f"{name}.csv").exists()]
    if missing:
        print("Circuit simulation CSV files missing (run tools/sim_circuits_vector.py in Vector first):", missing)
    else:
        plot_s1()
        plot_s2()
        plot_s3()
        plot_s4()
        plot_s5()
    plot_s6()
    result["experiment"] = experiment()
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    main()
