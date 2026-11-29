// The arithmetic of the node, written again in JavaScript so that it can be watched on a PC.
// It follows the firmware file by file: sim_frontend.cpp (the made-up signal), acquisition.cpp (filter, one sample
// in 39, node frame), dsp.cpp (window, transform, largest bin, median) and baseline.cpp (the running statistics).
// The filter taps, rates, scale and axis map come from the firmware's own headers through generated/firmware.js.
// It is the same method in double precision; the firmware works in single precision, so the last digits can differ.
// Nothing here is a measurement.
(function (global) {
  "use strict";
  const FW = global.SHM_FIRMWARE;
  const ADC_RATE = FW.adcClockHz / 2 / FW.osr;            // 3906.25 conversions per second
  const DECIMATION = FW.decimation;                       // 39
  const OUTPUT_RATE = ADC_RATE / DECIMATION;              // 100.16 stored samples per second
  const CONVERSION_US = 1e6 / ADC_RATE;                   // 256 microseconds exactly
  const TAPS = Float32Array.from(FW.firTaps);
  const COUNTS_24_PER_G = FW.countsPerG * 256;

  const lround = (x) => (x < 0 ? -Math.round(-x) : Math.round(x));   // C's lround: halves away from zero
  const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));

  class Random {
    constructor(seed) {
      this.state = (seed >>> 0) || 0x2C0FFEE5;
    }
    next() {
      let x = this.state;
      x ^= x << 13; x >>>= 0;
      x ^= x >>> 17;
      x ^= x << 5; x >>>= 0;
      this.state = x;
      return x;
    }
    gaussian() {
      const a = this.next(), b = this.next();
      return ((a & 0xFFFF) + (a >>> 16) + (b & 0xFFFF) + (b >>> 16) - 131070) / 37837.2;
    }
  }

  function defaultSignal() {
    const s = FW.signal;
    return {
      modes: s.modes.map((mode) => ({ hz: mode.hz, damping: mode.damping, rmsG: mode.rmsG, direction: mode.direction.slice() })),
      level: 1,
      toneHz: s.toneHz,
      toneG: s.toneG,
      noise: true,
      up: "+Z",
      seed: s.seed,
    };
  }

  // sim_frontend.cpp
  class Signal {
    constructor(options) {
      this.options = options || defaultSignal();
      this.selfTest = false;
      this.restart();
    }
    restart() {
      const o = this.options, s = FW.signal;
      this.random = new Random(o.seed);
      const modelRate = ADC_RATE / DECIMATION;
      this.modes = o.modes.map((mode) => {
        const theta = 2 * Math.PI * mode.hz / modelRate;
        const radius = Math.exp(-mode.damping * theta);
        const a1 = 2 * radius * Math.cos(theta), a2 = -radius * radius;
        const variance = (1 - a2) / ((1 + a2) * ((1 - a2) * (1 - a2) - a1 * a1));
        return { a1, a2, drive: mode.rmsG / Math.sqrt(variance), y1: 0, y2: 0, previous: 0, next: 0, direction: mode.direction };
      });
      for (let n = 0; n < 6000; n++) this.advanceModes();
      this.gravity = [0, 0, 0];
      const axis = "XYZ".indexOf(o.up[1]);
      this.gravity[axis < 0 ? 2 : axis] = o.up[0] === "-" ? -1 : 1;
      this.filterShare = 1 - Math.exp(-2 * Math.PI * s.outputFilterHz / ADC_RATE);
      this.noiseStep = s.noiseGPerRootHz.map((density) => (o.noise ? density * Math.sqrt(ADC_RATE / 2) : 0));
      this.filterState = [new Float64Array(3), new Float64Array(3), new Float64Array(3)];
      for (let sensor = 0; sensor < 3; sensor++)
        for (let i = 0; i < 3; i++) {
          const k = FW.nodeAxes[sensor].source[i];
          this.filterState[sensor][k] = FW.nodeAxes[sensor].sign[i] * this.gravity[i] * s.scale[sensor][k] + s.offsetG[sensor][k];
        }
      this.phase = 0;
      this.tonePhase = 0;
      this.node = new Float64Array(3);      // the true motion of the last conversion, node frame, in g (for the screen only)
    }
    advanceModes() {
      for (const mode of this.modes) {
        const y = mode.a1 * mode.y1 + mode.a2 * mode.y2 + mode.drive * this.random.gaussian();
        mode.y2 = mode.y1;
        mode.y1 = y;
        mode.previous = mode.next;
        mode.next = y;
      }
    }
    // One conversion of the three converters: nine 24-bit codes, chip axes, into out[sensor * 3 + chipAxis].
    next(out) {
      const o = this.options, s = FW.signal;
      if (this.phase === 0) this.advanceModes();
      const fraction = this.phase / DECIMATION;
      this.phase = (this.phase + 1) % DECIMATION;
      this.tonePhase += 2 * Math.PI * o.toneHz / ADC_RATE;
      if (this.tonePhase > 2 * Math.PI) this.tonePhase -= 2 * Math.PI;
      const tone = o.toneG * Math.sin(this.tonePhase);
      for (let i = 0; i < 3; i++) {
        let vibration = 0;
        for (const mode of this.modes) vibration += mode.direction[i] * (mode.previous + (mode.next - mode.previous) * fraction);
        this.node[i] = this.gravity[i] + o.level * vibration + tone;
      }
      const chip = [0, 0, 0];
      for (let sensor = 0; sensor < 3; sensor++) {
        const map = FW.nodeAxes[sensor];
        for (let i = 0; i < 3; i++) chip[map.source[i]] = map.sign[i] * this.node[i];
        for (let k = 0; k < 3; k++) {
          const g = (chip[k] + (this.selfTest ? s.selfTestG[k] : 0)) * s.scale[sensor][k] + s.offsetG[sensor][k] +
            this.noiseStep[k] * this.random.gaussian();
          this.filterState[sensor][k] += this.filterShare * (g - this.filterState[sensor][k]);
          out[sensor * 3 + k] = clamp(lround(this.filterState[sensor][k] * COUNTS_24_PER_G), -8388608, 8388607);
        }
      }
    }
  }

  // acquisition.cpp: the filter, one output for every 39 conversions, the 16-bit record in the node frame.
  class Decimator {
    constructor() {
      this.history = Array.from({ length: 9 }, () => new Float32Array(TAPS.length));
      this.output = new Int16Array(9);        // [sensor * 3 + nodeAxis]
      this.flags = new Uint8Array(3);
      this.filterOn = true;                   // false: keep one conversion in 39 with no filter, to show what the filter is for
      this.reset();
    }
    reset() {
      for (const channel of this.history) channel.fill(0);
      this.writeAt = 0;
      this.sinceOutput = 0;
      this.primed = 0;
      this.clipped = [false, false, false];
    }
    filtered(channel) {
      const history = this.history[channel];
      if (!this.filterOn) return history[this.writeAt ? this.writeAt - 1 : TAPS.length - 1];
      let sum = 0, at = this.writeAt;
      for (let tap = 0; tap < TAPS.length; tap++) {
        at = at ? at - 1 : TAPS.length - 1;
        sum += TAPS[tap] * history[at];
      }
      return Math.fround(sum);
    }
    // Returns true when this conversion completes a stored sample; it is then in this.output and this.flags.
    push(counts) {
      for (let sensor = 0; sensor < 3; sensor++)
        for (let a = 0; a < 3; a++) {
          const value = counts[sensor * 3 + a];
          this.history[sensor * 3 + a][this.writeAt] = value;
          if (Math.abs(value >> 8) >= FW.clipCounts) this.clipped[sensor] = true;
        }
      this.writeAt = (this.writeAt + 1) % TAPS.length;
      if (this.primed < TAPS.length) this.primed++;
      if (++this.sinceOutput < DECIMATION) return false;
      this.sinceOutput = 0;
      if (this.primed < TAPS.length) return false;
      const chip = [0, 0, 0];
      for (let sensor = 0; sensor < 3; sensor++) {
        for (let a = 0; a < 3; a++) chip[a] = clamp(lround(Math.fround(this.filtered(sensor * 3 + a) / 256)), -32767, 32767);
        const map = FW.nodeAxes[sensor];
        for (let i = 0; i < 3; i++) this.output[sensor * 3 + i] = map.sign[i] * chip[map.source[i]];
        this.flags[sensor] = this.clipped[sensor] ? 1 : 0;
        this.clipped[sensor] = false;
      }
      return true;
    }
  }

  // dsp.cpp, dspAnalyzeAxis: the mean of the window is removed, a symmetric Hann window is applied, the N-point
  // transform is taken on its own bin grid (k * fs / N), and the largest bin inside the band is the answer.
  // The firmware reaches the same bins through Bluestein's method; here each bin in the band is summed directly.
  function analyzeAxis(samples, fs, bandLo, bandHi, tieTolerance, keepSpectrum) {
    const count = samples.length;
    const result = { valid: false, status: "INVALID_PARAMETERS", frequencyHz: NaN, sampleCount: count, fsHz: fs,
      binSpacingHz: NaN, peakBin: 0, peakMagnitude: 0, nearTie: false, bandEdge: false };
    if (count < 4 || !(fs > 0) || !(bandLo > 0) || !(bandHi > bandLo) || bandHi >= fs / 2) return result;
    result.binSpacingHz = fs / count;
    let sum = 0;
    for (let i = 0; i < count; i++) sum += samples[i];
    const mean = sum / count;
    const windowed = new Float64Array(count);
    let energy = 0;
    for (let i = 0; i < count; i++) {
      const centred = samples[i] - mean;
      energy += centred * centred;
      windowed[i] = centred * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / (count - 1)));
    }
    if (!(energy > 0)) { result.status = "ZERO_SIGNAL"; return result; }
    let lo = 0, hi = 0;
    for (let k = 1; k <= Math.floor((count - 1) / 2); k++) {
      const f = k * result.binSpacingHz;
      if (f >= bandLo && f <= bandHi) { if (!lo) lo = k; hi = k; }
    }
    if (!lo) { result.status = "NO_BAND_BINS"; return result; }
    const magnitudes = new Float64Array(hi - lo + 1);
    let winner = lo, maximum = -1;
    for (let k = lo; k <= hi; k++) {
      const step = 2 * Math.PI * k / count, stepCos = Math.cos(step), stepSin = Math.sin(step);
      let c = 1, s = 0, re = 0, im = 0;
      for (let i = 0; i < count; i++) {
        re += windowed[i] * c;
        im -= windowed[i] * s;
        const nextC = c * stepCos - s * stepSin;
        s = c * stepSin + s * stepCos;
        c = nextC;
      }
      const magnitude = Math.hypot(re, im);
      magnitudes[k - lo] = magnitude;
      if (magnitude > maximum) { maximum = magnitude; winner = k; }
    }
    result.peakBin = winner;
    result.peakMagnitude = maximum;
    if (!(maximum > 0)) { result.status = "ZERO_SIGNAL"; return result; }
    const tie = maximum * (1 - tieTolerance);
    for (let k = lo; k <= hi; k++) if (k !== winner && magnitudes[k - lo] >= tie) result.nearTie = true;
    result.bandEdge = winner === lo || winner === hi;
    result.frequencyHz = winner * fs / count;
    result.valid = true;
    result.status = "VALID";
    if (keepSpectrum) { result.spectrum = magnitudes; result.firstBin = lo; }
    return result;
  }

  // dspMedian: values must be finite and positive; an even count gives the mean of the two middle values.
  function median(values) {
    if (!values.length || values.some((v) => !Number.isFinite(v) || v <= 0)) return NaN;
    const sorted = Float32Array.from(values).sort();
    const n = sorted.length;
    return n % 2 ? sorted[(n - 1) / 2] : (sorted[n / 2 - 1] + sorted[n / 2]) / 2;
  }

  // A plain radix-2 transform for the pictures on the screen (not used for any reported frequency).
  function spectrumForDisplay(samples, fs, size) {
    const n = size || 8192, re = new Float64Array(n), im = new Float64Array(n), count = Math.min(samples.length, n);
    let mean = 0;
    for (let i = 0; i < count; i++) mean += samples[samples.length - count + i];
    mean /= count || 1;
    let gain = 0;
    for (let i = 0; i < count; i++) {
      const w = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / (count - 1));
      re[i] = (samples[samples.length - count + i] - mean) * w;
      gain += w;
    }
    for (let i = 1, j = 0; i < n; i++) {
      let bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) { const t = re[i]; re[i] = re[j]; re[j] = t; const u = im[i]; im[i] = im[j]; im[j] = u; }
    }
    for (let len = 2; len <= n; len <<= 1) {
      const angle = -2 * Math.PI / len, stepCos = Math.cos(angle), stepSin = Math.sin(angle);
      for (let start = 0; start < n; start += len) {
        let wr = 1, wi = 0;
        for (let j = 0; j < len / 2; j++) {
          const a = start + j, b = a + len / 2;
          const tr = re[b] * wr - im[b] * wi, ti = re[b] * wi + im[b] * wr;
          re[b] = re[a] - tr; im[b] = im[a] - ti;
          re[a] += tr; im[a] += ti;
          const nextWr = wr * stepCos - wi * stepSin;
          wi = wr * stepSin + wi * stepCos;
          wr = nextWr;
        }
      }
    }
    const half = n / 2, amplitude = new Float64Array(half), frequency = new Float64Array(half);
    for (let k = 0; k < half; k++) {
      amplitude[k] = 2 * Math.hypot(re[k], im[k]) / (gain || 1);     // amplitude of a steady tone at that bin
      frequency[k] = k * fs / n;
    }
    return { frequency, amplitude };
  }

  // baseline.cpp: one running mean and spread per traffic level, sensor and axis; never pooled.
  class Baseline {
    constructor() {
      this.begin();
    }
    begin() {
      this.cells = Array.from({ length: 27 }, () => ({ n: 0, mean: 0, m2: 0 }));
    }
    cell(group, sensor, axis) {
      return this.cells[group * 9 + sensor * 3 + axis];
    }
    add(group, sensor, axis, value) {
      if (!(group >= 0 && group < 3) || !Number.isFinite(value) || value <= 0) return false;
      const cell = this.cell(group, sensor, axis), n = cell.n + 1, delta = value - cell.mean, mean = cell.mean + delta / n;
      cell.m2 += delta * (value - mean);
      cell.mean = mean;
      cell.n = n;
      return true;
    }
    summary(group, sensor, axis) {
      const cell = this.cell(group, sensor, axis);
      const s = { n: cell.n, meanHz: NaN, sdHz: NaN, cvPct: NaN, descriptiveLo: NaN, descriptiveHi: NaN, reviewLo: NaN, reviewHi: NaN,
        sdDefined: false, targetMet: cell.n >= FW.minBaselineSessions };
      if (!cell.n) return s;
      s.meanHz = cell.mean;
      if (cell.n < 2) return s;
      s.sdHz = Math.sqrt(cell.m2 / (cell.n - 1));
      s.sdDefined = true;
      s.cvPct = 100 * s.sdHz / s.meanHz;
      s.descriptiveLo = s.meanHz - s.sdHz;
      s.descriptiveHi = s.meanHz + s.sdHz;
      s.reviewLo = s.meanHz - FW.reviewK * s.sdHz;
      s.reviewHi = s.meanHz + FW.reviewK * s.sdHz;
      return s;
    }
    state(group, sensor, axis, value) {
      if (group < 0) return "NO BASELINE YET";
      const s = this.summary(group, sensor, axis);
      if (!s.n) return "NO BASELINE YET";
      if (s.n < FW.minBaselineSessions || !s.sdDefined) return "PROVISIONAL (n<5)";
      if (!Number.isFinite(value)) return "BASELINE_READY";
      const outside = value > 0 && s.targetMet && (value < s.reviewLo || value > s.reviewHi);
      return outside ? "OUTSIDE_BASELINE_REVIEW" : "WITHIN BASELINE";
    }
  }

  global.SHM_ENGINE = { FW, ADC_RATE, DECIMATION, OUTPUT_RATE, CONVERSION_US, TAPS, Random, Signal, Decimator, analyzeAxis, median,
    spectrumForDisplay, Baseline, defaultSignal, lround, clamp };
})(window);
