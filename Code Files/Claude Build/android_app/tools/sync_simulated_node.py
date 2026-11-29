"""Copies the simulated node of the PC simulator into the Android app, unchanged.

The app runs these three files inside a Web Worker when no real node is on its Wi-Fi, so that every screen works
without hardware. They are the simulator's own files: the firmware's arithmetic in JavaScript, fed by a made-up
signal. Run this again whenever the simulator's engine changes (after tools/build_simulator_assets.py):

    python "Code Files/Claude Build/android_app/tools/sync_simulated_node.py"
"""
from pathlib import Path
import hashlib

APP = Path(__file__).resolve().parents[1]
SIMULATOR = APP.parent / "simulator"
TARGET = APP / "app" / "src" / "main" / "assets" / "www" / "sim"
FILES = [("generated/firmware.js", "firmware.js"), ("js/engine.js", "engine.js"), ("js/node.js", "node.js")]


def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    for source_name, target_name in FILES:
        data = (SIMULATOR / source_name).read_bytes()
        (TARGET / target_name).write_bytes(data)
        print(f"{target_name:12s} {len(data):7d} bytes  sha256 {hashlib.sha256(data).hexdigest()[:16]}")


if __name__ == "__main__":
    main()
