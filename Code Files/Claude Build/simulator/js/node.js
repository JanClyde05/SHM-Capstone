// A node that exists only in this browser tab. It answers the same routes as the firmware's web server
// (session.cpp, web_server.cpp) and keeps the same states, checks, files and wording, so the node's own dashboard
// and the SPAN app can be used against it. Its samples come from engine.js: a made-up signal, not a sensor.
(function (global) {
  "use strict";
  const E = global.SHM_ENGINE, FW = E.FW;
  const AXES = ["x", "y", "z"], GROUPS = ["NEAR_ZERO", "MEDIUM", "HEAVY"];
  const STORE = "shm-simulator-v1";
  const SESSION_US = FW.sessionSeconds * 1e6, WINDOW_US = FW.windowSeconds * 1e6;
  const MAX_INSTANTS = 61000;
  const FRONT_END = "SIMULATED on a PC: made-up signal through the firmware's arithmetic (no board, no sensor)";
  const QC_CODES = ["CLIPPING", "SAMPLE_INDEX_GAP", "WINDOW_TIMING", "OPERATOR_OR_ACQUISITION_ABORT", "RAW_CAPACITY",
    "ACQUISITION_INTEGRITY", "INCOMPLETE_WINDOW_SET", "PERSISTENCE_INCOMPLETE"];

  const finiteOrNull = (value) => (Number.isFinite(value) ? value : null);
  const fixed = (value, digits) => (Number.isFinite(value) ? value.toFixed(digits) : "");

  function parseNumber(text) {
    if (text === undefined || text === null || String(text).trim() === "") return NaN;
    const value = Number(String(text).trim());
    return Number.isFinite(value) ? value : NaN;
  }
  function parseCount(text) {
    const value = parseNumber(text);
    return Number.isFinite(value) && value >= 0 && value <= 1000000 && Math.floor(value) === value ? value : NaN;
  }

  // SHA-256, for the same purpose as in the firmware: one short name for one exact set of settings.
  function sha256(text) {
    const K = new Uint32Array(64), bytes = new TextEncoder().encode(text);
    let prime = 2, found = 0;
    const fractional = (x) => ((x - Math.floor(x)) * 4294967296) >>> 0;
    const H = new Uint32Array(8);
    while (found < 64) {
      let isPrime = true;
      for (let d = 2; d * d <= prime; d++) if (prime % d === 0) { isPrime = false; break; }
      if (isPrime) {
        if (found < 8) H[found] = fractional(Math.sqrt(prime));
        K[found++] = fractional(Math.cbrt(prime));
      }
      prime++;
    }
    const length = bytes.length, padded = new Uint8Array(((length + 9 + 63) >> 6) << 6);
    padded.set(bytes);
    padded[length] = 0x80;
    const view = new DataView(padded.buffer);
    view.setUint32(padded.length - 4, (length * 8) >>> 0);
    view.setUint32(padded.length - 8, Math.floor(length / 536870912));
    const w = new Uint32Array(64), rotr = (x, n) => (x >>> n) | (x << (32 - n));
    for (let offset = 0; offset < padded.length; offset += 64) {
      for (let i = 0; i < 16; i++) w[i] = view.getUint32(offset + i * 4);
      for (let i = 16; i < 64; i++) {
        const s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3);
        const s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
      }
      let [a, b, c, d, e, f, g, h] = H;
      for (let i = 0; i < 64; i++) {
        const t1 = (h + (rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)) + ((e & f) ^ (~e & g)) + K[i] + w[i]) >>> 0;
        const t2 = ((rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) >>> 0;
        h = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = b; b = a; a = (t1 + t2) >>> 0;
      }
      H[0] += a; H[1] += b; H[2] += c; H[3] += d; H[4] += e; H[5] += f; H[6] += g; H[7] += h;
    }
    return Array.from(H, (value) => value.toString(16).padStart(8, "0")).join("");
  }

  function crc32(bytes) {
    let c = 0xffffffff;
    for (let i = 0; i < bytes.length; i++) {
      c ^= bytes[i];
      for (let b = 0; b < 8; b++) c = (c >>> 1) ^ (0xedb88320 & -(c & 1));
    }
    return (c ^ 0xffffffff) >>> 0;
  }

  class SimulatedNode {
    constructor(options) {
      this.persist = !(options && options.persist === false);   // false: nothing is read from or written to the browser's storage
      this.signalOptions = E.defaultSignal();
      this.signal = new E.Signal(this.signalOptions);
      this.decimator = new E.Decimator();
      this.counts = new Int32Array(9);
      this.conversions = 0;                 // simulated time since "power on" = conversions * 256 microseconds
      this.pendingConversions = 0;
      this.speed = 1;
      this.synchronous = false;             // true: windows are analysed at once (used by the self-check)
      this.bootEpoch = Math.floor(Date.now() / 1000);
      this.recentSize = 8192;
      this.recent = Array.from({ length: 9 }, () => new Float32Array(this.recentSize));
      this.recentAt = 0;
      this.recentCount = 0;
      this.config = { bandLo: 0.5, bandHi: 20, timingToleranceUs: 500, cutoff1: 0, cutoff2: 0, frozen: false };
      this.frozenStation = "";
      this.frozenOrientation = "";
      this.sequence = 0;
      this.sessions = {};
      this.state = "IDLE";
      this.message = "Run a ten-second precheck before a session.";
      this.id = "";
      this.prechecked = false;
      this.baseline = new E.Baseline();
      this.clearSession();
      this.load();
      this.hash = this.configHash(this.config);
      this.reloadBaseline();
      this.resetAcquisition();
    }

    // ------------------------------------------------------------------ time and acquisition
    nowUs() {
      return this.conversions * E.CONVERSION_US;
    }
    resetAcquisition() {
      this.decimator.reset();
      this.acq = { ready: true, counts: [0, 0, 0], clips: [0, 0, 0], firstUs: [0, 0, 0], lastUs: [0, 0, 0], fs: [NaN, NaN, NaN],
        latest: new Int16Array(9), sampleIndex: [0, 0, 0] };
    }
    applySignal(options) {
      Object.assign(this.signalOptions, options || {});
      this.signal = new E.Signal(this.signalOptions);
      this.resetAcquisition();
      this.prechecked = false;
    }
    setFilter(on) {
      this.decimator.filterOn = !!on;
      this.resetAcquisition();
      this.prechecked = false;
    }
    // Let simulated time pass: wallMs of real time at the chosen speed. Returns the conversions made.
    advance(wallMs) {
      this.pendingConversions += (wallMs / 1000) * this.speed * E.ADC_RATE;
      let todo = Math.min(Math.floor(this.pendingConversions), 400000);
      this.pendingConversions = Math.min(this.pendingConversions - todo, E.ADC_RATE);
      const made = todo;
      while (todo-- > 0) this.convert();
      return made;
    }
    convert() {
      this.signal.next(this.counts);
      this.conversions++;
      if (!this.decimator.push(this.counts)) return;
      const stamp = this.nowUs(), out = this.decimator.output, acq = this.acq;
      for (let s = 0; s < 3; s++) {
        acq.counts[s]++;
        if (this.decimator.flags[s]) acq.clips[s]++;
        if (!acq.firstUs[s]) acq.firstUs[s] = stamp;
        acq.lastUs[s] = stamp;
        if (acq.counts[s] > 1) acq.fs[s] = (acq.counts[s] - 1) * 1e6 / (acq.lastUs[s] - acq.firstUs[s]);
      }
      acq.latest.set(out);
      for (let c = 0; c < 9; c++) this.recent[c][this.recentAt] = out[c];
      this.recentAt = (this.recentAt + 1) % this.recentSize;
      if (this.recentCount < this.recentSize) this.recentCount++;
      if (this.capture && stamp >= this.startUs && stamp < this.startUs + SESSION_US) {
        if (this.instants < MAX_INSTANTS) {
          const at = this.instants++;
          this.rawStamp[at] = stamp;
          this.rawXyz.set(out, at * 9);
          for (let s = 0; s < 3; s++) {
            this.rawFlags[at * 3 + s] = this.decimator.flags[s];
            this.rawIndex[at * 3 + s] = acq.sampleIndex[s];
          }
        } else {
          this.capacityExceeded = true;
          this.capture = false;
        }
      }
      for (let s = 0; s < 3; s++) acq.sampleIndex[s]++;
      this.update();
    }
    // The newest `count` stored samples of one channel (sensor * 3 + axis), oldest first, in counts.
    recentSamples(channel, count) {
      const n = Math.min(count, this.recentCount), out = new Float32Array(n);
      for (let i = 0; i < n; i++) out[i] = this.recent[channel][(this.recentAt - n + i + this.recentSize) % this.recentSize];
      return out;
    }

    // ------------------------------------------------------------------ session (session.cpp)
    clearSession() {
      this.capture = false;
      this.capacityExceeded = false;
      this.instants = 0;
      this.rawStamp = this.rawStamp || new Float64Array(MAX_INSTANTS);
      this.rawXyz = this.rawXyz || new Int16Array(MAX_INSTANTS * 9);
      this.rawFlags = this.rawFlags || new Uint8Array(MAX_INSTANTS * 3);
      this.rawIndex = this.rawIndex || new Uint32Array(MAX_INSTANTS * 3);
      this.results = Array.from({ length: 10 }, () => Array.from({ length: 3 }, () => [null, null, null]));
      this.completed = 0;
      this.sealed = 0;
      this.jobs = [];
      this.working = false;
      this.startUs = 0;
      this.epochStart = 0;
      this.actualDuration = 0;
      this.qcMask = 0;
      this.vehicleCount = 0;
      this.rawCrc = 0;
      this.finalized = false;
      this.aborted = false;
      this.technicalValid = true;
      this.rawSaved = false;
      this.group = -1;
      this.medians = Array.from({ length: 3 }, () => [NaN, NaN, NaN]);
      this.reviewStates = Array.from({ length: 3 }, () => ["NO BASELINE YET", "NO BASELINE YET", "NO BASELINE YET"]);
    }
    busy() {
      return ["PRECHECK", "ARMED", "RECORDING", "PROCESSING"].includes(this.state);
    }
    configHash(c) {
      let s = "SHM2|" + FW.simulatedVersion + "|N16R8|ADXL335+ADS131M04|OSR1024|DEC39|FIR352|GAIN1|DRDY-A|AXES-NODE|";
      s += "SIMULATED-FRONT-END|PC-SIMULATOR|600|60|HANN-SYMMETRIC|DFT-DIRECT|MAX-BIN|";
      s += c.bandLo.toFixed(12) + "|" + c.bandHi.toFixed(12) + "|" + c.timingToleranceUs + "|" + c.cutoff1 + "|" + c.cutoff2;
      s += "|clip" + FW.clipCounts + "|fsTolerance" + FW.fsTolerance.toFixed(12) + "|minWindows" + FW.minValidWindows +
        "|k" + FW.reviewK.toFixed(12) + "|tie" + FW.tieTolerance.toFixed(12);
      return sha256(s);
    }
    settingsJson(c) {
      return {
        nominal_fs_hz: FW.nominalFs, session_s: FW.sessionSeconds, window_s: FW.windowSeconds, band_lo_hz: c.bandLo,
        band_hi_hz: c.bandHi, timing_tolerance_us: c.timingToleranceUs, fs_tol_fraction: FW.fsTolerance, cutoff1: c.cutoff1,
        cutoff2: c.cutoff2, relative_tie_tolerance: FW.tieTolerance, clip_raw_limit: FW.clipCounts,
        min_valid_windows: FW.minValidWindows, window: "symmetric_hann", peak_rule: "largest_positive_in_band_bin",
        review_k: FW.reviewK, front_end: FRONT_END, simulated: true,
        axes: "node frame: X right, Y up (antenna side), Z out of the front, board seen from the front",
        board: "none (PC simulator)", adc_osr: 1024, decimation: FW.decimation, fir_taps: FW.firTaps.length,
        anti_alias_filter: this.decimator.filterOn, counts_per_g: FW.countsPerG, calibration: { valid: false },
        made_up_signal: JSON.parse(JSON.stringify(this.signalOptions)),
      };
    }
    update() {
      const now = this.nowUs(), acq = this.acq;
      if (this.state === "PRECHECK" && now - this.precheckAt >= FW.precheckSeconds * 1e6) {
        this.prechecked = acq.ready;
        for (let s = 0; s < 3; s++) {
          const n = acq.counts[s] - this.precheckSnapshot.counts[s];
          if (n < FW.nominalFs * FW.precheckSeconds * 0.97 || n > FW.nominalFs * FW.precheckSeconds * 1.03 ||
            acq.clips[s] !== this.precheckSnapshot.clips[s] || now - acq.lastUs[s] > 100000) this.prechecked = false;
        }
        this.state = "IDLE";
        this.message = this.prechecked ? "Precheck complete. Confirm the fixed mounting before starting."
          : "Precheck rejected. Check wiring, data-ready lines, clipping and timing.";
      }
      if (this.state === "ARMED" && now >= this.startUs) this.state = "RECORDING";
      if (this.state === "RECORDING") {
        if (this.capacityExceeded) {
          this.technicalValid = false;
          this.aborted = true;
          this.qcMask |= 16;
          this.message = "Raw buffer capacity reached.";
          this.capture = false;
          this.actualDuration = now > this.startUs ? now - this.startUs : 0;
          this.state = "PROCESSING";
        } else {
          while (this.sealed < 10) {
            const boundary = this.startUs + (this.sealed + 1) * WINDOW_US;
            if (now < boundary) break;
            if (acq.lastUs.some((last) => last < boundary)) break;
            this.jobs.push({ window: this.sealed, endInstant: this.instants });
            this.sealed++;
          }
          if (this.sealed === 10) {
            this.capture = false;
            this.actualDuration = SESSION_US;
            this.state = "PROCESSING";
            this.message = "Final window processing and record persistence.";
          }
        }
        this.work();
      }
      if (this.state === "PROCESSING") {
        this.work();
        if (this.completed === this.sealed && !this.working) this.saveFinished();
      }
    }
    // The firmware's worker task: one window at a time, nine streams each.
    work() {
      if (this.working || !this.jobs.length) return;
      if (this.synchronous) {
        while (this.jobs.length) {
          const job = this.jobs.shift();
          for (let s = 0; s < 3; s++) this.analyseSensor(job, s);
          this.completed++;
        }
        return;
      }
      this.working = true;
      const job = this.jobs.shift();
      let sensor = 0;
      const step = () => {
        this.analyseSensor(job, sensor++);
        if (sensor < 3) { setTimeout(step, 0); return; }
        this.completed++;
        this.working = false;
        this.update();
      };
      setTimeout(step, 0);
    }
    analyseSensor(job, s) {
      const lo = this.startUs + job.window * WINDOW_US, hi = lo + WINDOW_US, snapshot = this.snapshot;
      let from = -1, to = -1;
      for (let i = 0; i < job.endInstant; i++) {
        const t = this.rawStamp[i];
        if (t < lo || t >= hi) continue;
        if (from < 0) from = i;
        to = i;
      }
      const n = from < 0 ? 0 : to - from + 1;
      const first = n ? this.rawStamp[from] : 0, last = n ? this.rawStamp[to] : 0;
      let continuity = true;
      for (let i = from; n && i <= to; i++) {
        if (this.rawFlags[i * 3 + s]) continuity = false;
        if (i > from && (this.rawStamp[i] <= this.rawStamp[i - 1] || this.rawIndex[i * 3 + s] !== this.rawIndex[(i - 1) * 3 + s] + 1))
          continuity = false;
      }
      const fs = n >= 2 && last > first ? (n - 1) * 1e6 / (last - first) : NaN;
      const period = n > 1 ? (last - first) / (n - 1) : 0;
      let timing = continuity && n >= 2 && n <= 6500 && Number.isFinite(fs) && Math.abs(fs / FW.nominalFs - 1) <= FW.fsTolerance;
      timing = timing && first - lo <= 2 * period && hi - last <= 2 * period;
      timing = timing && n >= FW.nominalFs * FW.windowSeconds * (1 - FW.fsTolerance) - 2 &&
        n <= FW.nominalFs * FW.windowSeconds * (1 + FW.fsTolerance) + 2;
      for (let i = from + 1; timing && i <= to; i++)
        if (Math.abs(this.rawStamp[i] - this.rawStamp[i - 1] - period) > snapshot.timingToleranceUs) timing = false;
      for (let a = 0; a < 3; a++) {
        let fft;
        if (timing) {
          const samples = new Float32Array(n);
          for (let i = 0; i < n; i++) samples[i] = this.rawXyz[(from + i) * 9 + s * 3 + a];
          fft = E.analyzeAxis(samples, fs, snapshot.bandLo, snapshot.bandHi, FW.tieTolerance, false);
        } else {
          fft = { valid: false, status: "INVALID_PARAMETERS", sampleCount: n, fsHz: fs, frequencyHz: NaN, binSpacingHz: n ? fs / n : NaN,
            peakBin: 0, nearTie: false, bandEdge: false };
        }
        this.results[job.window][s][a] = { fft, timing, first, last };
      }
    }
    validWindows(s, a) {
      let n = 0;
      for (let w = 0; w < this.sealed; w++) {
        const r = this.results[w][s][a];
        if (r && r.fft.valid && r.timing) n++;
      }
      return n;
    }
    summarize() {
      for (let s = 0; s < 3; s++) {
        for (let i = 0; i < this.instants; i++) {
          if (this.rawFlags[i * 3 + s]) { this.technicalValid = false; this.qcMask |= 1; }
          if (i && this.rawIndex[i * 3 + s] !== this.rawIndex[(i - 1) * 3 + s] + 1) { this.technicalValid = false; this.qcMask |= 2; }
        }
        for (let a = 0; a < 3; a++) {
          const frequencies = [];
          for (let w = 0; w < this.sealed; w++) {
            const r = this.results[w][s][a];
            if (!r || !r.timing) { this.technicalValid = false; this.qcMask |= 4; }
            if (r && r.fft.valid) frequencies.push(r.fft.frequencyHz);
          }
          this.medians[s][a] = frequencies.length >= FW.minValidWindows ? E.median(frequencies) : NaN;
        }
      }
    }
    windowsCsv() {
      let text = "window_index,sensor_id,axis,sample_count,first_us,last_us,fs_est_hz,bin_spacing_hz," +
        "peak_bin,frequency_hz,valid_peak,status,timing_valid,near_tie,band_edge\n";
      for (let w = 0; w < this.sealed; w++)
        for (let s = 0; s < 3; s++)
          for (let a = 0; a < 3; a++) {
            const r = this.results[w][s][a];
            if (!r) continue;
            const f = r.fft;
            text += [w, s + 1, AXES[a], f.sampleCount, r.first, r.last, fixed(f.fsHz, 10), fixed(f.binSpacingHz, 12), f.peakBin,
              f.valid ? f.frequencyHz.toFixed(12) : "", f.valid ? 1 : 0, f.status, r.timing ? 1 : 0, f.nearTie ? 1 : 0,
              f.bandEdge ? 1 : 0].join(",") + "\n";
          }
      return text;
    }
    makeSummary() {
      const d = {
        schema_version: 2, firmware_version: FW.simulatedVersion + " (PC simulator)", session_id: this.id, mode: this.mode,
        config_hash: this.snapshotHash, config_frozen: this.snapshot.frozen, station_id: this.station, orientation: this.orientation,
        operator: this.operatorName, weather_note: this.weather, start_us: this.startUs, epoch_seconds: this.epochStart,
        duration_s: this.actualDuration / 1e6, record_count: this.instants * 3, finalized: this.finalized,
        technical_valid: this.technicalValid, aborted: this.aborted, raw_saved: this.rawSaved,
        raw_crc32_hex: this.rawCrc.toString(16).padStart(8, "0"), vehicle_count: this.finalized ? this.vehicleCount : null,
        traffic_level: this.group >= 0 ? GROUPS[this.group] : "UNCLASSIFIED", qc_mask: this.qcMask, acquisition_error: "",
        qc_reasons: QC_CODES.filter((code, bit) => this.qcMask & (1 << bit)), completed_windows: this.completed,
        message: this.message, settings: this.settingsJson(this.snapshot), streams: [],
      };
      for (let s = 0; s < 3; s++)
        for (let a = 0; a < 3; a++)
          d.streams.push({ sensor_id: s + 1, axis: AXES[a], valid_windows: this.validWindows(s, a),
            median_hz: finiteOrNull(this.medians[s][a]), baseline_state: this.reviewStates[s][a] });
      return d;
    }
    rawBytes() {
      const records = this.instants * 3, bytes = new Uint8Array(32 + records * 32), view = new DataView(bytes.buffer);
      "SHMRAW2".split("").forEach((letter, i) => view.setUint8(i, letter.charCodeAt(0)));
      view.setUint32(8, 2, true);
      view.setUint32(12, 32, true);
      view.setBigUint64(16, BigInt(Math.round(this.startUs)), true);
      view.setUint32(24, FW.sessionSeconds, true);
      view.setUint32(28, 3, true);
      let at = 32;
      for (let i = 0; i < this.instants; i++)
        for (let s = 0; s < 3; s++) {
          const stamp = BigInt(Math.round(this.rawStamp[i]));
          view.setBigUint64(at, stamp, true);
          view.setBigUint64(at + 8, stamp, true);
          view.setUint32(at + 16, this.rawIndex[i * 3 + s], true);
          view.setUint32(at + 20, i, true);
          for (let a = 0; a < 3; a++) view.setInt16(at + 24 + a * 2, this.rawXyz[i * 9 + s * 3 + a], true);
          view.setUint8(at + 30, s + 1);
          view.setUint8(at + 31, this.rawFlags[i * 3 + s]);
          at += 32;
        }
      return bytes;
    }
    saveFinished() {
      this.summarize();
      if (this.sealed !== 10 || this.completed !== 10) { this.technicalValid = false; this.qcMask |= 64; }
      if (this.aborted) { this.technicalValid = false; this.qcMask |= 8; }
      if (this.capacityExceeded) { this.technicalValid = false; this.qcMask |= 16; }
      const raw = this.rawBytes();
      this.rawCrc = crc32(raw.subarray(32));
      this.rawSaved = true;
      this.state = "AWAITING_COUNT";
      this.message = "Recording stored. Enter the concurrent vehicle tally to finalize.";
      this.sessions[this.id] = { summary: this.makeSummary(), windowsCsv: this.windowsCsv(), raw };
      this.save();
      this.resetAcquisition();
      this.prechecked = false;
    }
    reloadBaseline() {
      this.baseline.begin();
      if (!this.config.frozen) return;
      for (const stored of Object.values(this.sessions)) {
        const d = stored.summary;
        if (d.mode !== "formal" || !d.finalized || !d.technical_valid || d.config_hash !== this.hash ||
          d.station_id !== this.frozenStation || d.orientation !== this.frozenOrientation) continue;
        const g = GROUPS.indexOf(d.traffic_level);
        if (g < 0) continue;
        for (const stream of d.streams) {
          const a = AXES.indexOf(stream.axis), s = stream.sensor_id - 1;
          if (s >= 0 && s < 3 && a >= 0 && stream.median_hz !== null && stream.valid_windows >= FW.minValidWindows)
            this.baseline.add(g, s, a, stream.median_hz);
        }
      }
    }

    // ------------------------------------------------------------------ storage in this browser
    load() {
      if (!this.persist) return;
      try {
        const kept = JSON.parse(localStorage.getItem(STORE) || "null");
        if (!kept) return;
        Object.assign(this.config, kept.config || {});
        this.frozenStation = kept.frozenStation || "";
        this.frozenOrientation = kept.frozenOrientation || "";
        this.sequence = kept.sequence || 0;
        for (const [id, stored] of Object.entries(kept.sessions || {})) this.sessions[id] = { summary: stored.summary, windowsCsv: stored.windowsCsv, raw: null };
      } catch (error) {
        console.warn("stored simulator state could not be read", error);
      }
    }
    save() {
      if (!this.persist) return;
      const sessions = {};
      for (const [id, stored] of Object.entries(this.sessions)) sessions[id] = { summary: stored.summary, windowsCsv: stored.windowsCsv };
      try {
        localStorage.setItem(STORE, JSON.stringify({ config: this.config, frozenStation: this.frozenStation,
          frozenOrientation: this.frozenOrientation, sequence: this.sequence, sessions }));
      } catch (error) {
        console.warn("simulator state could not be stored", error);
      }
    }
    eraseEverything() {
      if (this.persist) localStorage.removeItem(STORE);
      this.sessions = {};
      this.sequence = 0;
      this.config = { bandLo: 0.5, bandHi: 20, timingToleranceUs: 500, cutoff1: 0, cutoff2: 0, frozen: false };
      this.frozenStation = this.frozenOrientation = "";
      this.hash = this.configHash(this.config);
      this.baseline.begin();
      this.clearSession();
      this.state = "IDLE";
      this.id = "";
      this.prechecked = false;
      this.message = "Simulated storage erased. Run a ten-second precheck before a session.";
    }

    // ------------------------------------------------------------------ routes (sessionGetJson, sessionPost)
    get(route) {
      const acq = this.acq, now = this.nowUs();
      if (route === "/api/status")
        return {
          state: this.state, fw_version: FW.simulatedVersion + " · PC", hw_rev: 0, board: "none (PC simulator)", front_end: FRONT_END,
          simulated: true, calibrated: false, session_id: this.id,
          elapsed_s: this.startUs && now > this.startUs ? Math.min((now - this.startUs) / 1e6, 600) : 0,
          starts_in_s: this.state === "ARMED" && now < this.startUs ? (this.startUs - now) / 1e6 : 0,
          hardware_ready: acq.ready, psram_ready: true, storage_ready: true, free_bytes: 12000000, precheck_ready: this.prechecked,
          message: "SIMULATED ON THIS PC, NOT A MEASUREMENT. " + this.message,
        };
      if (route === "/api/config")
        return { frozen: this.config.frozen, hash: this.hash, band_lo: this.config.bandLo, band_hi: this.config.bandHi,
          timing_tolerance_us: this.config.timingToleranceUs, cutoff1: this.config.cutoff1, cutoff2: this.config.cutoff2,
          station_id: this.frozenStation, orientation: this.frozenOrientation };
      if (route === "/api/live") {
        const d = { state: this.state, session_id: this.id, traffic_level: this.group >= 0 ? GROUPS[this.group] : "UNCLASSIFIED",
          windows_complete: this.completed, total_windows: 10, fs_est_hz: {}, sensors: [] };
        for (let s = 0; s < 3; s++) {
          const sensor = { id: s + 1, fs_est_hz: finiteOrNull(acq.fs[s]), xyz_g: [], axes: {} };
          d.fs_est_hz["imu" + (s + 1)] = finiteOrNull(acq.fs[s]);
          for (let a = 0; a < 3; a++) {
            sensor.xyz_g.push(acq.latest[s * 3 + a] / FW.countsPerG);
            const r = this.completed ? this.results[this.completed - 1][s][a] : null, valid = !!(r && r.fft.valid);
            sensor.axes[AXES[a]] = { valid_peak: valid, f_d_hz: valid ? r.fft.frequencyHz : null,
              baseline_state: this.finalized ? this.reviewStates[s][a] : "NO BASELINE YET" };
          }
          d.sensors.push(sensor);
        }
        return d;
      }
      if (route === "/api/baseline") {
        const d = { sensors: [] };
        for (let s = 0; s < 3; s++) {
          const sensor = { id: s + 1, axes: {} };
          for (let a = 0; a < 3; a++) {
            const axis = { state: this.baseline.state(this.group, s, a, NaN), levels: {} };
            for (let g = 0; g < 3; g++) {
              const b = this.baseline.summary(g, s, a);
              axis.levels[GROUPS[g]] = { n: b.n, mean_hz: finiteOrNull(b.meanHz), sd_hz: finiteOrNull(b.sdHz), cv_pct: finiteOrNull(b.cvPct),
                descriptive_lo_hz: finiteOrNull(b.descriptiveLo), descriptive_hi_hz: finiteOrNull(b.descriptiveHi),
                review_lo_hz: finiteOrNull(b.reviewLo), review_hi_hz: finiteOrNull(b.reviewHi), state: this.baseline.state(g, s, a, NaN) };
            }
            sensor.axes[AXES[a]] = axis;
          }
          d.sensors.push(sensor);
        }
        return d;
      }
      if (route === "/api/sessions") {
        const sessions = [];
        if (!this.busy())
          for (const stored of Object.values(this.sessions)) {
            const d = stored.summary;
            sessions.push({ session_id: d.session_id, mode: d.mode, traffic_level: d.traffic_level, valid: d.technical_valid,
              duration_s: d.duration_s, vehicle_count: d.vehicle_count, finalized: d.finalized, simulated: true });
          }
        return { sessions };
      }
      return null;
    }
    post(route, f) {
      const respond = (message, status) => ({ status: status || 200, body: { message } });
      if (route === "/api/session/precheck") {
        if (this.busy() || this.state === "AWAITING_COUNT") return respond("Finish the current session first.", 409);
        this.resetAcquisition();
        this.precheckSnapshot = { counts: this.acq.counts.slice(), clips: this.acq.clips.slice() };
        this.precheckAt = this.nowUs();
        this.prechecked = false;
        this.state = "PRECHECK";
        this.message = "Ten-second acquisition precheck in progress.";
        return respond(this.message);
      }
      if (route === "/api/config/freeze") {
        if (this.busy() || this.state === "AWAITING_COUNT") return respond("Configuration is locked during a session.", 409);
        const lo = parseNumber(f.band_lo), hi = parseNumber(f.band_hi), tol = parseNumber(f.timing_tolerance_us);
        const c1 = parseCount(f.cutoff1), c2 = parseCount(f.cutoff2);
        if (f.confirm !== "FREEZE" || !Number.isFinite(lo) || !Number.isFinite(hi) || !Number.isFinite(tol) || tol < 50 || tol > 2000 ||
          Math.floor(tol) !== tol || !Number.isFinite(c1) || !Number.isFinite(c2) || c2 <= c1 || lo <= 0 || hi <= lo ||
          hi >= FW.nominalFs * (1 - FW.fsTolerance) / 2 || !f.station_id || !f.orientation)
          return respond("Enter verified pilot settings, distinct count cutoffs, station and orientation.", 400);
        this.config = { bandLo: lo, bandHi: hi, timingToleranceUs: tol, cutoff1: c1, cutoff2: c2, frozen: true };
        this.frozenStation = f.station_id;
        this.frozenOrientation = f.orientation;
        this.hash = this.configHash(this.config);
        this.reloadBaseline();
        this.resetAcquisition();
        this.prechecked = false;
        this.save();
        return respond("Pilot settings frozen; run a new precheck before formal acquisition.");
      }
      if (route === "/api/session/start") {
        if (this.busy() || this.state === "AWAITING_COUNT") return respond("Finish the current session first.", 409);
        if (!this.prechecked || !this.acq.ready) return respond("Precheck, sensors, PSRAM and storage must be ready.", 409);
        if (f.mode !== "pilot" && f.mode !== "formal") return respond("Choose pilot or formal.", 400);
        if (!f.station_id || !f.orientation) return respond("Record the station and board orientation.", 400);
        if (f.mode === "formal" && (!this.config.frozen || f.station_id !== this.frozenStation || f.orientation !== this.frozenOrientation))
          return respond("Formal sessions require frozen matching station and orientation.", 409);
        do { this.id = "S" + (++this.sequence); } while (this.sessions[this.id]);
        this.resetAcquisition();
        this.clearSession();
        this.snapshot = Object.assign({}, this.config);
        this.snapshotHash = this.hash;
        this.mode = f.mode;
        this.station = f.station_id;
        this.orientation = f.orientation;
        this.operatorName = f.operator || "";
        this.weather = f.weather_note || "";
        const epoch = parseNumber(f.epoch);
        if (epoch > 0) this.bootEpoch = Math.floor(epoch - this.nowUs() / 1e6);
        this.startUs = this.nowUs() + 5000000;
        this.epochStart = Math.floor(this.bootEpoch + this.nowUs() / 1e6) + 5;
        this.capture = true;
        this.prechecked = false;
        this.state = "ARMED";
        this.message = "Five-second countdown; tally vehicles for the same 600-second interval.";
        return respond(this.message);
      }
      if (route === "/api/session/stop") {
        if (this.state !== "ARMED" && this.state !== "RECORDING") return respond("No active recording.", 409);
        this.capture = false;
        this.aborted = true;
        this.technicalValid = false;
        this.actualDuration = this.nowUs() > this.startUs ? this.nowUs() - this.startUs : 0;
        this.state = "PROCESSING";
        this.message = "Operator stopped the recording; retained as an incomplete record.";
        const said = this.message;
        this.update();
        return respond(said);
      }
      if (route === "/api/session/finalize") {
        const count = parseCount(f.vehicle_count);
        if (this.state !== "AWAITING_COUNT" || f.session_id !== this.id) {
          const stored = this.sessions[f.session_id];
          if (this.busy() || !stored) return respond("Stored session is not available for count entry.", 409);
          const d = stored.summary;
          if (d.finalized) return respond("Summary unreadable or already finalized.", 409);
          if (!Number.isFinite(count)) return respond("Enter an integer tally.", 400);
          const group = d.config_frozen ? (count <= d.settings.cutoff1 ? 0 : count <= d.settings.cutoff2 ? 1 : 2) : -1;
          d.vehicle_count = count;
          d.traffic_level = group >= 0 ? GROUPS[group] : "UNCLASSIFIED";
          d.finalized = true;
          const compare = d.technical_valid && d.mode === "formal" && d.config_hash === this.hash &&
            d.station_id === this.frozenStation && d.orientation === this.frozenOrientation;
          for (const stream of d.streams) {
            const a = AXES.indexOf(stream.axis), s = stream.sensor_id - 1;
            stream.baseline_state = compare && s >= 0 && s < 3 && a >= 0 && stream.median_hz !== null
              ? this.baseline.state(group, s, a, stream.median_hz) : "NO BASELINE YET";
          }
          this.save();
          this.reloadBaseline();
          this.prechecked = false;
          return respond("Stored session count finalized.");
        }
        if (!Number.isFinite(count)) return respond("Enter the current stored session ID and a nonnegative integer tally.", 400);
        this.vehicleCount = count;
        this.finalized = true;
        this.group = this.snapshot.frozen ? (count <= this.snapshot.cutoff1 ? 0 : count <= this.snapshot.cutoff2 ? 1 : 2) : -1;
        for (let s = 0; s < 3; s++)
          for (let a = 0; a < 3; a++)
            this.reviewStates[s][a] = this.technicalValid && this.mode === "formal" && this.snapshotHash === this.hash &&
              this.station === this.frozenStation && this.orientation === this.frozenOrientation && Number.isFinite(this.medians[s][a])
              ? this.baseline.state(this.group, s, a, this.medians[s][a]) : "NO BASELINE YET";
        this.message = "Session finalized and retained.";
        this.sessions[this.id].summary = this.makeSummary();
        this.save();
        this.reloadBaseline();
        this.state = "COMPLETE";
        return respond("Session finalized. Back up raw, windows and summary.");
      }
      return null;
    }

    // What the dashboard's fetch() and the app's bridge call.
    handle(method, url, form) {
      const path = String(url).replace(/^https?:\/\/[^/]+/, "").split("?")[0];
      if (method === "GET") {
        const body = this.get(path);
        return body ? { status: 200, body } : { status: 404, body: { message: "Resource is unavailable." } };
      }
      return this.post(path, form || {}) || { status: 404, body: { message: "Operation is unavailable." } };
    }
    fetch(url, options) {
      const method = (options.method || "GET").toUpperCase(), form = {};
      if (options.body) new URLSearchParams(options.body).forEach((value, key) => { form[key] = value; });
      const answer = this.handle(method, url, form);
      return Promise.resolve({ ok: answer.status >= 200 && answer.status < 300, status: answer.status, json: () => Promise.resolve(answer.body) });
    }
    request(method, path, form) {
      const answer = this.handle(method, path, form);
      return Promise.resolve(answer.status === 404 ? { error: answer.body.message } : answer.body);
    }
    file(id, kind) {
      const stored = this.sessions[id];
      if (!stored) return null;
      if (kind === "summary") return { name: id + "_summary.json", type: "application/json", data: JSON.stringify(stored.summary, null, 1) };
      if (kind === "windows") return { name: id + "_windows.csv", type: "text/csv", data: stored.windowsCsv };
      if (kind === "raw" && stored.raw) return { name: id + "_raw.shmb", type: "application/octet-stream", data: stored.raw };
      return null;
    }
    download(href) {
      const found = /\/api\/sessions\/([^/]+)\/(raw|summary|windows)/.exec(href || "");
      const file = found && !this.busy() ? this.file(found[1], found[2]) : null;
      if (!file) {
        alert(found && found[2] === "raw" ? "The raw file of a simulated session is kept only until this page is reloaded." : "That file is not available.");
        return false;
      }
      const link = document.createElement("a");
      link.href = URL.createObjectURL(new Blob([file.data], { type: file.type }));
      link.download = "SIMULATED_" + file.name;
      document.body.append(link);
      link.click();
      setTimeout(() => { URL.revokeObjectURL(link.href); link.remove(); }, 1000);
      return true;
    }
  }

  global.SHM_NODE = { SimulatedNode, sha256, crc32 };
})(window);
