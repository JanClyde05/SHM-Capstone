// SPAN, the program behind the five screens: Site (pin and clone a bridge), Twin (the free 3D view and the device
// station), Session (the ten-minute recording), Records (what was collected, and the engineer's reading) and
// Settings (guide, assistant, source, credits, legal). VIBE, the assistant, works the same functions as the buttons.

import { native, load, save, on, onAndroid } from "./native.js";
import { Twin } from "./twin.js";
import { DeviceLink, SPEEDS } from "./device.js";
import { BUNDLED, RADII, ATTRIBUTION, bundledArea, findBridges, cloneArea, siteFrom, worldFor, bridgesIn, loadArea, storedAreas, forgetArea } from "./mapdata.js";
import { describeBridges, sampleField } from "./osm.js";
import { allRecords, recordsFor, makeRecord, addRecord, removeRecord, clearRecords, axisValue, stationsOf, recordsCsv } from "./records.js";
import { interpret } from "./engineer.js";
import { Vibe, SUGGESTIONS, HELP_LINES } from "./vibe.js";
import { GUIDE, guideHtml } from "./guide.js";
import { CREDITS_HTML, LEGAL_HTML, DISCLOSURE, APP_LONG } from "./about.js";

const $ = (selector, root = document) => root.querySelector(selector);
const screens = { site: $("#screen-site"), twin: $("#screen-twin"), session: $("#screen-session"), records: $("#screen-records"), settings: $("#screen-settings") };
const escapeHtml = (text) => String(text === null || text === undefined ? "" : text).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const fixed = (value, digits = 2) => (Number.isFinite(value) ? value.toFixed(digits) : "–");
const metresText = (value) => (value < 1000 ? Math.round(value) + " m" : fixed(value / 1000, 1) + " km");
const nextFrame = () => new Promise((resolve) => requestAnimationFrame(() => setTimeout(resolve, 0)));

const state = {
  screen: "site",
  site: load("site", null),
  station: load("station", { u: 0.5, v: 0 }),
  form: load("form", { operator: "", weather_note: "", mode: "pilot" }),
  settings: Object.assign({ handsFree: false, spoken: true, microphoneAgreed: false, locationAgreed: false }, load("settings", {})),
  tally: load("tally", 0),
  find: { busy: false, stage: "", error: null, bridges: null, areaKey: null, source: "", places: null, choice: null, radius: 1000, reachM: 0 },
  world: null,
  twinInfo: null,
  sheetOpen: false,
  layers: { buildings: true, labels: true },
  auto: null,
  openRecord: null,
  lastRecordId: null,
  folds: new Set(["guide-app"]),
  vibeOpen: false,
  recordsScope: "site",
};
const saveSettings = () => save("settings", state.settings);

// ---------------------------------------------------------------- toast, dialog, busy
function toast(message) {
  const node = $("#toast");
  node.textContent = message;
  node.classList.add("on");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => node.classList.remove("on"), 3200);
}

/** A sheet with a question. Resolves to the value of the button pressed, or null when dismissed. */
function ask({ title, html, actions }) {
  return new Promise((resolve) => {
    const box = $("#dialog");
    box.innerHTML = `<div class="box"><h2>${escapeHtml(title)}</h2>${html}<div class="acts">${actions.map((action, k) =>
      `<button class="btn ${action.kind || ""} wide" type="button" data-answer="${k}">${escapeHtml(action.label)}</button>`).join("")}</div></div>`;
    box.hidden = false;
    const done = (value) => {
      box.hidden = true;
      box.innerHTML = "";
      box.onclick = null;
      ask.close = null;
      resolve(value);
    };
    ask.close = () => done(null);
    box.onclick = (event) => {
      const button = event.target.closest("[data-answer]");
      if (button) return done(actions[Number(button.dataset.answer)].value);
      if (event.target === box) done(null);
    };
  });
}

function busy(title, line = "") {
  $("#busy-title").textContent = title;
  $("#busy-line").textContent = line;
  $("#busy").hidden = false;
}
const idle = () => { $("#busy").hidden = true; };

// ---------------------------------------------------------------- the station
function spans() {
  return twin.built ? twin.built.spans : [];
}

function spanOfStation() {
  const list = spans();
  if (!list.length || !twin.path) return null;
  const s = state.station.u * twin.path.length;
  for (let k = 0; k < list.length; k++) if (s <= list[k].s1 || k === list.length - 1) return { index: k, count: list.length, s0: list[k].s0, s1: list[k].s1, lengthM: list[k].s1 - list[k].s0 };
  return null;
}

function bridgeLength() {
  return twin.path ? twin.path.length : state.site ? state.site.lengthM : 0;
}

function stationId() {
  if (!state.site) return "";
  const metresAlong = Math.round(state.station.u * bridgeLength());
  const side = state.station.v > 0.25 ? "R" : state.station.v < -0.25 ? "L" : "C";
  return `S${String(metresAlong).padStart(3, "0")}${side}`;
}

function stationRecord() {
  const span = spanOfStation();
  return { id: stationId(), u: state.station.u, v: state.station.v, alongM: Math.round(state.station.u * bridgeLength()), span: span ? span.index + 1 : null, spanM: span ? Math.round(span.lengthM * 10) / 10 : null };
}

function setStation(u, v, quiet = false) {
  state.station = { u: Math.min(1, Math.max(0, u)), v };
  save("station", state.station);
  twin.setStation(state.station.u, state.station.v);
  if (!quiet) render();
}

/** The middle of the span that holds the middle of the bridge: never on a pier. */
function defaultStation() {
  const list = spans();
  if (!list.length || !twin.path) return { u: 0.5, v: 0 };
  const middle = twin.path.length / 2;
  const span = list.find((item) => middle >= item.s0 && middle < item.s1) || list[Math.floor(list.length / 2)];
  return { u: (span.s0 + span.s1) / 2 / twin.path.length, v: 0 };
}

// ---------------------------------------------------------------- the twin
const twin = new Twin($("#twin"), {
  labels: $("#labels"),
  onPlace(u, v) {
    setStation(u, v);
    native.haptic();
  },
});

async function buildScene({ keepStation = true } = {}) {
  if (!state.site) return;
  busy("Building the twin", state.site.line ? "Laying the bridge on its real centre line and raising the surroundings." : "Drawing the bridge from the numbers you gave.");
  await nextFrame();
  await nextFrame();
  try {
    state.world = await worldFor(state.site);
    twin.station = state.station;
    state.twinInfo = twin.setScene(state.site, state.world, state.site.overrides || {});
    if (!keepStation) setStation(defaultStation().u, 0, true);
    twin.setStations(stationsOf(state.site.id).filter((item) => item.id !== stationId()));
    native.log(`twin built: ${state.twinInfo.members} members, ${state.twinInfo.buildings} buildings, ${state.twinInfo.buildMs} ms`);
  } catch (problem) {
    console.error("scene", problem);
    toast("The twin could not be built: " + problem.message);
  }
  idle();
  if (state.screen === "twin") twin.start();
  render();
}

async function setSite(site) {
  state.site = site;
  save("site", site);
  state.find = Object.assign(state.find, { bridges: null, places: null, choice: null, error: null, stage: "", busy: false });
  await buildScene({ keepStation: false });
}

// ---------------------------------------------------------------- where the numbers come from
let lastState = "";
let lastWindows = 0;
const link = new DeviceLink(() => {
  const chip = $("#link-chip");
  const capture = link.capturing();
  chip.dataset.state = capture ? "capture" : link.mode === "live" ? "live" : link.mode === "sim" ? "sim" : "off";
  chip.lastElementChild.textContent = capture ? (link.mode === "sim" ? "SIM · REC" : "Recording") : link.mode === "live" ? "Node" : link.mode === "sim" ? "Simulated" : "No node";
  const head = link.headline();
  twin.setActivity(capture ? 1 : head ? 0.4 : 0, head ? head.hz : NaN);
  const now = (link.status && link.status.state) || "";
  if (now !== lastState) {
    native.keepAwake(/PRECHECK|ARMED|RECORD|PROCESS/.test(now));
    onNodeState(lastState, now);
    lastState = now;
  }
  const windows = (link.live && link.live.windows_complete) || 0;
  if (windows !== lastWindows) {
    if (windows > lastWindows && capture) onWindow(windows);
    lastWindows = windows;
  }
  if (state.screen === "twin") updateHud();
  else if (state.screen !== "site" && state.screen !== "settings") render();
});

// ---------------------------------------------------------------- pinning a bridge
async function agree(kind) {
  const key = kind + "Agreed";
  if (state.settings[key]) return true;
  const answer = await ask({ title: DISCLOSURE[kind].title, html: DISCLOSURE[kind].html, actions: [{ label: DISCLOSURE[kind].yes, kind: "primary", value: true }, { label: "Not now", kind: "ghost", value: false }] });
  if (answer) {
    state.settings[key] = true;
    saveSettings();
  }
  return !!answer;
}

async function pinBundled() {
  try {
    const area = await bundledArea();
    const bridge = describeBridges(area.features).find((item) => item.id === BUNDLED.bridgeId);
    await setSite(siteFrom(bridge, BUNDLED.key, 1400, "bundled"));
    toast("Buntun Bridge pinned. Its map is built into the app.");
    return "Buntun Bridge is pinned. Its map is built into the app.";
  } catch (problem) {
    toast(problem.message);
    return "The built-in map could not be opened.";
  }
}

async function lookAround(here, label) {
  state.find = Object.assign(state.find, { busy: true, error: null, bridges: null, choice: null, stage: "Looking for bridges " + label });
  render();
  const answer = await findBridges(here);
  state.find.busy = false;
  if (answer.error) {
    state.find.error = { text: answer.error, attempts: answer.attempts || [] };
    render();
    return answer.error;
  }
  Object.assign(state.find, { bridges: answer.bridges.slice(0, 14), areaKey: answer.areaKey, source: answer.source, reachM: answer.reachM, here });
  render();
  const heading = document.getElementById("found");
  if (heading) heading.scrollIntoView({ block: "start", behavior: "smooth" });
  return answer.bridges.length ? `${answer.bridges.length} bridge${answer.bridges.length > 1 ? "s" : ""} found. The nearest is ${answer.bridges[0].name}, ${metresText(answer.bridges[0].distanceM)} away.` : "No mapped bridge was found there.";
}

async function findNearMe() {
  if (!(await agree("location"))) return "Location was not used.";
  state.find = Object.assign(state.find, { busy: true, error: null, bridges: null, places: null, choice: null, stage: "Getting your position" });
  render();
  const here = await native.location();
  if (here.error) {
    state.find.busy = false;
    state.find.error = { text: here.error, attempts: [] };
    render();
    return here.error;
  }
  return lookAround(here, "around you");
}

async function searchName(text) {
  state.find = Object.assign(state.find, { busy: true, error: null, bridges: null, places: null, choice: null, stage: "Searching for “" + text + "”" });
  render();
  const answer = await native.places(text);
  state.find.busy = false;
  if (answer.error) state.find.error = { text: answer.error, attempts: [] };
  else state.find.places = answer.results || [];
  render();
}

async function cloneAndPin(bridge, radiusM) {
  state.find = Object.assign(state.find, { busy: true, error: null, stage: `Cloning ${metresText(radiusM)} around ${bridge.name}` });
  render();
  const answer = await cloneArea(bridge, radiusM, state.find.areaKey);
  state.find.busy = false;
  if (answer.error) {
    state.find.error = { text: answer.error, attempts: answer.attempts || [] };
    render();
    return answer.error;
  }
  const again = (await bridgesIn(answer.areaKey, bridge)).find((item) => item.id === bridge.id) || bridge;
  await setSite(siteFrom(again, answer.areaKey, radiusM, "osm"));
  toast(`${again.name} pinned${answer.reused ? "" : " from " + answer.source}. It now works offline.`);
  return `${again.name} is pinned and cloned. It now works without a connection.`;
}

async function pinByHand(name, lengthM, widthM, structure) {
  await setSite({ id: "hand-" + Date.now().toString(36), name: name || "Pinned bridge", lat: 0, lon: 0, line: null, lengthM, listedLengthM: null, widthM: widthM > 0 ? widthM : 8,
    widthSource: widthM > 0 ? "entered by hand" : "assumed", structure, structureSource: structure ? "entered by hand" : "not given", material: "", lanes: null, carries: "", ref: "", roadName: "",
    tags: {}, areaKey: null, radiusM: 0, source: "hand", overrides: {}, pinnedAt: new Date().toISOString() });
  toast("Pinned by hand: no map, the bridge alone.");
}

// ---------------------------------------------------------------- the session
function sessionForm(count) {
  return { mode: state.form.mode === "formal" ? "formal" : "pilot", operator: state.form.operator, weather_note: state.form.weather_note, station_id: stationId() || "S000C",
    orientation: "X along span", epoch: Math.floor(Date.now() / 1000), vehicle_count: Number.isFinite(count) ? count : state.tally, session_id: (link.status && link.status.session_id) || "" };
}

const nodeState = () => (link.status && link.status.state) || "";

/** Gives the source a chance to answer before saying that there is none (the first look takes a moment). */
async function linked() {
  if (link.mode === "offline") {
    link.lastProbe = 0;
    await link.poll();
  }
  return link.mode !== "offline";
}
const simNote = () => (link.mode === "sim" ? " This is the simulated node, not a measurement." : "");

async function doPrecheck() {
  if (!(await linked())) return "No node is linked. Join its Wi-Fi network, or switch the source to simulated.";
  const answer = await link.post("/api/session/precheck", sessionForm());
  if (answer.error) return answer.error;
  return "Pre-check started. Ten seconds." + simNote();
}

async function doStart() {
  if (!(await linked())) return "No node is linked. Join its Wi-Fi network, or switch the source to simulated.";
  if (!state.site) return "Pin a bridge first, so the record carries its station.";
  if (!(link.status && link.status.precheck_ready)) return "Run the pre-check first. Say: check the sensors.";
  const answer = await link.post("/api/session/start", sessionForm());
  if (answer.error) return answer.error;
  setTally(0);
  return "Starting in five seconds. Ten minutes. Count every vehicle that crosses." + simNote();
}

async function doStop() {
  if (!/ARMED|RECORD/.test(nodeState())) return "Nothing is being recorded.";
  const answer = await link.post("/api/session/stop", sessionForm());
  if (state.auto) state.auto = null;
  return answer.error || "Stopped. The session is kept but will not count.";
}

/** Finalises the stored session with the vehicle count and copies its summary into the phone's records. */
async function doSave(count) {
  if (!/AWAIT/.test(nodeState())) return /RECORD|ARMED/.test(nodeState()) ? "The recording is still running." : "There is no finished recording waiting for a count.";
  if (Number.isFinite(count)) setTally(Math.max(0, Math.round(count)));
  const id = link.status.session_id;
  const source = link.mode === "sim" ? "simulated" : "node";
  const answer = await link.post("/api/session/finalize", sessionForm(state.tally));
  if (answer.error) return answer.error;
  let said = `Saved with ${state.tally} vehicle${state.tally === 1 ? "" : "s"}.`;
  try {
    const files = await link.sessionFiles(id);
    if (files.summary) {
      const record = addRecord(makeRecord({ summary: files.summary, windowsCsv: files.windowsCsv, site: state.site, station: stationRecord(), source, spanM: (spanOfStation() || {}).lengthM }));
      state.lastRecordId = record.id;
      state.openRecord = record.id;
      if (state.site) twin.setStations(stationsOf(state.site.id).filter((item) => item.id !== stationId()));
      const z = axisValue(record, 2).hz;
      said += Number.isFinite(z) ? ` The vertical axis gave ${fixed(z, 2)} hertz.` : " No valid vertical frequency.";
      if (!record.valid) said += " The session is marked not valid, so it is kept but not counted.";
    } else {
      said += " The node's summary file could not be read, so no copy was made on the phone.";
    }
  } catch (problem) {
    console.error("record", problem);
    said += " The phone's copy could not be made.";
  }
  setTally(0);
  if (state.auto) state.auto = null;
  link.refreshRecords();
  render();
  return said + simNote();
}

function setTally(value) {
  state.tally = Math.max(0, Math.round(value));
  save("tally", state.tally);
}

// The automatic session: pre-check, start, wait, ask for the count. The person only counts vehicles.
async function startAuto() {
  if (!(await linked())) return { text: "No node is linked. Join its Wi-Fi network, or say: use the simulated node." };
  if (!state.site) return { text: "Pin a bridge first. Say: use Buntun Bridge." };
  if (/AWAIT/.test(nodeState())) {
    state.auto = { step: "count" };
    return { text: `A recording is waiting for its vehicle count. I have ${state.tally}. Say the number, or say save.`, ask: true, expect: { kind: "count" } };
  }
  if (/ARMED|RECORD|PROCESS|PRECHECK/.test(nodeState())) return { text: "A session is already running." };
  state.auto = { step: "precheck", started: Date.now() };
  const answer = await link.post("/api/session/precheck", sessionForm());
  if (answer.error) {
    state.auto = null;
    return { text: answer.error };
  }
  go("session");
  return { text: `Running a session at station ${speakStation()}. Pre-check first, ten seconds.` + simNote() };
}

function speakStation() {
  const id = stationId();
  if (!id) return "not set";
  return `${Number(id.slice(1, -1))} metres, ${{ L: "left", C: "centre", R: "right" }[id.slice(-1)]}`;
}

async function onNodeState(before, now) {
  const auto = state.auto;
  if (auto && auto.step === "precheck" && before === "PRECHECK" && now === "IDLE") {
    if (link.status.precheck_ready) {
      auto.step = "recording";
      const answer = await link.post("/api/session/start", sessionForm());
      if (answer.error) {
        state.auto = null;
        vibe.say("The session could not start: " + answer.error);
      } else {
        setTally(0);
        vibe.say("Sensors are ready. Recording starts in five seconds and runs ten minutes. Count vehicles: say hey vibe, add one, or tap plus.");
      }
    } else {
      state.auto = null;
      vibe.say("The pre-check was rejected. " + (link.status.message || "Check the node."));
    }
    return;
  }
  if (/AWAIT/.test(now) && before && !/AWAIT/.test(before)) {
    if (auto) auto.step = "count";
    const technical = "The ten minutes are recorded.";
    if (auto || state.settings.handsFree) vibe.question(`${technical} I have ${state.tally} vehicle${state.tally === 1 ? "" : "s"}. Say save, or tell me the count.`, { kind: "count" });
    else toast("Recording stored. Enter the vehicle count and save.");
    if (state.screen !== "session") go("session");
  }
}

function onWindow(done) {
  if (!state.auto || done >= 10) return;
  const head = link.headline();
  if (done === 1 || done === 5 || done === 9) vibe.say(`Minute ${done} done.` + (head ? ` Dominant ${fixed(head.hz, 2)} hertz.` : "") + ` ${10 - done} to go.`);
}

// ---------------------------------------------------------------- what VIBE can do
const SCREEN_NAMES = { site: "the site screen", twin: "the twin", session: "the session screen", records: "the records", settings: "settings" };

function latestRecord() {
  const list = state.site ? recordsFor(state.site.id) : allRecords();
  return list.sort((a, b) => (a.at < b.at ? 1 : -1))[0] || null;
}

function readingOptions(record) {
  const overrides = (state.site && state.site.overrides) || {};
  return { spanM: record.spanM || (spanOfStation() || {}).lengthM || null, massPerM: overrides.massPerM || null };
}

const actions = {
  go(screen, section) {
    if (section) state.folds.add(section === "guide" ? "guide-app" : section);
    go(screen);
    if (section) setTimeout(() => { const node = document.getElementById("fold-" + (section === "guide" ? "guide-app" : section)); if (node) node.scrollIntoView({ block: "start" }); }, 60);
    return "Opening " + (section ? "the " + section : SCREEN_NAMES[screen]) + ".";
  },
  view(name) {
    if (!state.site) return "Pin a bridge first.";
    go("twin");
    twin.view(name);
    return { home: "The whole bridge.", top: "Top view.", side: "Side view of the span the device is on.", deck: "On the deck, looking along the bridge.", station: "The device station." }[name];
  },
  place(want) {
    if (!state.site || !twin.path) return "Pin a bridge first.";
    const length = twin.path.length, span = spanOfStation(), list = spans();
    let u = state.station.u, v = state.station.v;
    if (want.where === "mid" && span) u = (span.s0 + span.s1) / 2 / length;
    else if (want.where === "fraction" && span) u = (span.s0 + want.value * (span.s1 - span.s0)) / length;
    else if (want.where === "span") {
      const chosen = list[want.value - 1];
      if (!chosen) return `This bridge is drawn with ${list.length} span${list.length > 1 ? "s" : ""}.`;
      u = (chosen.s0 + chosen.s1) / 2 / length;
    } else if (want.where === "percent") u = want.value / 100;
    else if (want.where === "metres") {
      if (want.value > length) return `The bridge is ${Math.round(length)} metres long.`;
      u = want.value / length;
    } else if (want.where === "side") v = want.value;
    setStation(u, v);
    go("twin");
    twin.view("station");
    const now = spanOfStation();
    const onPier = list.slice(1).some((item) => Math.abs(item.s0 - state.station.u * length) < 3);
    return `Station ${speakStation()}` + (now ? `, span ${now.index + 1} of ${now.count}` : "") + (onPier ? ". That is over a pier, where the deck hardly moves." : ".");
  },
  precheck: doPrecheck,
  start: doStart,
  stop: doStop,
  save: doSave,
  auto: startAuto,
  tally(delta) {
    if (delta) {
      setTally(state.tally + delta);
      native.haptic();
      if (state.screen === "session") render();
    }
    return `${state.tally} vehicle${state.tally === 1 ? "" : "s"}.`;
  },
  tallySet(n) {
    setTally(n);
    if (state.screen === "session") render();
    return `Count set to ${state.tally}.`;
  },
  status() {
    const status = link.status;
    if (!status) return "No node is linked." + (link.prefer === "node" ? " The source is set to the real node only." : "");
    const source = link.mode === "sim" ? "Simulated node. " : "Node linked. ";
    const s = status.state || "";
    if (/RECORD/.test(s)) {
      const left = Math.max(0, 600 - (status.elapsed_s || 0));
      return `${source}Recording. ${Math.floor(left / 60)} minutes ${Math.round(left % 60)} seconds left, ${(link.live && link.live.windows_complete) || 0} of ten windows done, ${state.tally} vehicles counted.`;
    }
    if (/ARMED/.test(s)) return source + "About to start.";
    if (/PRECHECK/.test(s)) return source + "Pre-check running.";
    if (/PROCESS/.test(s)) return source + "Working out the last window.";
    if (/AWAIT/.test(s)) return `${source}The recording is stored and waits for the vehicle count. I have ${state.tally}.`;
    return `${source}Standing by${status.precheck_ready ? ", pre-check passed" : ""}. ` + (state.site ? `Bridge: ${state.site.name}, station ${speakStation()}.` : "No bridge pinned.");
  },
  result() {
    const head = link.headline();
    const record = latestRecord();
    if (link.capturing() && head) return `The last window gave ${fixed(head.hz, 2)} hertz on sensor ${head.sensor}, ${head.axis} axis.` + simNote();
    if (record) {
      const z = axisValue(record, 2);
      return `${record.simulated ? "Simulated session. " : ""}The last session at ${record.siteName || "this bridge"} gave ${fixed(z.hz, 2)} hertz on the vertical axis, with ${record.vehicles ?? "no"} vehicles counted.`;
    }
    return head ? `The last window gave ${fixed(head.hz, 2)} hertz.` + simNote() : "There is no result yet. Say: run a session for me.";
  },
  explain() {
    const record = latestRecord();
    if (!record) return "There is no finished session to explain yet.";
    state.openRecord = record.id;
    go("records");
    return interpret(record, readingOptions(record)).spoken;
  },
  compare() {
    const record = latestRecord();
    if (!record) return "There is no finished session to compare yet.";
    state.openRecord = record.id;
    go("records");
    const line = interpret(record, readingOptions(record)).lines.find((item) => /earlier sessions/.test(item.label));
    return line ? `${line.label}: ${line.value}. ${line.note}`.replace(/−/g, "minus ").replace(/Δ/g, "delta ") : "No comparison is possible yet.";
  },
  async source(kind) {
    if (link.occupied()) return "A session is running. Change the source when it has finished.";
    await link.setPrefer(kind === "sim" ? "sim" : "auto");
    render();
    return kind === "sim" ? "Using the simulated node. Everything it produces is marked simulated." : link.mode === "live" ? "The node is linked." : "Looking for the node. Join its Wi-Fi network; until it answers the simulated node stays in use.";
  },
  async speed(value) {
    const chosen = SPEEDS.reduce((best, item) => (Math.abs(item - value) < Math.abs(best - value) ? item : best), 1);
    await link.setSpeed(chosen);
    render();
    return link.mode === "sim" ? (chosen === 1 ? "Simulated time now runs at real speed." : `Simulated time now runs ${chosen} times faster.`) : "Speed only applies to the simulated node. A real session always takes ten minutes.";
  },
  pinBundled,
  async find() {
    go("site");
    return findNearMe();
  },
  async clone() {
    if (!state.site || !state.site.line) return "Pin a mapped bridge first.";
    if (state.site.source === "bundled") return "Buntun Bridge uses the map built into the app.";
    go("site");
    return cloneAndPin(state.site, state.site.radiusM || 1000);
  },
  async exportRecords() {
    const list = allRecords();
    if (!list.length) return "There are no records on this phone yet.";
    const answer = await native.saveFile(`SPAN_records_${new Date().toISOString().slice(0, 10)}.csv`, "text/csv", recordsCsv(list));
    return answer && answer.ok ? `${list.length} record${list.length > 1 ? "s" : ""} written.` : "Nothing was written.";
  },
};

const vibe = new Vibe({ voice: native.voice, listen: on, actions, settings: state.settings, onChange: (light) => renderVibe(light) });

async function setHandsFree(want) {
  if (want && !(await agree("microphone"))) return false;
  state.settings.handsFree = want;
  saveSettings();
  vibe.setHandsFree(want);
  render();
  return true;
}

async function talkToVibe() {
  if (!(await agree("microphone"))) return;
  vibe.pushToTalk();
}

// ---------------------------------------------------------------- Site
const ICON = {
  truss: `<svg viewBox="0 0 40 40"><path d="M3 28h34M3 28l6-12h22l6 12M9 16v12M20 16v12M31 16v12M9 16l11 12M31 16L20 28"/></svg>`,
  near: `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="8"/><path d="M12 1v4M12 19v4M1 12h4M19 12h4"/></svg>`,
};

function factsOf(site) {
  const rows = [["Name", escapeHtml(site.name)]];
  rows.push(["Map length", `<span class="num">${fixed(bridgeLength() || site.lengthM, 0)} m</span>`]);
  if (site.listedLengthM) rows.push(["Inventory length", `<span class="num">${fixed(site.listedLengthM, 0)} m</span>`]);
  rows.push(["Deck width", `<span class="num">${fixed(site.widthM, 1)} m</span> <span class="note">${escapeHtml(site.widthSource || "")}</span>`]);
  const info = state.twinInfo;
  if (info) rows.push(["Drawn as", `${escapeHtml(info.structure)}${info.structure === "truss" ? " (" + escapeHtml(info.form) + ")" : ""}, ${info.spans} span${info.spans > 1 ? "s" : ""} <span class="note">${escapeHtml(info.spanSource)}</span>`]);
  if (site.material) rows.push(["Material", escapeHtml(site.material)]);
  if (site.roadName) rows.push(["Carries", escapeHtml(site.roadName) + (site.lanes ? `, ${site.lanes} lanes` : "")]);
  if (site.tags && site.tags.operator) rows.push(["Maintained by", escapeHtml(site.tags.operator)]);
  if (site.tags && site.tags.maxweight) rows.push(["Weight limit (map)", `<span class="num">${escapeHtml(site.tags.maxweight)} t</span>`]);
  if (site.line) rows.push(["Position", `<span class="num">${fixed(site.lat, 5)}, ${fixed(site.lon, 5)}</span>`]);
  rows.push(["Station", `<span class="num">${stationId()}</span>`]);
  return `<dl class="kv">${rows.map(([key, value]) => `<dt>${key}</dt><dd>${value}</dd>`).join("")}</dl>`;
}

function drawPlan(canvas) {
  const world = state.world, field = twin.field, path = twin.path;
  if (!canvas || !path) return;
  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  const width = canvas.clientWidth, height = canvas.clientHeight;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const g = canvas.getContext("2d");
  g.scale(ratio, ratio);
  const reach = Math.min(twin.radius, Math.max(path.length * 0.75, 220));
  const k = Math.min(width, height * 1.6) / (2 * reach);
  const px = (x, z) => [width / 2 + x * k, height / 2 + z * k];
  g.fillStyle = "#060d13";
  g.fillRect(0, 0, width, height);
  if (field) {
    const step = 3;
    g.fillStyle = "rgba(42, 120, 150, .5)";
    for (let y = 0; y < height; y += step)
      for (let x = 0; x < width; x += step)
        if (sampleField(field, (x + step / 2 - width / 2) / k, (y + step / 2 - height / 2) / k) > 0.5) g.fillRect(x, y, step, step);
  }
  if (world) {
    g.strokeStyle = "rgba(95, 214, 217, .5)";
    g.lineWidth = 1;
    for (const building of world.buildings) {
      const [x, y] = px(building.ring[0][0], building.ring[0][1]);
      if (x < -5 || y < -5 || x > width + 5 || y > height + 5) continue;
      g.strokeRect(x - 1, y - 1, 2.5, 2.5);
    }
    for (const road of world.roads) {
      g.strokeStyle = /trunk|primary|secondary|motorway/.test(road.kind) ? "rgba(160, 175, 186, .9)" : "rgba(111, 125, 137, .55)";
      g.lineWidth = /trunk|primary|secondary|motorway/.test(road.kind) ? 1.6 : 0.8;
      g.beginPath();
      road.pts.forEach((point, index) => { const [x, y] = px(point[0], point[1]); if (index) g.lineTo(x, y); else g.moveTo(x, y); });
      g.stroke();
    }
  }
  g.strokeStyle = "#7dffa0";
  g.lineWidth = 3.5;
  g.lineCap = "round";
  g.beginPath();
  path.points.forEach((point, index) => { const [x, y] = px(point[0], point[1]); if (index) g.lineTo(x, y); else g.moveTo(x, y); });
  g.stroke();
  const at = path.at(state.station.u * path.length);
  const [sx, sy] = px(at.x, at.z);
  g.strokeStyle = "#ffb45c";
  g.lineWidth = 2;
  g.beginPath();
  g.arc(sx, sy, 7, 0, 6.2832);
  g.stroke();
  g.fillStyle = "#ffb45c";
  g.beginPath();
  g.arc(sx, sy, 2.2, 0, 6.2832);
  g.fill();
  g.fillStyle = "#6f7d89";
  g.font = "10px 'Plex Mono', monospace";
  const bar = reach > 600 ? 500 : reach > 250 ? 200 : 50;
  g.fillRect(12, height - 14, bar * k, 2);
  g.fillText(`${bar} m · north up`, 12, height - 20);
}

function renderSite() {
  const site = state.site, find = state.find;
  const bridges = (find.bridges || []).map((item, index) => `
    <button class="result" type="button" data-choose="${index}" aria-pressed="${find.choice === index}">
      <b>${escapeHtml(item.name)}</b><span class="num">${metresText(item.distanceM)}</span>
      <small>${fixed(item.lengthM, 0)} m long · ${fixed(item.widthM, 1)} m wide${/tag/.test(item.widthSource) ? "" : " (est.)"}${item.structure ? " · " + escapeHtml(item.structure) : ""}${item.roadName && item.roadName + " bridge" !== item.name ? " · " + escapeHtml(item.roadName) : ""}</small>
    </button>${find.choice === index ? `
    <div class="card stack">
      <div class="row"><b>How much of the surroundings?</b><span class="note">radius</span></div>
      <div class="seg">${RADII.map((radius) => `<button type="button" data-radius="${radius}" aria-pressed="${find.radius === radius}">${metresText(radius)}</button>`).join("")}</div>
      <button class="btn go wide" type="button" data-clone="${index}">Clone and pin</button>
      <p class="note">Roads, building outlines, water and the bridge are downloaded once and kept on this phone.</p>
    </div>` : ""}`).join("");
  const places = (find.places || []).map((item, index) => `
    <button class="result" type="button" data-place="${index}"><b>${escapeHtml(item.name.split(",")[0])}</b><span class="num">${escapeHtml(item.kind || "")}</span><small>${escapeHtml(item.name.split(",").slice(1, 4).join(","))}</small></button>`).join("");
  screens.site.innerHTML = `
    <h1>${site ? "Pinned bridge" : "Pin a bridge"}</h1>
    <p class="lead">${site ? "Kept on this phone. The twin, sessions and records work from here with no connection." : "Choose the bridge once. Its surroundings are cloned from the map and kept on the phone."}</p>
    ${site ? `<div class="card stack">
        <canvas class="plan" id="plan"></canvas>
        ${factsOf(site)}
        <div class="row"><button class="btn primary" style="flex:1.4" type="button" data-go="twin">Open the twin</button><button class="btn" style="flex:1" type="button" id="unpin">Unpin</button></div>
        ${site.source === "osm" ? `<details><summary class="note">Change how much is cloned (now ${metresText(site.radiusM)})</summary>
          <div class="seg" style="margin-top:8px">${RADII.map((radius) => `<button type="button" data-reclone="${radius}" aria-pressed="${site.radiusM === radius}">${metresText(radius)}</button>`).join("")}</div></details>` : ""}
      </div>` : ""}
    <h2>${site ? "Pin a different bridge" : "Thesis site"}</h2>
    <div class="card feature">
      <div class="glyph">${ICON.truss}</div>
      <div><b>${BUNDLED.name}</b><br><span class="note">${BUNDLED.place}. Built in: no internet needed.</span>
      <div style="margin-top:8px"><button class="btn ${site ? "" : "go"} small" type="button" id="pin-bundled" ${site && site.id === BUNDLED.bridgeId ? "disabled" : ""}>${site && site.id === BUNDLED.bridgeId ? "Pinned" : "Pin Buntun Bridge"}</button></div></div>
    </div>
    <h2>Any other bridge</h2>
    <button class="btn ${site ? "" : "primary"} wide" type="button" id="find" ${find.busy ? "disabled" : ""}>${ICON.near.replace("<svg", '<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7"')} Bridges near me</button>
    <form class="row" id="search" style="margin-top:8px"><input class="input" id="search-text" placeholder="or search a bridge or town by name" autocomplete="off" enterkeyhint="search"><button class="btn" style="flex:none" ${find.busy ? "disabled" : ""}>Search</button></form>
    <p class="note" style="margin:8px 2px 4px">Needs the internet once. Map data ${ATTRIBUTION}.</p>
    ${find.busy ? `<div class="progress"><i class="spin"></i><span id="find-stage">${escapeHtml(find.stage)}</span></div>` : ""}
    ${find.error ? `<div class="card problem"><b>${escapeHtml(find.error.text)}</b>
        ${find.error.attempts.length ? `<details><summary class="note">What was tried</summary><ul class="attempts">${find.error.attempts.map((item) => `<li>${escapeHtml(item.source)} → ${escapeHtml(item.problem || "ok")}${item.ms ? ` (${(item.ms / 1000).toFixed(1)} s)` : ""}</li>`).join("")}</ul></details>` : ""}
        <p class="note" style="margin:8px 0 0">You can try again, use the built-in Buntun Bridge, or pin by hand below.</p></div>` : ""}
    ${places ? `<h2>Places</h2>${places}` : ""}
    ${find.places && !find.places.length ? `<div class="card"><b>Nothing by that name.</b></div>` : ""}
    ${find.bridges ? `<h2 id="found">Bridges ${find.reachM ? "within " + metresText(find.reachM) : ""}</h2>${bridges || `<div class="card"><b>No mapped bridge there.</b><p class="note">Search another name, or pin by hand.</p></div>`}
      ${find.source ? `<p class="note" style="margin:8px 2px">From ${escapeHtml(find.source)}.</p>` : ""}` : ""}
    <details class="fold" ${state.folds.has("hand") ? "open" : ""} data-fold="hand"><summary><svg viewBox="0 0 24 24"><path d="M4 20l4-1 10-10-3-3L5 16zM14 7l3 3"/></svg><span>By hand<small>No map: the bridge alone, from its numbers</small></span></summary>
      <div class="inside stack">
        <label class="field">Name<input id="hand-name" placeholder="Bridge name"></label>
        <div class="row"><label class="field" style="flex:1">Length, m<input id="hand-length" inputmode="decimal" placeholder="e.g. 120"></label>
        <label class="field" style="flex:1">Deck width, m<input id="hand-width" inputmode="decimal" placeholder="e.g. 9.6"></label></div>
        <label class="field">Structure<select id="hand-structure"><option value="">Girders (beam)</option><option value="truss">Steel truss</option><option value="arch">Arch</option><option value="suspension">Suspension</option><option value="cable-stayed">Cable-stayed</option></select></label>
        <button class="btn wide" type="button" id="hand-pin">Pin with these numbers</button>
      </div></details>`;
  if (site) drawPlan($("#plan"));
}

// ---------------------------------------------------------------- Twin
const VIEW_ICONS = {
  home: `<path d="M3 15h18M5 15V9l3-3h8l3 3v6M3 19h18"/>`,
  top: `<rect x="4" y="9" width="16" height="6" rx="1"/><path d="M12 3v3M12 18v3M9 5l3-2 3 2"/>`,
  side: `<path d="M2 16h20M4 16l3-7h10l3 7M7 9v7M12 9v7M17 9v7"/>`,
  deck: `<path d="M9 21L11 4M15 21L13 4M12 8v2M12 13v2M12 18v2"/>`,
  station: `<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="8"/>`,
};

function hudHtml() {
  const head = link.headline(), capture = link.capturing();
  const word = capture ? "Extracting" : head ? "Last window" : link.mode === "offline" ? "No node" : "Standing by";
  return `<div class="line">${word}${link.mode === "sim" ? " · <b>SIMULATED</b>" : ""}</div>
    <div class="big">${head ? fixed(head.hz, 2) : "0.00"}<small>Hz${head ? ` · S${head.sensor}${head.axis.toUpperCase()}` : ""}</small></div>`;
}

function updateHud() {
  const node = $(".hud", screens.twin);
  if (node) node.innerHTML = hudHtml();
  else renderTwin();
}

function renderTwin() {
  const site = state.site;
  if (!site) {
    screens.twin.innerHTML = `<div class="card empty-twin stack"><b>No bridge pinned yet</b><span class="note">The twin is built from the bridge you pin.</span>
      <button class="btn go wide" type="button" id="pin-bundled">Pin Buntun Bridge</button><button class="btn wide" type="button" data-go="site">Choose another bridge</button></div>`;
    return;
  }
  const span = spanOfStation();
  const info = state.twinInfo || {};
  const side = state.station.v > 0.25 ? 1 : state.station.v < -0.25 ? -1 : 0;
  screens.twin.innerHTML = `
    <div class="hud">${hudHtml()}</div>
    <div class="views">
      ${Object.entries(VIEW_ICONS).map(([name, icon]) => `<button type="button" data-view="${name}" aria-label="${name} view"><svg viewBox="0 0 24 24">${icon}</svg></button>`).join("")}
      <button type="button" data-layer="buildings" aria-pressed="${state.layers.buildings}" aria-label="Buildings"><svg viewBox="0 0 24 24"><path d="M4 20V9l6-3v14M10 20V4l10 4v12M3 20h18M13 10h3M13 14h3"/></svg></button>
      <button type="button" data-layer="labels" aria-pressed="${state.layers.labels}" aria-label="Labels"><svg viewBox="0 0 24 24"><path d="M5 6h14M12 6v13M9 19h6"/></svg></button>
    </div>
    <div class="sheet ${state.sheetOpen ? "" : "closed"}">
      <span class="credit" style="top:-18px">${site.source === "hand" ? "drawn from your numbers" : ATTRIBUTION} · grid 100 m</span>
      <button class="grab" type="button" data-sheet aria-label="Show or hide the station panel"></button>
      <div class="row"><b style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${escapeHtml(site.name)}</b><span class="tag ${site.source === "hand" ? "warn" : "go"}">${site.source === "bundled" ? "built in" : site.source === "osm" ? "cloned" : "by hand"}</span></div>
      <input id="along" type="range" min="0" max="1000" value="${Math.round(state.station.u * 1000)}" aria-label="Position of the node along the bridge">
      <div class="cols">
        <div><span>Station</span><b id="st-id">${stationId()}</b></div>
        <div><span>From start</span><b id="st-m">${Math.round(state.station.u * bridgeLength())} m</b></div>
        <div><span>Span</span><b id="st-span">${span ? `${span.index + 1} / ${span.count}` : "–"}</b></div>
      </div>
      <div class="more">
        <div class="row" style="margin-top:10px">
          <div class="seg" style="flex:1.2">${[[-1, "Left"], [0, "Centre"], [1, "Right"]].map(([value, name]) => `<button type="button" data-side="${value}" aria-pressed="${side === value}">${name}</button>`).join("")}</div>
          <button class="btn small" type="button" id="model">Model</button>
        </div>
        <button class="btn hot wide" type="button" data-go="session" style="margin-top:10px">Record at this station</button>
        <p class="note" style="margin:10px 0 0">Turn with one finger, move and zoom with two, tap the deck to set the station. ${info.members ? info.members.toLocaleString() + " members drawn. " : ""}The colour and the motion show where the node is and the frequency it reports; they are not a measured mode shape.</p>
      </div>
    </div>`;
  fitInsets();
}

/** Tells the twin which part of the picture the panels leave free, so that views are centred in it. */
function fitInsets() {
  const sheet = $(".sheet", screens.twin);
  const tabs = $(".tabs").getBoundingClientRect().height;
  twin.setInsets($(".topbar").getBoundingClientRect().height + 58, tabs + (sheet ? sheet.getBoundingClientRect().height + 14 : 0));
}

async function openModel() {
  const site = state.site, info = state.twinInfo || {}, overrides = site.overrides || {};
  const notes = [...(info.notes || []), info.estimatedHeights ? `${info.estimatedHeights.toLocaleString()} building heights are estimated from footprint size: the map gives outlines, not heights.` : "",
    info.mapped ? `Low ground: ${info.valleyFrom}. The map holds no levels, so the river bed and the banks are schematic.` : "No map: the ground is schematic."].filter(Boolean);
  const profile = info.profile;
  const html = `
    <p>What the map gives is used as it is. Change what you can see is different on site.</p>
    <div class="stack">
      <label class="field">Structure<select id="m-structure">${[["", `As mapped (${escapeHtml(site.structure || "not mapped")})`], ["beam", "Girders (beam)"], ["truss", "Steel truss"], ["arch", "Arch"], ["suspension", "Suspension"], ["cable-stayed", "Cable-stayed"]]
        .map(([value, name]) => `<option value="${value}" ${(overrides.structure || "") === value ? "selected" : ""}>${name}</option>`).join("")}</select></label>
      <div class="row"><label class="field" style="flex:1">Number of spans<input id="m-spans" inputmode="numeric" value="${overrides.spanCount || ""}" placeholder="${info.spans || ""}"></label>
      <label class="field" style="flex:1">Deck above ground, m<input id="m-clear" inputmode="decimal" value="${overrides.clearanceM || ""}" placeholder="${fixed(info.clearanceM, 0)}"></label></div>
      <label class="field">Mass of the span per metre, kg/m (optional, for the engineer's reading)<input id="m-mass" inputmode="decimal" value="${overrides.massPerM || ""}" placeholder="from the bridge's drawings"></label>
    </div>
    ${profile ? `<h3 style="margin-top:14px">Published for this bridge</h3>${profile.facts.map((fact) => `<p>${escapeHtml(fact)}</p>`).join("")}<p class="note">Sources: ${profile.sources.map(escapeHtml).join("; ")}.</p>` : ""}
    ${notes.length ? `<h3 style="margin-top:14px">Estimated, not mapped</h3>${notes.map((note) => `<p>${escapeHtml(note)}</p>`).join("")}` : ""}`;
  const dialog = ask({ title: "The model", html, actions: [{ label: "Rebuild with these", kind: "primary", value: "save" }, { label: "Back to what the map says", value: "reset" }, { label: "Close", kind: "ghost", value: null }] });
  const read = () => ({ structure: $("#m-structure").value, spanCount: Math.round(parseFloat($("#m-spans").value)) || 0, clearanceM: parseFloat($("#m-clear").value) || 0, massPerM: parseFloat($("#m-mass").value) || 0 });
  let typed = read();
  $("#dialog").addEventListener("input", () => { typed = read(); });
  $("#dialog").addEventListener("change", () => { typed = read(); });
  const answer = await dialog;
  if (!answer) return;
  site.overrides = answer === "reset" ? {} : Object.fromEntries(Object.entries(typed).filter(([, value]) => value));
  if (site.overrides.spanCount) site.overrides.spanCount = Math.min(200, Math.max(1, site.overrides.spanCount));
  save("site", site);
  await buildScene({ keepStation: true });
}

// ---------------------------------------------------------------- Session
function sourceCard() {
  const busyNow = link.occupied();
  return `<div class="card stack">
      <div class="row"><b>Where the numbers come from</b><span class="tag ${link.mode === "live" ? "ok" : link.mode === "sim" ? "warn" : ""}">${link.mode === "live" ? "node linked" : link.mode === "sim" ? "simulated" : "no node"}</span></div>
      <div class="seg">${[["auto", "Auto"], ["node", "Node only"], ["sim", "Simulated"]].map(([value, name]) => `<button type="button" data-source="${value}" aria-pressed="${link.prefer === value}" ${busyNow ? "disabled" : ""}>${name}</button>`).join("")}</div>
      ${link.mode === "sim" ? `<div class="banner"><b>SIMULATED · NOT A MEASUREMENT</b>The firmware's own arithmetic on a made-up signal, running inside this app. Use it to learn and test; its records are marked and kept apart.</div>
        <div class="row"><span class="note">Simulated time</span><div class="seg" style="flex:1;max-width:220px">${SPEEDS.map((value) => `<button type="button" data-speed="${value}" aria-pressed="${link.speed === value}">×${value}</button>`).join("")}</div></div>` : ""}
      ${link.mode === "offline" ? `<p class="note" style="margin:0">Join the node's Wi-Fi network (SHM-xxxxxx) in Android's settings and keep it when Android says it has no internet. ${escapeHtml(link.nodeError || "")}</p>` : ""}
      ${link.mode === "live" && link.status ? `<p class="note" style="margin:0">${escapeHtml(link.status.board || "")} · firmware ${escapeHtml(link.status.fw_version || "")}</p>` : ""}
    </div>`;
}

function renderSession() {
  const status = link.status || {};
  const live = link.live || {};
  const done = live.windows_complete || 0;
  const capture = link.capturing();
  const elapsed = status.elapsed_s || 0;
  const s = status.state || "";
  const rows = (live.sensors || []).map((sensor) => `<tr><td>S${sensor.id} <span class="note">${fixed(sensor.fs_est_hz, 2)} Hz</span></td>${["x", "y", "z"].map((axis) => {
    const entry = (sensor.axes || {})[axis] || {};
    const flag = /OUTSIDE|REVIEW/i.test(entry.baseline_state || "") && !/NO BASELINE/i.test(entry.baseline_state || "");
    return `<td class="${entry.valid_peak ? (flag ? "review" : "") : "none"}">${entry.valid_peak ? fixed(entry.f_d_hz, 3) : "–"}</td>`;
  }).join("")}</tr>`).join("");
  const ready = link.mode !== "offline" && status.hardware_ready !== false;
  const waiting = /AWAIT/.test(s);
  const remaining = Math.max(0, 600 - elapsed);
  const clock = capture && /RECORD/.test(s) ? Math.floor(remaining / 60) + ":" + String(Math.floor(remaining % 60)).padStart(2, "0") : /ARMED/.test(s) ? "0:0" + Math.ceil(status.starts_in_s || 0) : waiting ? "0:00" : "10:00";
  const word = { IDLE: status.precheck_ready ? "ready" : "standing by", PRECHECK: "pre-check", ARMED: "starts in", RECORDING: "remaining", PROCESSING: "working", AWAITING_COUNT: "count?", COMPLETE: "saved" }[s] || (link.mode === "offline" ? "no node" : s.toLowerCase());
  screens.session.innerHTML = `
    <h1>Session</h1>
    <p class="lead">Ten minutes, ten one-minute windows, one vehicle count.</p>
    ${sourceCard()}
    <div class="card">
      <div class="ring" style="--p:${/RECORD/.test(s) ? Math.min(1, elapsed / 600) : waiting ? 1 : 0}"><div><b>${clock}</b><small>${escapeHtml(word)}</small></div></div>
      <div class="windows">${Array.from({ length: 10 }, (_, k) => `<i class="${k < done ? "done" : capture && k === done ? "now" : ""}"></i>`).join("")}</div>
      <p class="note" style="text-align:center;margin:8px 0 0">${escapeHtml(status.message || "")}</p>
      ${state.auto ? `<p class="note" style="text-align:center;margin:6px 0 0;color:var(--green)">VIBE is running this session for you.</p>` : ""}
    </div>
    <h2>Vehicle tally</h2>
    <div class="card stepper"><button class="btn" type="button" data-tally="-1" aria-label="One fewer">−</button><b class="num" id="tally">${state.tally}</b><button class="btn hot" type="button" data-tally="1" aria-label="One more vehicle">+</button></div>
    <div class="card stack" style="margin-top:10px">
      ${capture
        ? `<button class="btn wide" type="button" data-do="stop">Stop early (the session will not count)</button>`
        : waiting
          ? `<button class="btn go wide" type="button" data-do="save">Save with ${state.tally} vehicle${state.tally === 1 ? "" : "s"}</button>`
          : `<button class="btn go wide" type="button" data-do="auto" ${ready && !/PRECHECK|PROCESS/.test(s) ? "" : "disabled"}>Run a session for me</button>
             <div class="row"><button class="btn" style="flex:1" type="button" data-do="precheck" ${ready && !/PRECHECK|PROCESS/.test(s) ? "" : "disabled"}>Pre-check</button>
             <button class="btn primary" style="flex:1.4" type="button" data-do="start" ${ready && status.precheck_ready ? "" : "disabled"}>Start 10:00</button></div>`}
      <dl class="kv"><dt>Bridge</dt><dd>${state.site ? escapeHtml(state.site.name) : `<button class="link" data-go="site">pin one first</button>`}</dd><dt>Station</dt><dd class="num">${stationId() || "–"}</dd></dl>
    </div>
    <div class="card">
      <table class="freq"><thead><tr><th>Dominant, Hz</th><th>X</th><th>Y</th><th>Z</th></tr></thead><tbody>${rows || `<tr><td class="none" colspan="4">No live data</td></tr>`}</tbody></table>
    </div>
    <h2>This session</h2>
    <div class="card stack">
      <label class="field">Kind of session<select id="mode"><option value="pilot" ${state.form.mode !== "formal" ? "selected" : ""}>Pilot (settings not frozen yet)</option><option value="formal" ${state.form.mode === "formal" ? "selected" : ""}>Formal (frozen settings, counts toward the baseline)</option></select></label>
      <label class="field">Operator<input id="operator" value="${escapeHtml(state.form.operator)}" autocomplete="off"></label>
      <label class="field">Weather and deck note<input id="weather" value="${escapeHtml(state.form.weather_note)}" autocomplete="off"></label>
    </div>`;
}

// ---------------------------------------------------------------- Records
function bandRow(label, level) {
  if (!level || !level.n) return `<div class="band"><span>${label}</span><div class="track"></div><span class="num note">n 0</span></div>`;
  const lo = 0.5, hi = 20;
  const at = (hz) => `${Math.max(0, Math.min(100, ((hz - lo) / (hi - lo)) * 100)).toFixed(2)}%`;
  const wide = (a, b) => `left:${at(a)};width:calc(${at(b)} - ${at(a)})`;
  const has = Number.isFinite(level.sd_hz);
  return `<div class="band"><span>${label}</span><div class="track">
      ${has ? `<i class="review" style="${wide(level.review_lo_hz, level.review_hi_hz)}"></i><i class="desc" style="${wide(level.descriptive_lo_hz, level.descriptive_hi_hz)}"></i>` : ""}
      <i class="mean" style="left:${at(level.mean_hz)}"></i></div><span class="num">${fixed(level.mean_hz, 3)}</span></div>`;
}

function recordCard(record) {
  const z = axisValue(record, 2);
  const open = state.openRecord === record.id;
  const when = new Date(record.at);
  const reading = open ? interpret(record, readingOptions(record)) : null;
  return `<div class="card record" id="rec-${record.id}">
      <div class="top"><div class="hz">${fixed(z.hz, 3)}<small>Hz vertical</small></div><span class="note num">${when.toLocaleDateString(undefined, { month: "short", day: "numeric" })} ${when.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" })}</span>
        <span class="note">${escapeHtml(record.siteName || "no bridge")} · station ${escapeHtml(record.station ? record.station.id : "–")}${record.station && record.station.span ? " · span " + record.station.span : ""}</span><span class="note num">${record.vehicles ?? "–"} veh.</span></div>
      <div class="tags"><span class="tag ${record.simulated ? "warn" : "ok"}">${record.simulated ? "simulated" : "node"}</span><span class="tag">${escapeHtml(record.mode || "pilot")}</span>
        <span class="tag ${record.valid ? "go" : "bad"}">${record.valid ? "valid" : "not counted"}</span>${record.trafficLevel && record.trafficLevel !== "UNCLASSIFIED" ? `<span class="tag">${escapeHtml(record.trafficLevel.replace("_", " ").toLowerCase())}</span>` : ""}</div>
      <div class="row" style="margin-top:8px"><button class="btn small ${open ? "" : "primary"}" style="flex:1" type="button" data-reading="${record.id}">${open ? "Close the reading" : "Engineer's reading"}</button>
        <button class="btn small ghost" type="button" data-delete="${record.id}" aria-label="Delete this record">Delete</button></div>
      ${open ? `<div class="reading">
          <table class="freq"><thead><tr><th>Session median, Hz</th><th>X</th><th>Y</th><th>Z</th></tr></thead><tbody>${record.medians.map((row, k) => `<tr><td>S${k + 1}</td>${row.map((value) => `<td class="${Number.isFinite(value) ? "" : "none"}">${fixed(value, 3)}</td>`).join("")}</tr>`).join("")}</tbody></table>
          ${reading.lines.map((line) => `<div class="item ${line.level}"><span>${escapeHtml(line.label)}</span><b>${escapeHtml(line.value)}</b><p>${escapeHtml(line.note)}</p></div>`).join("")}
          ${reading.cautions.map((text) => `<p class="caution">${escapeHtml(text)}</p>`).join("")}
          ${record.qc && record.qc.length ? `<p class="caution">Quality flags from the node: ${escapeHtml(record.qc.join(", "))}.</p>` : ""}
        </div>` : ""}
    </div>`;
}

function renderRecords() {
  const mine = (state.recordsScope === "site" && state.site ? recordsFor(state.site.id) : allRecords()).sort((a, b) => (a.at < b.at ? 1 : -1));
  const sessions = (link.sessions && link.sessions.sessions) || [];
  const baseline = (link.baseline && link.baseline.sensors) || [];
  const bands = baseline.map((sensor) => Object.entries(sensor.axes || {}).map(([axis, entry]) => (Object.values(entry.levels || {}).some((level) => level.n) ? `
    <div class="card"><div class="row"><b>Sensor ${sensor.id} · ${axis.toUpperCase()}</b><span class="tag">${escapeHtml(entry.state || "")}</span></div>
      ${bandRow("Near zero", (entry.levels || {}).NEAR_ZERO)}${bandRow("Medium", (entry.levels || {}).MEDIUM)}${bandRow("Heavy", (entry.levels || {}).HEAVY)}
    </div>` : "")).join("")).join("");
  screens.records.innerHTML = `
    <h1>Records</h1>
    <p class="lead">Every finished session, by bridge and station. Open one for the engineer's reading.</p>
    <div class="row"><div class="seg" style="flex:1"><button type="button" data-scope="site" aria-pressed="${state.recordsScope === "site"}">This bridge</button><button type="button" data-scope="all" aria-pressed="${state.recordsScope === "all"}">All</button></div>
      <button class="btn small" type="button" data-do="export" ${allRecords().length ? "" : "disabled"}>Export CSV</button></div>
    <h2>On this phone · ${mine.length}</h2>
    ${mine.map(recordCard).join("") || `<div class="card"><b>No sessions yet${state.recordsScope === "site" && state.site ? " for this bridge" : ""}.</b><p class="note">Finish a session and save it with its vehicle count. With no node, the simulated one lets you try the whole run.</p>
      <button class="btn small" type="button" data-go="session">Go to Session</button></div>`}
    <h2>On the ${link.mode === "sim" ? "simulated node" : "node"}</h2>
    ${link.mode === "offline" ? `<div class="card"><b>No node linked.</b><p class="note">The node keeps the raw samples, the ten-window table and the summary of every session.</p></div>` : ""}
    ${sessions.map((item) => `<div class="card row"><div><b class="mono">${escapeHtml(item.session_id)}</b><br><span class="note">${escapeHtml(item.mode || "")} · ${escapeHtml((item.traffic_level || "").toLowerCase().replace("_", " "))} · ${fixed(item.duration_s, 0)} s${item.finalized ? "" : " · count missing"}</span></div>
      <span class="tag ${item.valid ? "go" : "warn"}">${item.valid ? "valid" : "kept, not counted"}</span></div>`).join("")}
    ${link.mode !== "offline" && !sessions.length ? `<div class="card"><span class="note">No sessions stored on it.</span></div>` : ""}
    ${bands ? `<h2>Baselines on the node</h2><p class="note" style="margin:0 2px 8px">0.5 to 20 Hz. White: mean. Teal: mean ± s. Amber: the ± 2 s review band.</p>${bands}` : ""}`;
}

// ---------------------------------------------------------------- Settings
function fold(id, icon, title, sub, inside) {
  return `<details class="fold" id="fold-${id}" data-fold="${id}" ${state.folds.has(id) ? "open" : ""}><summary><svg viewBox="0 0 24 24">${icon}</svg><span>${title}<small>${sub}</small></span></summary><div class="inside">${state.folds.has(id) ? inside() : ""}</div></details>`;
}

function renderSettings() {
  const info = native.info();
  const areas = storedAreas();
  screens.settings.innerHTML = `
    <h1>Settings</h1>
    <p class="lead">${APP_LONG}.</p>
    ${fold("guide-app", `<path d="M4 5h7v14H4zM13 5h7v14h-7zM6.500 9h2M6.500 12h2M15.500 9h2M15.500 12h2"/>`, "How to use the app", "Ten pictures, start to finish", () => `<div class="steps">${guideHtml(GUIDE.app)}</div><div class="swipe">swipe →</div>`)}
    ${fold("guide-device", `<rect x="4" y="7" width="16" height="10" rx="3"/><circle cx="9" cy="10.500" r="1"/><circle cx="15" cy="10.500" r="1"/><circle cx="12" cy="14" r="1"/>`, "How to use the device", "Power, mounting, lights", () => `<div class="steps">${guideHtml(GUIDE.device)}</div><div class="swipe">swipe →</div>`)}
    ${fold("vibe", `<circle cx="12" cy="12" r="9"/><path d="M8 12v-1M10.700 12V9M13.300 12V8M16 12v-2M8 12v1M10.700 12v3M13.300 12v4M16 12v2"/>`, "VIBE, the voice assistant", "Vibration Inspection &amp; Bridge Evaluation", () => `
      <div class="list-row"><div><b>Listen for “Hey VIBE”</b><small>Uses the microphone while the app is open.</small></div><button class="switch" type="button" role="switch" data-toggle="handsFree" aria-checked="${state.settings.handsFree}"></button></div>
      <div class="list-row"><div><b>Speak its answers</b><small>Off: answers are shown only.</small></div><button class="switch" type="button" role="switch" data-toggle="spoken" aria-checked="${state.settings.spoken}"></button></div>
      <div class="list-row"><div><b>Speech service on this phone</b><small>${info.preview ? "desktop preview" : info.speech ? "found" : "not found: voice will not work, typing will"} · microphone ${info.microphone ? "allowed" : "not allowed yet"}</small></div><button class="btn small" type="button" id="open-vibe">Open VIBE</button></div>
      <p class="note" style="margin-top:10px">What you can say:</p>
      <ul class="attempts" style="color:var(--muted)">${HELP_LINES.map((line) => `<li>${escapeHtml(line)}</li>`).join("")}</ul>
      <p class="note">VIBE runs on this phone. It is a set of rules and notes written from the project's documents, not a trained language model, and it never judges whether a bridge is safe.</p>`)}
    ${fold("source", `<path d="M5 12a7 7 0 0 1 14 0M8 12a4 4 0 0 1 8 0"/><circle cx="12" cy="15" r="1.500"/><path d="M12 16.500V20"/>`, "Node or simulated node", "Works with or without the device", () => `
      ${sourceCard().replace('<div class="card stack">', '<div class="stack">')}
      <div class="list-row" style="margin-top:6px"><div><b>Erase the simulated node's storage</b><small>Its sessions, frozen settings and baseline. Phone records are kept.</small></div><button class="btn small" type="button" data-do="erase-sim">Erase</button></div>`)}
    ${fold("maps", `<path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14"/>`, "Maps kept on this phone", `${areas.length} downloaded area${areas.length === 1 ? "" : "s"} · Buntun Bridge built in`, () => `
      <div class="list-row"><div><b>Buntun Bridge</b><small>Built in · fetched ${escapeHtml("2026-11-28")} · radius 1.5 km</small></div><span class="tag go">built in</span></div>
      ${areas.map((area) => `<div class="list-row"><div><b class="num">${fixed(area.lat, 4)}, ${fixed(area.lon, 4)}</b><small>${metresText(area.radiusM)} radius · ${escapeHtml(area.fetched || "")} · ${escapeHtml(area.source || "")}</small></div>
        <button class="btn small ghost" type="button" data-forget="${escapeHtml(area.key)}">Delete</button></div>`).join("")}
      <p class="note" style="margin-top:10px">Map data ${ATTRIBUTION}, Open Database Licence. <button class="link" data-url="https://www.openstreetmap.org/copyright">openstreetmap.org/copyright</button></p>`)}
    ${fold("credits", `<path d="M12 4l2.300 4.900 5.200.700-3.800 3.700.900 5.300L12 16.100 7.400 18.600l.900-5.300L4.500 9.600l5.200-.700z"/>`, "Credits", "Who made this, and where", () => CREDITS_HTML)}
    ${fold("legal", `<path d="M12 3l7 3v6c0 4.200-3 7.500-7 9-4-1.500-7-4.800-7-9V6z"/><path d="M9 12l2 2 4-4"/>`, "Privacy and legal", "What the app does with your data", () => LEGAL_HTML)}
    ${fold("about", `<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.500v.500"/>`, "About this phone and build", `SPAN ${escapeHtml(info.version || "")}`, () => `
      <dl class="kv"><dt>App version</dt><dd class="num">${escapeHtml(info.version || "")}${info.debug ? " (debug build)" : ""}</dd><dt>Phone</dt><dd>${escapeHtml(info.model || "")}</dd>
        <dt>Android</dt><dd class="num">${escapeHtml(String(info.android || ""))} (API ${escapeHtml(String(info.sdk || ""))})</dd><dt>WebView</dt><dd class="num">${escapeHtml(info.webView || "")}</dd>
        <dt>Twin</dt><dd class="num">${state.twinInfo ? `${state.twinInfo.members.toLocaleString()} members · ${fixed(twin.stats().fps, 0)} fps` : "not built"}</dd>
        <dt>Records on this phone</dt><dd class="num">${allRecords().length}</dd></dl>
      <button class="btn wide" type="button" data-do="erase-all" style="margin-top:12px">Erase everything on this phone</button>`)}`;
}

// ---------------------------------------------------------------- VIBE's panel
const STATE_WORDS = { off: "Tap the round button and speak, or type below.", wake: "Listening for “Hey VIBE”…", command: "Listening. Say what you need.", hearing: "Hearing you…", thinking: "Working it out…",
  speaking: "Speaking…", asking: "Waiting for the microphone permission…", blocked: "The microphone is not allowed.", unavailable: "No speech service on this phone. Type instead.", error: "Speech stopped." };

function vibeState() {
  if (vibe.state === "wake" && vibe.stage === "command") return "command";
  return vibe.state;
}

function renderVibe(light) {
  const now = vibeState();
  const orb = $("#orb");
  orb.dataset.state = now;
  orb.style.setProperty("--level", String(vibe.level));
  if (!state.vibeOpen) return;
  const panel = $("#vibe");
  const big = $(".orb.big", panel);
  if (light && big) {
    big.dataset.state = now;
    big.style.setProperty("--level", String(vibe.level));
    const hearing = $(".say.hearing", panel);
    if (hearing) hearing.textContent = vibe.partial;
    return;
  }
  const typed = $("#vibe-text") ? $("#vibe-text").value : "";
  const note = vibe.lastNote;
  const bubbles = vibe.log.filter((item) => item.who !== "vibe-note").slice(-14).map((item) => `<div class="say ${item.who}">${escapeHtml(item.text)}</div>`).join("");
  panel.innerHTML = `
    <div class="head">
      <button class="orb big" type="button" id="vibe-talk" data-state="${now}" style="--level:${vibe.level}" aria-label="Speak to VIBE"><i></i><i></i><i></i><i></i><i></i></button>
      <div><b>VIBE</b><small>Vibration Inspection &amp; Bridge Evaluation</small><div class="state">${escapeHtml(vibe.detail && /blocked|error|unavailable/.test(now) ? vibe.detail : STATE_WORDS[now] || "")}</div></div>
      <button class="close" type="button" id="vibe-close" aria-label="Close">×</button>
    </div>
    <div class="talk" id="vibe-log">
      ${bubbles || `<div class="say vibe">I work this app for you and answer from the project's notes. Try “Run a session for me”, or ask where to place the node.</div>`}
      ${note && vibe.log.length && vibe.log[vibe.log.length - 1].who !== "you" ? `<div class="say vibe"><b>${escapeHtml(note.title)}</b>${note.body.map((line) => `<span class="more">${escapeHtml(line)}</span>`).join("")}</div>` : ""}
      <div class="say hearing">${escapeHtml(vibe.partial)}</div>
    </div>
    <div class="foot">
      <div class="suggest">${SUGGESTIONS.map((text) => `<button type="button" data-say="${escapeHtml(text)}">${escapeHtml(text)}</button>`).join("")}</div>
      <form class="ask" id="vibe-form"><input class="input" id="vibe-text" placeholder="Type a request or a question" autocomplete="off" enterkeyhint="send" value="${escapeHtml(typed)}">
        <button class="btn primary" aria-label="Send"><svg viewBox="0 0 24 24"><path d="M4 12h15M13 6l6 6-6 6"/></svg></button>
        <button class="btn" type="button" id="vibe-mic" aria-label="Speak"><svg viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg></button></form>
      <div class="row" style="margin-top:10px"><span class="note">Listen for “Hey VIBE”</span><button class="switch" type="button" role="switch" data-toggle="handsFree" aria-checked="${state.settings.handsFree}"></button></div>
    </div>`;
  const log = $("#vibe-log");
  log.scrollTop = log.scrollHeight;
}

function openVibe(open) {
  state.vibeOpen = open;
  $("#vibe").hidden = !open;
  if (open) renderVibe();
}

// ---------------------------------------------------------------- drawing a screen
const renderers = { site: renderSite, twin: renderTwin, session: renderSession, records: renderRecords, settings: renderSettings };
let typing = false;

function render() {
  if (typing) return;                          // never rebuild a screen under the person's fingers
  renderers[state.screen]();
  $("#site-name").textContent = state.site ? state.site.name : "No bridge pinned";
  $("#site-sub").textContent = state.site ? `${fixed(bridgeLength(), 0)} m · station ${stationId()}` : "Pin a bridge to start";
}

function go(screen) {
  if (!screens[screen]) return;
  state.screen = screen;
  document.body.dataset.screen = screen;
  for (const [name, node] of Object.entries(screens)) node.classList.toggle("on", name === screen);
  for (const button of document.querySelectorAll(".tabs button")) button.classList.toggle("on", button.dataset.go === screen);
  if (screen === "twin") twin.start();
  else twin.pause();
  if (screen === "records") link.refreshRecords();
  typing = false;
  render();
}

window.spanBack = () => {
  if (ask.close) { ask.close(); return true; }
  if (state.vibeOpen) { openVibe(false); return true; }
  if (state.screen !== (state.site ? "twin" : "site")) { go(state.site ? "twin" : "site"); return true; }
  return false;
};

// ---------------------------------------------------------------- events
const textInput = (target) => target.matches("input:not([type=range]), select, textarea") && !target.closest("#vibe") && !target.closest("#dialog");
document.addEventListener("focusin", (event) => { if (textInput(event.target) && event.target.tagName !== "SELECT") typing = true; });
document.addEventListener("focusout", (event) => {
  if (!textInput(event.target)) return;
  typing = false;
  if (event.target.id === "operator") state.form.operator = event.target.value;
  if (event.target.id === "weather") state.form.weather_note = event.target.value;
  save("form", state.form);
});
document.addEventListener("change", (event) => {
  if (event.target.id !== "mode") return;
  state.form.mode = event.target.value;
  save("form", state.form);
});
document.addEventListener("input", (event) => {
  if (event.target.id !== "along") return;
  state.station.u = event.target.value / 1000;
  twin.setStation(state.station.u, state.station.v);
  save("station", state.station);
  const span = spanOfStation();
  $("#st-id").textContent = stationId();
  $("#st-m").textContent = Math.round(state.station.u * bridgeLength()) + " m";
  $("#st-span").textContent = span ? `${span.index + 1} / ${span.count}` : "–";
  $("#site-sub").textContent = `${fixed(bridgeLength(), 0)} m · station ${stationId()}`;
});
document.addEventListener("toggle", (event) => {
  const node = event.target;
  if (!node.dataset || !node.dataset.fold) return;
  const had = state.folds.has(node.dataset.fold);
  if (node.open) state.folds.add(node.dataset.fold);
  else state.folds.delete(node.dataset.fold);
  if (node.open && !had && state.screen === "settings") render();     // a section is filled when it is first opened
}, true);
document.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (event.target.id === "vibe-form") {
    const box = $("#vibe-text");
    const text = box.value.trim();
    box.value = "";
    if (text) vibe.handle(text, false);
  }
  if (event.target.id === "search") {
    const text = $("#search-text").value.trim();
    typing = false;
    if (text.length < 3) return toast("Type at least three letters.");
    document.activeElement && document.activeElement.blur();
    await searchName(text);
  }
});

on("area", (event) => {
  if (!event.stage) return;
  state.find.stage = event.stage;
  const node = $("#find-stage");
  if (node) node.textContent = event.stage;
});

document.addEventListener("click", async (event) => {
  const target = event.target.closest("button");
  if (!target || target.closest("#dialog")) return;
  const data = target.dataset;
  if (data.go) return go(data.go);
  if (target.id === "orb") return openVibe(!state.vibeOpen);
  if (target.id === "vibe-close") return openVibe(false);
  if (target.id === "vibe-talk" || target.id === "vibe-mic") return talkToVibe();
  if (target.id === "open-vibe") return openVibe(true);
  if (data.say) return vibe.handle(data.say, false);
  if (data.toggle === "handsFree") return setHandsFree(!state.settings.handsFree).then(() => renderVibe());
  if (data.toggle === "spoken") {
    state.settings.spoken = !state.settings.spoken;
    vibe.spoken = state.settings.spoken;
    saveSettings();
    return render();
  }
  if (target.id === "link-chip") return go("session");
  if (data.url) return native.openUrl(data.url);
  if (data.licence) {
    const text = await (await fetch(data.licence)).text();
    return ask({ title: "Licence", html: `<pre class="attempts" style="white-space:pre-wrap;max-height:50vh;overflow:auto">${escapeHtml(text)}</pre>`, actions: [{ label: "Close", value: null }] });
  }

  // site
  if (target.id === "pin-bundled") return pinBundled();
  if (target.id === "find") return findNearMe();
  if (data.place) {
    const place = state.find.places[Number(data.place)];
    return lookAround({ lat: place.lat, lon: place.lon }, "around " + place.name.split(",")[0]);
  }
  if (data.choose) {
    const index = Number(data.choose);
    state.find.choice = state.find.choice === index ? null : index;
    const bridge = state.find.bridges[index];
    state.find.radius = RADII.find((radius) => radius >= bridge.lengthM * 0.75 + 200) || RADII[RADII.length - 1];
    return render();
  }
  if (data.radius) {
    state.find.radius = Number(data.radius);
    return render();
  }
  if (data.clone) return cloneAndPin(state.find.bridges[Number(data.clone)], state.find.radius);
  if (data.reclone) return cloneAndPin(state.site, Number(data.reclone));
  if (target.id === "unpin") {
    const sure = await ask({ title: "Unpin this bridge?", html: "<p>Its records stay on the phone. Its downloaded map stays too, until you delete it in Settings.</p>", actions: [{ label: "Unpin", kind: "hot", value: true }, { label: "Keep it", kind: "ghost", value: false }] });
    if (!sure) return;
    state.site = null;
    state.world = null;
    native.remove("site");
    return render();
  }
  if (target.id === "hand-pin") {
    const length = parseFloat($("#hand-length").value), width = parseFloat($("#hand-width").value);
    if (!(length > 0)) return toast("Enter the length in metres.");
    typing = false;
    return pinByHand($("#hand-name").value.trim(), length, width, $("#hand-structure").value);
  }

  // twin
  if (data.view) return twin.view(data.view);
  if (data.layer) {
    state.layers[data.layer] = !state.layers[data.layer];
    twin.setLayer(data.layer, state.layers[data.layer]);
    return renderTwin();
  }
  if (data.sheet !== undefined) {
    state.sheetOpen = !state.sheetOpen;
    return renderTwin();
  }
  if (data.side !== undefined) return setStation(state.station.u, Number(data.side));
  if (target.id === "model") return openModel();

  // session
  if (data.tally) {
    setTally(state.tally + Number(data.tally));
    native.haptic();
    const node = $("#tally");
    if (node) node.textContent = state.tally;
    const saveButton = $('[data-do="save"]');
    if (saveButton) saveButton.textContent = `Save with ${state.tally} vehicle${state.tally === 1 ? "" : "s"}`;
    return;
  }
  if (data.source) {
    if (link.occupied()) return toast("A session is running. Change the source when it has finished.");
    return link.setPrefer(data.source).then(render);
  }
  if (data.speed) return link.setSpeed(Number(data.speed)).then(render);
  if (data.do === "precheck") return toast(await doPrecheck());
  if (data.do === "start") return toast(await doStart());
  if (data.do === "stop") return toast(await doStop());
  if (data.do === "save") return toast(await doSave());
  if (data.do === "auto") {
    const answer = await startAuto();
    vibe.say(answer.text);
    return toast(answer.text);
  }

  // records
  if (data.scope) {
    state.recordsScope = data.scope;
    return render();
  }
  if (data.reading) {
    state.openRecord = state.openRecord === data.reading ? null : data.reading;
    return render();
  }
  if (data.delete) {
    const sure = await ask({ title: "Delete this record?", html: "<p>Only the phone's copy is removed. The node keeps its own files.</p>", actions: [{ label: "Delete", kind: "hot", value: true }, { label: "Keep it", kind: "ghost", value: false }] });
    if (!sure) return;
    removeRecord(data.delete);
    if (state.site) twin.setStations(stationsOf(state.site.id).filter((item) => item.id !== stationId()));
    return render();
  }
  if (data.do === "export") return toast(await actions.exportRecords());

  // settings
  if (data.forget) {
    forgetArea(data.forget);
    if (state.site && state.site.areaKey === data.forget) toast("The pinned bridge keeps its outline but has lost its surroundings. Clone it again from Site.");
    return render();
  }
  if (data.do === "erase-sim") {
    if (link.occupied()) return toast("A session is running.");
    const answer = await link.simulated.erase();
    toast(answer.message || answer.error || "Erased.");
    return link.refreshRecords();
  }
  if (data.do === "erase-all") {
    const sure = await ask({ title: "Erase everything on this phone?", html: "<p>The pinned bridge, the downloaded maps, all records, the simulated node's storage and every setting are removed. The node itself is not touched.</p>",
      actions: [{ label: "Erase everything", kind: "hot", value: true }, { label: "Cancel", kind: "ghost", value: false }] });
    if (!sure) return;
    for (const area of storedAreas()) forgetArea(area.key);
    for (const key of ["site", "station", "form", "settings", "tally", "records", "areas", "simnode", "source", "simSpeed"]) native.remove(key);
    location.reload();
  }
});

// ---------------------------------------------------------------- start
async function begin() {
  go(state.site ? "twin" : "site");
  link.begin();
  if (state.site) await buildScene({ keepStation: true });
  if (state.settings.handsFree && state.settings.microphoneAgreed) vibe.setHandsFree(true);
  renderVibe();
  native.log(`SPAN started: site ${state.site ? state.site.name : "none"}, source ${link.prefer}`);
}
begin();

// A debug build can be inspected over USB (chrome://inspect): the program's parts are reachable as window.span.
if (!onAndroid || native.info().debug) window.span = { state, twin, link, vibe, actions, go, render };

// Desktop preview only (never on the phone): ?pin=buntun&screen=session&sim=30&say=... sets a screen up for a picture.
if (!onAndroid) {
  const query = new URLSearchParams(location.search);
  (async () => {
    if (query.get("pin") === "buntun" && !(state.site && state.site.id === BUNDLED.bridgeId)) await pinBundled();
    if (query.has("u")) setStation(Number(query.get("u")), 0);
    if (query.has("sim")) {
      await link.setPrefer("sim");
      await link.setSpeed(Number(query.get("sim")) || 1);
    }
    if (query.has("fold")) query.get("fold").split(",").forEach((id) => state.folds.add(id));
    if (query.has("screen")) go(query.get("screen"));
    if (query.has("view")) twin.view(query.get("view"), false);
    if (query.has("vibe")) openVibe(true);
    if (query.has("say")) await vibe.handle(query.get("say"), false);
    render();
  })();
}
