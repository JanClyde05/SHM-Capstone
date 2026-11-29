"""Makes firmware/SHM_Claude/decimator_coeffs.h: the low-pass used when the converter's 3906.25 samples per second
are divided by 39 to 100.16 per second. Run:  python make_decimator.py   (needs numpy and scipy)."""
import json
from pathlib import Path

import numpy as np
from scipy import signal

F_CLK = 8_000_000.0        # converter clock from the ESP32 (80 MHz / 10)
OSR = 1024                 # ADS131M04 oversampling ratio (its reset value)
DECIMATION = 39
TAPS = 352
BETA = 8.0
CUTOFF_HZ = 48.0
BAND_HI_HZ = 20.0          # top of the analysis band

fs_in = F_CLK / 2 / OSR
fs_out = fs_in / DECIMATION
taps = signal.firwin(TAPS, CUTOFF_HZ, window=("kaiser", BETA), fs=fs_in)
freq, response = signal.freqz(taps, worN=1 << 16, fs=fs_in)
magnitude = 20 * np.log10(np.maximum(np.abs(response), 1e-12))
fold = fs_out - BAND_HI_HZ
facts = {
    "adc_rate_sps": fs_in, "output_rate_sps": fs_out, "taps": TAPS,
    "passband_0_to_20_hz_db": [float(magnitude[freq <= BAND_HI_HZ].min()), float(magnitude[freq <= BAND_HI_HZ].max())],
    "first_frequency_that_folds_into_band_hz": fold,
    "least_attenuation_from_there_up_db": float(-magnitude[freq >= fold].max()),
    "group_delay_ms": (TAPS - 1) / 2 / fs_in * 1000,
}
print(json.dumps(facts, indent=1))
rows = ["    " + ", ".join(f"{value:.9e}f" for value in taps[start:start + 6]) + "," for start in range(0, TAPS, 6)]
header = Path(__file__).resolve().parents[1] / "firmware" / "SHM_Claude" / "decimator_coeffs.h"
text = header.read_text(encoding="utf-8")
head = text[:text.index("constexpr float SHM_FIR")]
header.write_text(head + "constexpr float SHM_FIR[SHM_FIR_TAPS] = {\n" + "\n".join(rows) + "\n};\n", encoding="utf-8")
print("wrote", header)
