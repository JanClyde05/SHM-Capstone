// Records kept on the phone. The node keeps its own files; this is the phone's copy of each finished session,
// tied to the bridge and the station it was taken at, so the data collection can be read on the twin and exported
// without the node. A record made with the simulated node is marked simulated and never mixes with real ones.

import { load, save } from "./native.js";

const AXES = ["x", "y", "z"];
const KEY = "records";

export function allRecords() {
  return load(KEY, []);
}

export function recordsFor(siteId) {
  return allRecords().filter((record) => record.siteId === siteId);
}

export function removeRecord(id) {
  save(KEY, allRecords().filter((record) => record.id !== id));
}

export function clearRecords() {
  save(KEY, []);
}

/** Reads the node's windows file (CSV) into {"1x": [f0..f9], ...}; a window without a valid peak is null. */
export function readWindows(csv) {
  const out = {};
  const lines = String(csv || "").trim().split(/\r?\n/);
  if (lines.length < 2) return out;
  const head = lines[0].split(",");
  const at = (name) => head.indexOf(name);
  const iWindow = at("window_index"), iSensor = at("sensor_id"), iAxis = at("axis"), iHz = at("frequency_hz"), iValid = at("valid_peak");
  for (const line of lines.slice(1)) {
    const cells = line.split(",");
    const key = cells[iSensor] + cells[iAxis];
    if (!out[key]) out[key] = [];
    out[key][Number(cells[iWindow])] = cells[iValid] === "1" && cells[iHz] !== "" ? Number(cells[iHz]) : null;
  }
  return out;
}

/** Makes the phone's record of one finished session from the node's summary file. */
export function makeRecord({ summary, windowsCsv, site, station, source, spanM }) {
  const medians = [0, 1, 2].map(() => [null, null, null]);
  const validWindows = [0, 1, 2].map(() => [0, 0, 0]);
  const states = [0, 1, 2].map(() => ["", "", ""]);
  for (const stream of summary.streams || []) {
    const s = stream.sensor_id - 1, a = AXES.indexOf(stream.axis);
    if (s < 0 || s > 2 || a < 0) continue;
    medians[s][a] = Number.isFinite(stream.median_hz) ? stream.median_hz : null;
    validWindows[s][a] = stream.valid_windows || 0;
    states[s][a] = stream.baseline_state || "";
  }
  const settings = summary.settings || {};
  return {
    id: "R" + Date.now().toString(36),
    at: summary.epoch_seconds > 1e9 ? new Date(summary.epoch_seconds * 1000).toISOString() : new Date().toISOString(),
    siteId: site ? site.id : "", siteName: site ? site.name : "", station, spanM: spanM || null,
    source, simulated: source !== "node" || !!settings.simulated,
    nodeSessionId: summary.session_id, firmware: summary.firmware_version || "", configHash: summary.config_hash || "",
    mode: summary.mode || "", operator: summary.operator || "", weather: summary.weather_note || "", orientation: summary.orientation || "",
    vehicles: summary.vehicle_count, trafficLevel: summary.traffic_level || "", valid: !!summary.technical_valid, aborted: !!summary.aborted,
    qc: summary.qc_reasons || [], durationS: summary.duration_s || 0, band: [settings.band_lo_hz || 0.5, settings.band_hi_hz || 20],
    medians, validWindows, states, windows: readWindows(windowsCsv),
  };
}

export function addRecord(record) {
  const list = allRecords().filter((item) => !(item.nodeSessionId === record.nodeSessionId && item.source === record.source && item.at === record.at));
  list.push(record);
  save(KEY, list);
  return record;
}

/** The median of the three sensors for one axis (0 x, 1 y, 2 z), with how far apart they are. */
export function axisValue(record, axis) {
  const values = record.medians.map((sensor) => sensor[axis]).filter((value) => Number.isFinite(value)).sort((a, b) => a - b);
  if (!values.length) return { hz: null, spreadHz: null, sensors: 0 };
  const hz = values.length % 2 ? values[(values.length - 1) / 2] : (values[values.length / 2 - 1] + values[values.length / 2]) / 2;
  return { hz, spreadHz: values[values.length - 1] - values[0], sensors: values.length };
}

/**
 * What earlier records at the same bridge and station say for one axis: mean and sample standard deviation of the
 * session values. Only valid, finished records from the same kind of source are used, and never the record itself.
 */
export function history(record, axis) {
  const values = allRecords()
    .filter((item) => item.id !== record.id && item.siteId === record.siteId && item.station && record.station && item.station.id === record.station.id &&
      item.simulated === record.simulated && item.valid && !item.aborted && item.at < record.at)
    .map((item) => axisValue(item, axis).hz).filter((value) => Number.isFinite(value));
  const n = values.length;
  if (!n) return { n: 0, mean: null, sd: null };
  const mean = values.reduce((sum, value) => sum + value, 0) / n;
  const sd = n > 1 ? Math.sqrt(values.reduce((sum, value) => sum + (value - mean) * (value - mean), 0) / (n - 1)) : null;
  return { n, mean, sd };
}

/** Stations of a bridge that hold records: [{id, u, v, count, lastHz}] */
export function stationsOf(siteId) {
  const byStation = new Map();
  for (const record of recordsFor(siteId)) {
    if (!record.station) continue;
    const entry = byStation.get(record.station.id) || { id: record.station.id, u: record.station.u, v: record.station.v, count: 0, lastHz: null, simulated: record.simulated };
    entry.count++;
    const z = axisValue(record, 2).hz;
    if (Number.isFinite(z)) entry.lastHz = z;
    byStation.set(record.station.id, entry);
  }
  return [...byStation.values()];
}

export function recordsCsv(list) {
  const head = ["record_id", "utc_time", "bridge", "station", "along_m", "source", "node_session", "mode", "valid", "vehicles", "traffic_level", "duration_s",
    "s1_x_hz", "s1_y_hz", "s1_z_hz", "s2_x_hz", "s2_y_hz", "s2_z_hz", "s3_x_hz", "s3_y_hz", "s3_z_hz", "operator", "weather", "orientation", "firmware", "config_hash"];
  const cell = (value) => {
    const text = value === null || value === undefined ? "" : String(value);
    return /[",\n]/.test(text) ? '"' + text.replace(/"/g, '""') + '"' : text;
  };
  const rows = list.map((r) => [r.id, r.at, r.siteName, r.station ? r.station.id : "", r.station ? r.station.alongM : "", r.simulated ? "SIMULATED" : "node", r.nodeSessionId, r.mode,
    r.valid ? 1 : 0, r.vehicles, r.trafficLevel, r.durationS, ...r.medians.flat().map((value) => (Number.isFinite(value) ? value.toFixed(6) : "")),
    r.operator, r.weather, r.orientation, r.firmware, r.configHash].map(cell).join(","));
  return [head.join(","), ...rows].join("\n") + "\n";
}
