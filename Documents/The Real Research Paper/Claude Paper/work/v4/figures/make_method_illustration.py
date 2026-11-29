"""Illustration of the frequency-extraction method on a SIMULATED signal (not a measurement).

A made-up, bridge-like vibration (three modes at 2.40, 6.80 and 11.50 Hz, the same ones used in the board's
simulation, PCB Files/Claude Build/tools/sim_signal_chain.py) plus the sensor noise of the ADXL335 data sheet
is passed through the same steps as the firmware:

    3906.25 readings per second -> 352-tap low-pass filter -> keep 1 of 39 -> 100.16 readings per second
    -> ten 60-second windows -> remove the mean, Hann window, N-point Fourier transform
    -> highest peak between 0.5 and 20 Hz -> median of the ten windows

Run:  python make_method_illustration.py      (needs numpy, scipy, matplotlib)
Output: out/fig_method_simulated.png, out/fig_method_simulated.svg, out/fig_method_simulated.json
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal

OUT = Path(__file__).resolve().parent / "out"
plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.family"] = "Arial"

F_CLOCK = 8.0e6
FS_ADC = F_CLOCK / 2 / 1024            # 3906.25 readings per second
DECIMATE = 39
FS_OUT = FS_ADC / DECIMATE             # 100.16 readings per second
WINDOW_SECONDS, WINDOWS = 60.0, 10
BAND = (0.5, 20.0)
MODES = [(2.40, 0.015, 2.0e-3), (6.80, 0.015, 1.0e-3), (11.50, 0.020, 0.5e-3)]   # Hz, damping ratio, g rms (ASSUMED)
NOISE_DENSITY_G = 138e-6               # g per root hertz: 150 ug at 3 V, constant in volts, at the 3.265 V supply
FIR = signal.firwin(352, 48.0, window=("kaiser", 8.0), fs=FS_ADC)                # the firmware's own design call


def modal_response(rng, frequency, damping, rms, samples):
    """White noise through a one-mode resonator, scaled to the wanted rms value."""
    w0 = 2 * np.pi * frequency
    b, a = signal.bilinear([w0 ** 2], [1.0, 2 * damping * w0, w0 ** 2], fs=FS_ADC)
    settle = int(20 * FS_ADC)
    out = signal.lfilter(b, a, rng.standard_normal(samples + settle))[settle:]
    return out * (rms / out.std())


def window_peak(samples, fs):
    """The firmware's analysis of one window: returns (peak frequency, frequencies, amplitudes in g)."""
    count = samples.size
    centred = samples - samples.mean()
    hann = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(count) / (count - 1))
    spectrum = np.abs(np.fft.rfft(centred * hann))
    frequency = np.arange(spectrum.size) * fs / count
    inside = (frequency >= BAND[0]) & (frequency <= BAND[1])
    index = np.flatnonzero(inside)[np.argmax(spectrum[inside])]
    amplitude = spectrum * 2 / hann.sum()          # scaled so that a steady sine shows its own amplitude
    return float(frequency[index]), frequency, amplitude


def simulate(seed=20261128):
    rng = np.random.default_rng(seed)
    total = int((WINDOW_SECONDS * WINDOWS + 4) * FS_ADC)
    accel = sum(modal_response(rng, f0, zeta, rms, total) for f0, zeta, rms in MODES)
    accel = accel + rng.standard_normal(total) * NOISE_DENSITY_G * np.sqrt(FS_ADC / 2)
    filtered = signal.lfilter(FIR, [1.0], accel)[len(FIR):]
    record = filtered[::DECIMATE]
    per_window = int(WINDOW_SECONDS * FS_OUT)
    results = []
    for number in range(WINDOWS):
        part = record[number * per_window:(number + 1) * per_window]
        peak, frequency, amplitude = window_peak(part, FS_OUT)
        results.append({"window": number + 1, "peak_Hz": round(peak, 4), "samples": int(part.size)})
        if number == 0:
            first = (part, frequency, amplitude, peak)
    peaks = sorted(item["peak_Hz"] for item in results)
    median = (peaks[4] + peaks[5]) / 2
    return first, results, median, per_window


def draw():
    (part, frequency, amplitude, peak), results, median, per_window = simulate()
    figure = plt.figure(figsize=(6.0, 5.35))
    grid = figure.add_gridspec(3, 1, height_ratios=[0.95, 1.25, 0.90], left=0.115, right=0.975, top=0.960, bottom=0.125, hspace=0.78)
    ink, small = "black", 8.0

    top = figure.add_subplot(grid[0])
    seconds = np.arange(part.size) / FS_OUT
    shown = seconds < 20
    top.plot(seconds[shown], part[shown] * 1e3, color=ink, linewidth=0.55)
    top.set_xlim(0, 20)
    top.set_xlabel("Time (s)", fontsize=small)
    top.set_ylabel("Acceleration (mg)", fontsize=small)
    top.set_title("(a) First 20 seconds of one 60-second window", fontsize=8.6, loc="left")

    middle = figure.add_subplot(grid[1])
    middle.axvspan(BAND[0], BAND[1], color="#e4e4e4", zorder=0)
    middle.plot(frequency, amplitude * 1e3, color=ink, linewidth=0.7)
    middle.set_xlim(0, 25)
    middle.set_ylim(0, None)
    height = float(amplitude[np.argmin(np.abs(frequency - peak))] * 1e3)
    middle.plot([peak], [height], marker="o", markersize=4.5, markerfacecolor="white", markeredgecolor=ink, linestyle="none", zorder=5)
    middle.annotate(f"highest peak: {peak:.2f} Hz", xy=(peak, height), xytext=(peak + 2.4, height * 0.93), fontsize=small,
                    arrowprops={"arrowstyle": "-", "color": ink, "linewidth": 0.6}, va="center")
    middle.text(19.8, middle.get_ylim()[1] * 0.80, "search band\n0.5 to 20 Hz", fontsize=7.4, ha="right", va="center", color="#404040")
    middle.set_xlabel("Frequency (Hz)", fontsize=small)
    middle.set_ylabel("Amplitude (mg)", fontsize=small)
    middle.set_title("(b) Spectrum of the same window after the Hann window and the FFT", fontsize=8.6, loc="left")

    bottom = figure.add_subplot(grid[2])
    numbers = [item["window"] for item in results]
    values = [item["peak_Hz"] for item in results]
    bottom.axhline(median, color=ink, linewidth=0.8, linestyle=(0, (5, 3)))
    bottom.plot(numbers, values, marker="o", markersize=4.5, markerfacecolor="white", markeredgecolor=ink, linestyle="none")
    spread = max(max(values) - min(values), 0.02)
    bottom.set_ylim(min(values) - 2.2 * spread, max(values) + 2.2 * spread)
    bottom.set_xlim(0.4, 10.6)
    bottom.set_xticks(numbers)
    bottom.text(10.5, median + 0.22 * spread, f"median = {median:.2f} Hz", fontsize=small, ha="right", va="bottom")
    bottom.set_xlabel("Window number (each window is 60 seconds long)", fontsize=small)
    bottom.set_ylabel("Peak (Hz)", fontsize=small)
    bottom.set_title("(c) Peak of each of the ten windows; the median is the session frequency", fontsize=8.6, loc="left")

    for axes in (top, middle, bottom):
        axes.tick_params(labelsize=7.6, width=0.6, length=3)
        for side in ("top", "right"):
            axes.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            axes.spines[side].set_linewidth(0.6)
    figure.text(0.975, 0.012, "Simulated signal (three assumed modes plus sensor noise); not a measurement of any bridge.",
                fontsize=7.0, fontstyle="italic", ha="right", va="bottom")

    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / "fig_method_simulated.png"
    figure.savefig(png, dpi=300, facecolor="white")
    figure.savefig(OUT / "fig_method_simulated.svg", facecolor="white")
    plt.close(figure)
    summary = {
        "what": "numerical illustration, not a measurement",
        "rates": {"converter_SPS": FS_ADC, "kept_1_of": DECIMATE, "output_SPS": FS_OUT},
        "samples_per_window": per_window,
        "bin_spacing_Hz": FS_OUT / per_window,
        "assumed_modes_Hz_damping_rms_g": MODES,
        "windows": results,
        "median_Hz": round(median, 4),
        "lowest_Hz": min(values),
        "highest_Hz": max(values),
    }
    (OUT / "fig_method_simulated.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return png, summary


if __name__ == "__main__":
    path, summary = draw()
    print(path)
    print(json.dumps(summary, indent=1))
