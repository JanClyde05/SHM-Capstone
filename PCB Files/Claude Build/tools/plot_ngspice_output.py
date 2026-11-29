"""Plot a data file written by ngspice's `wrdata` command.

    python tools/plot_ngspice_output.py docs/simulations/standalone/s1_data.txt --db --title "S1 signal path"
    python tools/plot_ngspice_output.py docs/simulations/standalone/s4_data.txt --linear --labels "3.3 V rail" "EN pin"

`wrdata` writes one pair of columns for every quantity asked for: the sweep value (frequency in Hz or time in
seconds), then the quantity. This script draws every pair as one curve and saves a PNG beside the data file.
Needs numpy and matplotlib (pip install -r tools/requirements.txt).
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("data_file", type=Path)
    parser.add_argument("--db", action="store_true", help="show the quantity in decibels (20 log10)")
    parser.add_argument("--linear", action="store_true", help="linear horizontal axis (time sweeps); default is logarithmic")
    parser.add_argument("--labels", nargs="*", default=[], help="one name per curve")
    parser.add_argument("--title", default="")
    arguments = parser.parse_args()

    table = np.loadtxt(arguments.data_file, ndmin=2)
    curves = table.shape[1] // 2
    figure, axis = plt.subplots(figsize=(8, 4.5))
    for index in range(curves):
        sweep = table[:, 2 * index]
        value = table[:, 2 * index + 1]
        if arguments.db:
            value = 20 * np.log10(np.maximum(np.abs(value), 1e-15))
        label = arguments.labels[index] if index < len(arguments.labels) else f"curve {index + 1}"
        axis.plot(sweep, value, label=label)
    if not arguments.linear:
        axis.set_xscale("log")
    axis.set_xlabel("time, s" if arguments.linear else "frequency, Hz")
    axis.set_ylabel("dB" if arguments.db else "value")
    axis.grid(True, which="both", alpha=0.3)
    axis.legend()
    if arguments.title:
        axis.set_title(arguments.title)
    figure.tight_layout()
    target = arguments.data_file.with_suffix(".png")
    figure.savefig(target, dpi=150)
    print("wrote", target)


if __name__ == "__main__":
    main()
