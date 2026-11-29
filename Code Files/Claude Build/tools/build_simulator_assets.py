"""Makes the files of the simulator that are copies of something else, so that they cannot drift apart:

  simulator/generated/firmware.js        the decimation filter, rates, scale, axis map and the made-up signal's numbers,
                                         read out of the firmware's own source files
  simulator/generated/circuits.js        the circuit simulation results of the PCB folder (ngspice, S1 to S5)
  simulator/generated/node_dashboard/    the dashboard the node serves (firmware/SHM_Claude/ui_assets.h), plus one
                                         script that sends its requests to the simulated node

Run after any change to the firmware:   python tools/build_simulator_assets.py     (standard library only)
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]                      # Code Files/Claude Build
FIRMWARE = ROOT / "firmware" / "SHM_Claude"
SIMULATOR = ROOT / "simulator"
GENERATED = SIMULATOR / "generated"
CIRCUITS = ROOT.parents[1] / "PCB Files" / "Claude Build" / "docs" / "simulations"


def source(name):
    return (FIRMWARE / name).read_text(encoding="utf-8")


def numbers(text):
    text = re.sub(r"//[^\n]*", "", text)
    return [float(value) for value in re.findall(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?", text)]


def initializer(text, name):
    """The text between the braces of  name = { ... };"""
    start = text.index("{", text.index(name))
    depth, at = 0, start
    while True:
        depth += {"{": 1, "}": -1}.get(text[at], 0)
        if depth == 0:
            return text[start + 1:at]
        at += 1


def constant(text, name):
    return float(re.search(name + r"\s*=\s*([-+0-9.eE]+)", text).group(1))


def firmware_facts():
    coefficients, config, board, sim = source("decimator_coeffs.h"), source("config.h"), source("board.h"), source("sim_frontend.cpp")
    taps = numbers(initializer(coefficients, "SHM_FIR[SHM_FIR_TAPS]"))
    assert len(taps) == int(constant(coefficients, "SHM_FIR_TAPS")), ("tap count", len(taps))
    axes = []
    for row in re.findall(r"\{\{(\d), (\d), (\d)\}, \{([-+]1), ([-+]1), ([-+]1)\}\}", initializer(board, "SHM_NODE_AXES[3]")):
        axes.append({"source": [int(value) for value in row[:3]], "sign": [int(value) for value in row[3:]]})
    assert len(axes) == 3, "axis map"
    modes = []
    for hz, damping, rms, x, y, z in re.findall(
            r"\{([\d.]+), ([\d.]+), ([\d.e-]+), \{([\d.]+)f, ([\d.]+)f, ([\d.]+)f\}\}", initializer(sim, "MODES[3]")):
        modes.append({"hz": float(hz), "damping": float(damping), "rmsG": float(rms), "direction": [float(x), float(y), float(z)]})
    assert len(modes) == 3, "modes"

    def grid(name):
        values = numbers(initializer(sim, name))
        assert len(values) == 9, (name, values)
        return [values[0:3], values[3:6], values[6:9]]

    def row(name):
        values = numbers(initializer(sim, name))
        assert len(values) == 3, (name, values)
        return values

    version = re.findall(r'#define SHM_FW_VERSION "([^"]+)"', source("version.h"))
    return {
        "madeFrom": "firmware/SHM_Claude: decimator_coeffs.h, config.h, board.h, sim_frontend.cpp, version.h",
        "version": version[-1],
        "simulatedVersion": version[0],
        "adcClockHz": constant(board, "SHM_ADC_CLOCK_HZ"),
        "osr": constant(board, "SHM_ADC_OSR"),
        "decimation": int(constant(coefficients, "SHM_DECIMATION")),
        "firTaps": taps,
        "countsPerG": constant(config, "SHM_COUNTS_PER_G"),
        "clipCounts": constant(config, "SHM_CLIP_COUNTS"),
        "sessionSeconds": 600, "windowSeconds": 60, "nominalFs": 100, "windowCount": 10,
        "fsTolerance": 0.03, "reviewK": constant(config, "SHM_REVIEW_K"), "precheckSeconds": 10,
        "tieTolerance": 1e-4, "minBaselineSessions": 5, "minValidWindows": 10,
        "nodeAxes": axes,
        "signal": {
            "modes": modes,
            "noiseGPerRootHz": row("NOISE_G_PER_ROOT_HZ[3]"),
            "outputFilterHz": constant(sim, "OUTPUT_FILTER_HZ"),
            "selfTestG": row("SELF_TEST_G[3]"),
            "offsetG": grid("OFFSET_G[3][3]"),
            "scale": grid("SCALE[3][3]"),
            "toneHz": 110.0, "toneG": 0.005, "seed": 0x2C0FFEE5,
        },
    }


def circuit_tables():
    tables = {}
    for name in ("s1_signal_path", "s2_supply_rejection", "s3_sensor_supply_filter", "s5_axis_crosstalk"):
        with (CIRCUITS / (name + ".csv")).open(encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))
        keep = rows[1::2] if len(rows) > 700 else rows[1:]
        tables[name] = {"columns": rows[0], "rows": [[float(value) for value in row] for row in keep]}
    with (CIRCUITS / "s4_en_delay.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    cases = {}
    for row in rows:
        cases.setdefault(row["case"], []).append([float(row["time_s"]), float(row["v_en"]), float(row["v_3v3"])])
    tables["s4_en_delay"] = {"columns": ["time_s", "v_en", "v_3v3"], "cases": {case: values[::4] for case, values in cases.items()}}
    summary = json.loads((CIRCUITS / "circuit_sim_summary.json").read_text(encoding="utf-8"))
    return {"tables": tables, "summary": summary}


def dashboard():
    text = source("ui_assets.h")
    parts = dict(re.findall(r'static const char (\w+)\[\] PROGMEM = R"SHM_UI\((.*?)\)SHM_UI";', text, flags=re.S))
    target = GENERATED / "node_dashboard"
    target.mkdir(parents=True, exist_ok=True)
    shim = ('<script>\n'
            '  // Added by tools/build_simulator_assets.py. The page below is the node\'s own dashboard, unchanged.\n'
            '  // On the PC its requests go to the simulated node kept by the page that frames it.\n'
            '  (function () {\n'
            '    var node = null;\n'
            '    try { node = window.parent.shmSimulatedNode || null; } catch (error) { node = null; }\n'
            '    if (!node) { document.title = "Dashboard copy: open it through simulator/index.html"; return; }\n'
            '    window.fetch = function (url, options) { return node.fetch(String(url), options || {}); };\n'
            '    document.addEventListener("click", function (event) {\n'
            '      var link = event.target.closest && event.target.closest("a[href*=\'/api/sessions/\']");\n'
            '      if (!link) return;\n'
            '      event.preventDefault();\n'
            '      node.download(link.getAttribute("href"));\n'
            '    }, true);\n'
            '  })();\n'
            '</script>\n')
    html = parts["SHM_INDEX_HTML"]
    found = re.search(r'<script[^>]*src="app\.js"', html)
    assert found, "the dashboard's script tag was not found"
    html = html[:found.start()] + shim + "  " + html[found.start():]
    (target / "index.html").write_text(html, encoding="utf-8", newline="\n")
    (target / "style.css").write_text(parts["SHM_STYLE_CSS"], encoding="utf-8", newline="\n")
    (target / "app.js").write_text(parts["SHM_APP_JS"], encoding="utf-8", newline="\n")
    return {name: len(body) for name, body in parts.items()}


def main():
    GENERATED.mkdir(parents=True, exist_ok=True)
    facts = firmware_facts()
    (GENERATED / "firmware.js").write_text(
        "// Made by tools/build_simulator_assets.py from the firmware's source files. Do not edit.\n"
        "window.SHM_FIRMWARE = " + json.dumps(facts) + ";\n", encoding="utf-8", newline="\n")
    circuits = circuit_tables()
    (GENERATED / "circuits.js").write_text(
        "// Made by tools/build_simulator_assets.py from PCB Files/Claude Build/docs/simulations. Do not edit.\n"
        "window.SHM_CIRCUITS = " + json.dumps(circuits) + ";\n", encoding="utf-8", newline="\n")
    sizes = dashboard()
    print(json.dumps({"firmware": {key: value for key, value in facts.items() if key not in ("firTaps", "signal")},
                      "taps": len(facts["firTaps"]), "tapSum": sum(facts["firTaps"]), "signal": facts["signal"],
                      "circuitTables": {name: len(table.get("rows", table.get("cases"))) for name, table in circuits["tables"].items()},
                      "dashboard": sizes}, indent=1))


if __name__ == "__main__":
    main()
