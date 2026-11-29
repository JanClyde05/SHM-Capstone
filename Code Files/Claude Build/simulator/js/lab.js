// The page around the simulated node: controls, pictures, the filter test, the circuit curves and a self-check.
(function () {
  "use strict";
  const E = window.SHM_ENGINE, FW = E.FW, Chart = window.SHM_CHART, Node = window.SHM_NODE.SimulatedNode;
  const params = new URLSearchParams(location.search);
  const $ = (id) => document.getElementById(id);
  const AXIS_COLORS = ["#6cb6ff", "#ffb454", "#7ee787"], AXIS_NAMES = ["X", "Y", "Z"], SENSOR_NAMES = ["A", "B", "C"];
  const DIRECTIONS = { "X": [1, 0, 0], "Y": [0, 1, 0], "Z": [0, 0, 1], "X+Z": [0.8, 0, 0.6], "X+Y": [0.7, 0.7, 0], "Y+Z": [0, 0.7, 0.7] };
  const MG_PER_COUNT = 1000 / FW.countsPerG;
  const foldedHz = (hz) => Math.abs(hz - Math.round(hz / E.OUTPUT_RATE) * E.OUTPUT_RATE);

  // ---------------------------------------------------------------- self-check, written into the page for a headless run
  function selfCheck() {
    const report = { what: "PC simulator self-check: made-up signal, not a measurement", firmware: FW.version, checks: {} };
    const check = (name, pass, detail) => { report.checks[name] = Object.assign({ pass: !!pass }, detail || {}); };
    check("sha256", window.SHM_NODE.sha256("abc") === "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
    check("crc32", window.SHM_NODE.crc32(new TextEncoder().encode("123456789")) === 0xcbf43926);
    check("filter", Math.abs(FW.firTaps.reduce((sum, tap) => sum + tap, 0) - 1) < 1e-6 && FW.firTaps.length === 352,
      { taps: FW.firTaps.length, outputRate: E.OUTPUT_RATE });

    const node = new Node({ persist: false });
    node.synchronous = true;
    const run = (seconds) => { for (let n = Math.round(seconds * E.ADC_RATE); n > 0; n--) node.convert(); };
    run(2);
    const still = Array.from(node.acq.latest, (counts) => +(counts / FW.countsPerG).toFixed(3));
    check("at rest, +Z up: about 1 g on Z of all three sensors", [2, 5, 8].every((c) => Math.abs(still[c] - 1) < 0.2) &&
      [0, 1, 3, 4, 6, 7].every((c) => Math.abs(still[c]) < 0.2), { xyz_g: still });

    node.handle("POST", "/api/session/precheck", {});
    run(10.5);
    check("precheck", node.prechecked && node.state === "IDLE", { message: node.message, rateHz: node.acq.fs.map((v) => +v.toFixed(4)) });
    const started = node.handle("POST", "/api/session/start", { mode: "pilot", station_id: "SELF-CHECK", orientation: "+Z up" });
    run(5 + 600 + 1.5);
    const summary = node.sessions[node.id] ? node.sessions[node.id].summary : null;
    const medians = node.medians.map((row) => row.map((value) => +value.toFixed(4)));
    const expected = [11.5, 6.8, 2.4];         // X, Y, Z of every sensor after the axis map
    // A mode is a hump as wide as twice its damping times its frequency (0.46, 0.20 and 0.07 Hz here), and the largest
    // bin can be anywhere on it. The allowances below are half those widths for a median and a little more for one window.
    const medianAllowance = [0.25, 0.12, 0.06], windowAllowance = [0.4, 0.2, 0.1];
    let worst = 0, mediansFit = true;
    for (const row of node.medians) row.forEach((value, a) => {
      worst = Math.max(worst, Math.abs(value - expected[a]));
      if (!(Math.abs(value - expected[a]) <= medianAllowance[a])) mediansFit = false;
    });
    check("session of 600 s", started.status === 200 && node.state === "AWAITING_COUNT" && !!summary && summary.technical_valid,
      { state: node.state, message: node.message, instants: node.instants, qc: summary && summary.qc_reasons });
    check("medians fall on the modes put in", mediansFit, { medians_hz: medians, expected_hz_xyz: expected, allowance_hz_xyz: medianAllowance,
      worst_error_hz: +worst.toFixed(4),
      valid_windows: summary && summary.streams.map((stream) => stream.valid_windows) });
    const windows = node.sessions[node.id] ? node.sessions[node.id].windowsCsv.trim().split("\n").length - 1 : 0;
    const raw = node.sessions[node.id] ? node.sessions[node.id].raw : new Uint8Array(0);
    check("files", windows === 90 && raw.length === 32 + node.instants * 3 * 32, { window_rows: windows, raw_bytes: raw.length });
    const done = node.handle("POST", "/api/session/finalize", { session_id: node.id, vehicle_count: "12" });
    check("finalize", done.status === 200 && node.state === "COMPLETE", { message: done.body.message });

    // The filter test: the same signal with and without the filter.
    const rule = (filterOn) => {
      const signal = new E.Signal(E.defaultSignal()), decimator = new E.Decimator(), counts = new Int32Array(9);
      decimator.filterOn = filterOn;
      const kept = [[], [], []];
      for (let n = Math.round(75 * E.ADC_RATE); n > 0; n--) {
        signal.next(counts);
        if (decimator.push(counts)) for (let a = 0; a < 3; a++) kept[a].push(decimator.output[a]);
      }
      return kept.map((samples) => +E.analyzeAxis(Float32Array.from(samples.slice(-6010)), E.OUTPUT_RATE, 0.5, 20, 1e-4).frequencyHz.toFixed(3));
    };
    const withFilter = rule(true), without = rule(false);
    check("filter test", withFilter.every((hz, a) => Math.abs(hz - expected[a]) <= windowAllowance[a]) &&
      without.some((hz) => Math.abs(hz - foldedHz(110)) < 0.05),
      { with_filter_hz_xyz: withFilter, without_filter_hz_xyz: without, tone_folds_to_hz: +foldedHz(110).toFixed(3) });

    report.allPassed = Object.values(report.checks).every((entry) => entry.pass);
    const box = $("selftest");
    box.hidden = false;
    box.textContent = JSON.stringify(report, null, 1);
    document.title = report.allPassed ? "SELF-CHECK PASSED" : "SELF-CHECK FAILED";
  }
  if (params.has("selftest")) {
    try { selfCheck(); } catch (error) { $("selftest").hidden = false; $("selftest").textContent = "SELF-CHECK ERROR " + (error.stack || error); }
    return;
  }

  // ---------------------------------------------------------------- the node shared by this page and the two framed ones
  const node = new Node();
  window.shmSimulatedNode = node;
  $("fw").textContent = FW.simulatedVersion;
  let auto = null;                         // the "whole session" helper's step
  let filterAxis = 0, filterResult = null;

  function say(text) {
    $("message").textContent = text;
  }
  function send(route, form) {
    const answer = node.handle("POST", route, form || {});
    say(answer.body.message || "");
    return answer;
  }

  // ---------------------------------------------------------------- controls
  function directionName(vector) {
    for (const [name, preset] of Object.entries(DIRECTIONS)) if (preset.every((value, i) => Math.abs(value - vector[i]) < 1e-6)) return name;
    return "Z";
  }
  function fillControls() {
    const options = node.signalOptions, body = $("modes").tBodies[0];
    body.replaceChildren();
    options.modes.forEach((mode, index) => {
      const row = body.insertRow();
      row.insertCell().textContent = String(index + 1);
      const cell = (value, step, min, max) => {
        const input = document.createElement("input");
        Object.assign(input, { type: "number", value: String(value), step: String(step), min: String(min), max: String(max) });
        row.insertCell().append(input);
        return input;
      };
      cell(+mode.hz.toFixed(3), 0.05, 0.1, 45);
      cell(+(mode.rmsG * 1000).toFixed(3), 0.1, 0, 200);
      cell(+(mode.damping * 100).toFixed(2), 0.1, 0.1, 20);
      const select = document.createElement("select");
      for (const name of Object.keys(DIRECTIONS)) select.add(new Option(name, name));
      select.value = directionName(mode.direction);
      row.insertCell().append(select);
    });
    $("level").value = options.level;
    $("toneHz").value = options.toneHz;
    $("toneMg").value = +(options.toneG * 1000).toFixed(3);
    $("noise").checked = options.noise;
    $("filterOn").checked = node.decimator.filterOn;
    $("up").value = options.up;
  }
  function readControls() {
    const modes = Array.from($("modes").tBodies[0].rows, (row) => {
      const inputs = row.querySelectorAll("input"), select = row.querySelector("select");
      return { hz: Math.min(45, Math.max(0.1, Number(inputs[0].value) || 1)), rmsG: Math.max(0, Number(inputs[1].value) || 0) / 1000,
        damping: Math.min(0.2, Math.max(0.001, (Number(inputs[2].value) || 1.5) / 100)), direction: DIRECTIONS[select.value].slice() };
    });
    return { modes, level: Math.max(0, Number($("level").value) || 0), toneHz: Math.max(0, Number($("toneHz").value) || 0),
      toneG: Math.max(0, Number($("toneMg").value) || 0) / 1000, noise: $("noise").checked, up: $("up").value };
  }
  $("apply").onclick = () => {
    if (node.busy()) { say("Not while a session runs."); return; }
    node.applySignal(readControls());
    node.setFilter($("filterOn").checked);
    say("Signal changed. The precheck has to be run again.");
  };
  $("defaults").onclick = () => {
    if (node.busy()) { say("Not while a session runs."); return; }
    node.signalOptions = E.defaultSignal();
    node.applySignal({});
    node.setFilter(true);
    fillControls();
    say("Back to the firmware's own made-up signal.");
  };
  $("speed").onchange = () => { node.speed = Number($("speed").value); };
  $("precheck").onclick = () => send("/api/session/precheck");
  const startForm = () => ({ mode: "pilot", station_id: "SIM-STATION", orientation: node.signalOptions.up + " up", operator: "simulator",
    weather_note: "made-up signal", epoch: String(Math.floor(Date.now() / 1000)) });
  $("start").onclick = () => send("/api/session/start", startForm());
  $("stop").onclick = () => send("/api/session/stop");
  $("finalize").onclick = () => send("/api/session/finalize", { session_id: $("finalize").dataset.session || node.id, vehicle_count: $("vehicles").value });
  $("whole").onclick = () => {
    if (node.busy() || node.state === "AWAITING_COUNT") { say("Finish the current session first."); return; }
    auto = "precheck";
    $("speed").value = "60";
    node.speed = 60;
    send("/api/session/precheck");
  };
  const latestSession = () => node.id && node.sessions[node.id] ? node.id : Object.keys(node.sessions).pop();
  for (const [button, kind] of [["saveSummary", "summary"], ["saveWindows", "windows"], ["saveRaw", "raw"]])
    $(button).onclick = () => { const id = latestSession(); if (id) node.download("/api/sessions/" + id + "/" + kind); else say("No stored session yet."); };
  $("erase").onclick = () => {
    if (node.busy()) { say("Not while a session runs."); return; }
    if (confirm("Erase every simulated session and the frozen settings kept in this browser?")) { node.eraseEverything(); say(node.message); }
  };
  function driveWholeSession() {
    if (!auto) return;
    if (auto === "precheck" && node.state === "IDLE") {
      if (!node.prechecked) { auto = null; return; }
      auto = "record";
      send("/api/session/start", startForm());
    } else if (auto === "record" && node.state === "AWAITING_COUNT") {
      auto = null;
      send("/api/session/finalize", { session_id: node.id, vehicle_count: $("vehicles").value || "0" });
      $("speed").value = "1";
      node.speed = 1;
    } else if (!node.busy() && node.state !== "AWAITING_COUNT" && auto === "record") auto = null;
  }

  // ---------------------------------------------------------------- pictures
  function drawScope() {
    const sensor = Number($("sensor").value), count = Math.round(10 * E.OUTPUT_RATE), series = [];
    for (let a = 0; a < 3; a++) {
      const samples = node.recentSamples(sensor * 3 + a, count), n = samples.length, x = new Float64Array(n), y = new Float64Array(n);
      let mean = 0;
      for (let i = 0; i < n; i++) mean += samples[i];
      mean /= n || 1;
      for (let i = 0; i < n; i++) { x[i] = (i - n + 1) / E.OUTPUT_RATE; y[i] = (samples[i] - mean) * MG_PER_COUNT; }
      series.push({ x, y, color: AXIS_COLORS[a], label: AXIS_NAMES[a] });
    }
    Chart.draw($("scope"), { series, xMin: -10, xMax: 0, xLabel: "seconds before now", yLabel: "mg" });
  }
  function modeMarkers() {
    const options = node.signalOptions;
    const markers = options.modes.filter((mode) => mode.rmsG > 0 && options.level > 0)
      .map((mode) => ({ x: mode.hz, label: mode.hz.toFixed(2), color: "rgba(126, 231, 135, 0.8)" }));
    if (options.toneG > 0 && options.toneHz > E.OUTPUT_RATE / 2) markers.push({ x: foldedHz(options.toneHz), label: "tone would fold here", color: "#ffb454", row: 1 });
    else if (options.toneG > 0) markers.push({ x: options.toneHz, label: "tone", color: "#ffb454", row: 1 });
    return markers;
  }
  function drawSpectrum() {
    const sensor = Number($("sensor").value), series = [];
    if (node.recentCount < 512) { Chart.draw($("spectrum"), { series: [], xMin: 0, xMax: 30, yMin: 0.001, yMax: 10, yLog: true, xLabel: "Hz", yLabel: "mg" }); return; }
    for (let a = 0; a < 3; a++) {
      const samples = node.recentSamples(sensor * 3 + a, Math.round(60 * E.OUTPUT_RATE));
      const { frequency, amplitude } = E.spectrumForDisplay(samples, E.OUTPUT_RATE, 8192);
      const y = new Float64Array(amplitude.length);
      for (let i = 0; i < y.length; i++) y[i] = Math.max(amplitude[i] * MG_PER_COUNT, 1e-5);
      series.push({ x: frequency, y, color: AXIS_COLORS[a], label: AXIS_NAMES[a] });
    }
    Chart.draw($("spectrum"), { series, xMin: 0, xMax: 30, yMin: 0.002, yMax: 20, yLog: true, xLabel: "Hz", yLabel: "mg (amplitude)", markers: modeMarkers() });
  }
  function showRule() {
    const sensor = Number($("sensor").value), wanted = Math.round(60 * E.OUTPUT_RATE);
    if (node.recentCount < wanted) {
      $("rule").textContent = "The firmware's rule needs a full minute of samples: " + (node.recentCount / E.OUTPUT_RATE).toFixed(0) + " of 60 s collected.";
      return;
    }
    const parts = [];
    for (let a = 0; a < 3; a++) {
      const result = E.analyzeAxis(node.recentSamples(sensor * 3 + a, wanted), E.OUTPUT_RATE, node.config.bandLo, node.config.bandHi, FW.tieTolerance);
      parts.push(AXIS_NAMES[a] + " <b>" + (result.valid ? result.frequencyHz.toFixed(3) + " Hz" : result.status) + "</b>");
    }
    $("rule").innerHTML = "Largest bin from " + node.config.bandLo + " to " + node.config.bandHi + " Hz in the last 60 s of sensor " +
      SENSOR_NAMES[sensor] + " (the firmware's rule): " + parts.join(" · ");
  }
  function showStatus() {
    $("clock").textContent = (node.nowUs() / 1e6).toFixed(1) + " s";
    const status = node.get("/api/status");
    $("state").textContent = node.state;
    $("elapsed").textContent = node.state === "ARMED" ? "starts in " + status.starts_in_s.toFixed(1) + " s"
      : node.state === "RECORDING" || node.state === "PROCESSING" ? status.elapsed_s.toFixed(0) + " / 600 s" : node.prechecked ? "precheck passed" : "";
    if (node.message !== showStatus.lastMessage) { showStatus.lastMessage = node.message; say(node.message); }
    const busy = node.busy(), waiting = node.state === "AWAITING_COUNT";
    $("precheck").disabled = busy || waiting;
    $("start").disabled = busy || waiting || !node.prechecked;
    $("stop").disabled = !(node.state === "ARMED" || node.state === "RECORDING");
    const pending = waiting ? node.id : Object.keys(node.sessions).find((id) => !node.sessions[id].summary.finalized);
    $("finalize").disabled = busy || !pending;
    $("finalize").dataset.session = pending || "";
    $("whole").disabled = busy || waiting;
    $("apply").disabled = $("defaults").disabled = busy;

    const body = $("readings").tBodies[0];
    body.replaceChildren();
    for (let s = 0; s < 3; s++) {
      const row = body.insertRow();
      row.insertCell().textContent = SENSOR_NAMES[s];
      for (let a = 0; a < 3; a++) row.insertCell().textContent = (node.acq.latest[s * 3 + a] / FW.countsPerG).toFixed(4);
      row.insertCell().textContent = Number.isFinite(node.acq.fs[s]) ? node.acq.fs[s].toFixed(3) : "—";
    }
  }
  function showWindows() {
    const table = $("windows");
    if (!table.tHead.rows.length) {
      const head = table.tHead.insertRow();
      head.insertCell().outerHTML = "<th>window</th>";
      for (let s = 0; s < 3; s++) for (let a = 0; a < 3; a++) head.insertCell().outerHTML = "<th>" + SENSOR_NAMES[s] + " " + AXIS_NAMES[a] + "</th>";
    }
    const body = table.tBodies[0];
    body.replaceChildren();
    $("windowsDone").textContent = node.id ? node.id + " · " + node.completed + " of 10 analysed" : "";
    for (let w = 0; w < node.completed; w++) {
      const row = body.insertRow();
      row.insertCell().textContent = String(w + 1);
      for (let s = 0; s < 3; s++)
        for (let a = 0; a < 3; a++) {
          const r = node.results[w][s][a], cell = row.insertCell();
          cell.textContent = r && r.fft.valid ? r.fft.frequencyHz.toFixed(3) : r ? r.fft.status : "";
          cell.className = r && r.fft.valid && r.timing ? "ok" : "bad";
        }
    }
    if (node.completed && ["AWAITING_COUNT", "COMPLETE"].includes(node.state)) {
      const row = body.insertRow();
      row.insertCell().textContent = "median";
      for (let s = 0; s < 3; s++)
        for (let a = 0; a < 3; a++) {
          const cell = row.insertCell(), value = node.medians[s][a];
          cell.textContent = Number.isFinite(value) ? value.toFixed(3) : "none";
          cell.className = Number.isFinite(value) ? "ok" : "bad";
          cell.style.fontWeight = "700";
        }
    }
  }

  // ---------------------------------------------------------------- filter test
  function drawFilter() {
    if (!filterResult) return;
    const series = [
      { x: filterResult.without[filterAxis].frequency, y: filterResult.without[filterAxis].mg, color: "#ff6b5e", label: "one sample in 39, no filter" },
      { x: filterResult.withFilter[filterAxis].frequency, y: filterResult.withFilter[filterAxis].mg, color: "#7ee787", label: "through the firmware's filter" },
    ];
    Chart.draw($("filterChart"), { series, xMin: 0, xMax: 30, yMin: 0.002, yMax: 20, yLog: true, xLabel: "Hz", yLabel: "mg (amplitude)",
      markers: modeMarkers(), title: "Sensor A, node " + AXIS_NAMES[filterAxis] + " axis (click a row of the table to change the axis)" });
  }
  function runFilterTest() {
    $("runFilter").disabled = true;
    const options = JSON.parse(JSON.stringify(node.signalOptions)), seconds = 120, total = Math.round(seconds * E.ADC_RATE);
    const make = (filterOn) => {
      const run = { signal: new E.Signal(JSON.parse(JSON.stringify(options))), decimator: new E.Decimator(), counts: new Int32Array(9), kept: [[], [], []], done: 0 };
      run.decimator.filterOn = filterOn;
      return run;
    };
    const runs = [make(true), make(false)];
    const chunk = () => {
      for (const run of runs) {
        const until = Math.min(total, run.done + 60000);
        for (; run.done < until; run.done++) {
          run.signal.next(run.counts);
          if (run.decimator.push(run.counts)) for (let a = 0; a < 3; a++) run.kept[a].push(run.decimator.output[a]);
        }
      }
      $("filterBusy").textContent = "making " + seconds + " s of signal twice: " + Math.round(100 * runs[1].done / total) + " %";
      if (runs[1].done < total) { setTimeout(chunk, 0); return; }
      const finish = (run) => run.kept.map((samples) => {
        const array = Float32Array.from(samples), spectrum = E.spectrumForDisplay(array, E.OUTPUT_RATE, 8192);
        const rule = E.analyzeAxis(array.slice(-Math.round(60 * E.OUTPUT_RATE)), E.OUTPUT_RATE, 0.5, 20, FW.tieTolerance);
        return { frequency: spectrum.frequency, mg: Array.from(spectrum.amplitude, (value) => Math.max(value * MG_PER_COUNT, 1e-5)), hz: rule.frequencyHz };
      });
      filterResult = { withFilter: finish(runs[0]), without: finish(runs[1]) };
      const body = $("filterTable").tBodies[0];
      body.replaceChildren();
      for (let a = 0; a < 3; a++) {
        const row = body.insertRow(), mode = options.modes.filter((entry) => entry.direction[a] > 0 && entry.rmsG > 0)
          .sort((p, q) => q.rmsG * q.direction[a] - p.rmsG * p.direction[a])[0];
        row.style.cursor = "pointer";
        row.onclick = () => { filterAxis = a; drawFilter(); };
        row.insertCell().textContent = AXIS_NAMES[a];
        const good = row.insertCell(), bad = row.insertCell();
        good.textContent = filterResult.withFilter[a].hz.toFixed(3) + " Hz";
        bad.textContent = filterResult.without[a].hz.toFixed(3) + " Hz";
        const near = (hz) => mode && Math.abs(hz - mode.hz) <= Math.max(0.1, 2 * mode.damping * mode.hz);   // on the mode's own hump
        good.className = near(filterResult.withFilter[a].hz) ? "ok" : "bad";
        bad.className = near(filterResult.without[a].hz) ? "ok" : "bad";
        row.insertCell().textContent = mode ? mode.hz.toFixed(2) + " Hz" : "none on this axis";
      }
      const fold = foldedHz(options.toneHz);
      $("filterNote").textContent = options.toneG > 0 && options.toneHz > E.OUTPUT_RATE / 2
        ? "The " + options.toneHz + " Hz tone is above half the stored rate (50.08 Hz). Without the filter it lands at " + fold.toFixed(2) +
          " Hz, inside the band that is searched, and can be taken for the bridge. The filter is at least 83 dB down from 80.16 Hz upward (decimator_coeffs.h)."
        : "Set a tone above 50 Hz on the Signal lab page (the default is 110 Hz, 5 mg) to see what the filter removes.";
      $("filterBusy").textContent = "";
      $("runFilter").disabled = false;
      drawFilter();
    };
    setTimeout(chunk, 0);
  }
  $("runFilter").onclick = runFilterTest;

  // ---------------------------------------------------------------- circuit curves
  const dB = (value) => 20 * Math.log10(Math.max(Math.abs(value), 1e-12));
  const CIRCUITS = {
    s1_signal_path: { title: "S1 · sensor output to converter input", unit: "dB", colors: ["#7ee787", "#6cb6ff", "#ffb454", "#8b98a5", "#ff6b5e"],
      note: (s) => "One axis of the ADXL335 (32 kΩ inside the chip, 100 nF outside) loaded by the converter's input. Nominal: gain " +
        s.S1_signal_path.nominal.dcGain + " at low frequency, 3 dB down at " + s.S1_signal_path.nominal.minus3dB_Hz + " Hz, " +
        (100 * s.S1_signal_path.nominal.relativeGain["20 Hz"]).toFixed(1) + " % of that at 20 Hz. The other curves are the part tolerances, no converter load, and a 4 MHz clock." },
    s2_supply_rejection: { title: "S2 · supply noise reaching the reading", unit: "dB", colors: ["#8b98a5", "#7ee787", "#6cb6ff", "#ffb454", "#ff6b5e", "#d2a8ff"],
      note: (s) => "How much of a disturbance on the 3.3 V analog supply appears across the converter input. As built (revision C): " +
        s.S2_supply_noise_to_adc_input_dB.revC_C16_4u7["1 Hz"] + " dB at 1 Hz and " + s.S2_supply_noise_to_adc_input_dB.revC_C16_4u7["10 Hz"] +
        " dB at 10 Hz. Without the mid-supply reference following the supply it would be " + s.S2_supply_noise_to_adc_input_dB.no_reference_tracking["1 Hz"] + " dB." },
    s3_sensor_supply_filter: { title: "S3 · the sensor's supply filter", unit: "dB", colors: ["#8b98a5", "#7ee787", "#6cb6ff"],
      note: (s) => "100 Ω and the two capacitors at each ADXL335: 3 dB down at " + s.S3_sensor_supply_filter.revC_100R.minus3dB_Hz + " Hz, " +
        s.S3_sensor_supply_filter.revC_100R.dB["1e+06 Hz"] + " dB at 1 MHz. It costs " + s.S3_sensor_supply_filter.staticDrop_mV.revC_100R + " mV of supply." },
    s4_en_delay: { title: "S4 · EN pin after power-on", unit: "V",
      note: (s) => "The module's EN pin must rise after the supply is steady. With R6 = 4.3 kΩ as drawn EN reaches 0.75 × VDD after " +
        s.S4_en_delay.R6_4k3_as_drawn.EN_reaches_0p75VDD_ms + " ms; the rail is at 3.0 V after " + s.S4_en_delay.R6_4k3_as_drawn.rail_reaches_3V0_ms + " ms. " + s.S4_en_delay.requirement + "." },
    s5_axis_crosstalk: { title: "S5 · leakage between axes", unit: "dB", colors: ["#7ee787", "#ff6b5e"],
      note: (s) => "A signal on X appearing on Y through the shared mid-supply reference: " + s.S5_axis_crosstalk_dB["10 Hz"] + " dB at 10 Hz. " + s.S5_note + "." },
  };
  function drawCircuit(name) {
    const info = CIRCUITS[name], table = window.SHM_CIRCUITS.tables[name], series = [];
    document.querySelectorAll("#circuitButtons button").forEach((button) => button.classList.toggle("on", button.dataset.name === name));
    if (name === "s4_en_delay") {
      const colors = { v_en: ["#7ee787", "#6cb6ff"], v_3v3: ["#ffb454", "#ff6b5e"] };
      Object.entries(table.cases).forEach(([label, rows], index) => {
        series.push({ x: rows.map((row) => row[0] * 1000), y: rows.map((row) => row[1]), color: colors.v_en[index], label: "EN, " + label.replaceAll("_", " ") });
        if (!index) series.push({ x: rows.map((row) => row[0] * 1000), y: rows.map((row) => row[2]), color: colors.v_3v3[0], label: "3.3 V rail" });
      });
      Chart.draw($("circuitChart"), { series, xMin: 0, xMax: 30, xLabel: "milliseconds after power is applied", yLabel: "volts", title: info.title });
    } else {
      const columns = name === "s5_axis_crosstalk" ? [1, 2] : table.columns.map((column, index) => index).slice(1);
      columns.forEach((column, index) => series.push({ x: table.rows.map((row) => row[0]), y: table.rows.map((row) => dB(row[column])),
        color: info.colors[index % info.colors.length], label: table.columns[column].replace(/^gain_/, "").replaceAll("_", " ") }));
      Chart.draw($("circuitChart"), { series, xLog: true, xLabel: "Hz", yLabel: "dB", title: info.title });
    }
    $("circuitNote").textContent = info.note(window.SHM_CIRCUITS.summary) + " Simulation of a simplified equivalent circuit, not a measurement of a board.";
  }
  for (const [name, info] of Object.entries(CIRCUITS)) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.name = name;
    button.textContent = info.title;
    button.onclick = () => { drawCircuit.current = name; drawCircuit(name); };
    $("circuitButtons").append(button);
  }
  drawCircuit.current = "s1_signal_path";

  // ---------------------------------------------------------------- tabs
  function showTab(name) {
    document.querySelectorAll(".tabs button").forEach((button) => button.classList.toggle("on", button.dataset.tab === name));
    document.querySelectorAll(".tab").forEach((tab) => tab.classList.toggle("on", tab.id === "tab-" + name));
    const frame = document.querySelector("#tab-" + name + " iframe");
    if (frame && !frame.src) frame.src = frame.dataset.src;
    if (name === "circuits") drawCircuit(drawCircuit.current);
    if (name === "filter") { if (filterResult) drawFilter(); else runFilterTest(); }
    showTab.current = name;
  }
  document.querySelectorAll(".tabs button").forEach((button) => { button.onclick = () => showTab(button.dataset.tab); });
  window.addEventListener("resize", () => { if (showTab.current === "circuits") drawCircuit(drawCircuit.current); if (showTab.current === "filter") drawFilter(); });

  $("facts").textContent = "Read from the firmware: " + FW.firTaps.length + " taps, one sample in " + FW.decimation + ", " + E.ADC_RATE + " to " +
    E.OUTPUT_RATE.toFixed(4) + " samples per second, " + FW.countsPerG + " counts per g, clip flag at " + FW.clipCounts + " counts.";

  // ---------------------------------------------------------------- run
  fillControls();
  if (params.has("speed")) { $("speed").value = params.get("speed"); node.speed = Number($("speed").value) || 1; }
  // Address options: ?tab=dashboard|span|filter|circuits|about  ?speed=60  ?demo=1 (runs a whole session as the button does)
  // ?warm=90 (seconds of signal made before the first picture)  ?session=1 (a whole session made before the first picture)
  const runFor = (seconds) => { for (let n = Math.round(seconds * E.ADC_RATE); n > 0; n--) node.convert(); };
  if (params.has("session") && !node.busy() && node.state !== "AWAITING_COUNT") {
    node.synchronous = true;
    send("/api/session/precheck");
    runFor(10.5);
    send("/api/session/start", startForm());
    runFor(606.5);
    send("/api/session/finalize", { session_id: node.id, vehicle_count: params.get("vehicles") || "0" });
    node.synchronous = false;
  }
  if (params.has("warm")) runFor(Math.min(900, Math.max(0, Number(params.get("warm")) || 0)));
  showTab(params.get("tab") || "lab");
  if (params.has("demo")) setTimeout(() => $("whole").click(), 300);
  let last = performance.now(), lastSlow = 0, lastRule = 0, made = 0, madeSince = last;
  function frame(now) {
    const elapsed = Math.min(now - last, 100);
    last = now;
    made += node.advance(elapsed);
    driveWholeSession();
    if (now - madeSince > 1000) {
      const reached = made / E.ADC_RATE / ((now - madeSince) / 1000);
      $("rate").textContent = node.speed && reached < node.speed * 0.8 ? "this PC reaches " + reached.toFixed(1) + "×" : "";
      made = 0;
      madeSince = now;
    }
    if (showTab.current === "lab") {
      drawScope();
      if (now - lastSlow > 400) { lastSlow = now; drawSpectrum(); showWindows(); }
      if (now - lastRule > 2500) { lastRule = now; showRule(); }
    }
    showStatus();
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
