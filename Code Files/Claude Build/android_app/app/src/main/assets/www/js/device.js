// Where the numbers come from. Two sources answer the same routes (/api/status, /api/live, /api/baseline,
// /api/sessions, the session posts and the session files):
//   live  the node on its own Wi-Fi access point (192.168.4.1), through the phone;
//   sim   a simulated node inside this app: the firmware's arithmetic in JavaScript, fed by a made-up signal.
//         It is the same code as the PC simulator (Code Files/Claude Build/simulator), run in a Web Worker.
// With the source on "auto" the app looks for the node and, while none answers, uses the simulated one so that
// every screen works without hardware. Anything simulated says SIMULATED wherever it is shown and stored.

import { native, load, save } from "./native.js";

const SIM_SOURCES = ["sim/firmware.js", "sim/engine.js", "sim/node.js"];

const WORKER_GLUE = `
const node = new self.SHM_NODE.SimulatedNode();
let last = performance.now();
setInterval(() => {
  const now = performance.now();
  node.advance(now - last);
  last = now;
}, 40);
self.onmessage = (event) => {
  const m = event.data;
  if (m.kind === "speed") { node.speed = m.value; return; }
  if (m.kind === "signal") { node.applySignal(m.options); return; }
  if (m.kind === "erase") { node.eraseEverything(); postMessage({ id: m.id, answer: { message: "Simulated storage erased." } }); return; }
  if (m.kind !== "request") return;
  let answer;
  const file = /^\\/api\\/sessions\\/([^/]+)\\/(summary|windows)$/.exec(m.path);
  if (m.method === "GET" && file) {
    const found = node.file(file[1], file[2]);
    answer = !found ? { error: "Record file is unavailable." } : file[2] === "summary" ? JSON.parse(found.data) : { text: found.data };
  } else {
    const result = node.handle(m.method, m.path, m.form || {});
    answer = result.body;
    if (result.status >= 400 && !answer.error) answer.error = answer.message || "The simulated node refused.";
  }
  postMessage({ id: m.id, answer });
};
`;

class SimulatedNode {
  constructor() {
    this.waiting = new Map();
    this.nextId = 1;
    this.starting = null;
    this.worker = null;
  }

  start() {
    if (this.starting) return this.starting;
    this.starting = (async () => {
      const sources = await Promise.all(SIM_SOURCES.map(async (file) => {
        const response = await fetch(file);
        if (!response.ok) throw new Error(file + " is missing from this build");
        return response.text();
      }));
      const kept = native.read("simnode") || "";
      const head = `self.window = self;\nlet kept = ${JSON.stringify(kept || null)};\n` +
        "self.localStorage = { getItem: () => kept, setItem: (key, value) => { kept = value; postMessage({ kind: 'persist', value }); }, " +
        "removeItem: () => { kept = null; postMessage({ kind: 'persist', value: '' }); } };\n";
      const blob = new Blob([head, ...sources.map((text) => text + "\n"), WORKER_GLUE], { type: "text/javascript" });
      this.worker = new Worker(URL.createObjectURL(blob));
      this.worker.onmessage = (event) => {
        const m = event.data;
        if (m.kind === "persist") {
          if (m.value) native.write("simnode", m.value);
          else native.remove("simnode");
          return;
        }
        const resolve = this.waiting.get(m.id);
        if (resolve) {
          this.waiting.delete(m.id);
          resolve(m.answer);
        }
      };
      this.worker.onerror = (event) => {
        console.error("simulated node", event.message);
        for (const resolve of this.waiting.values()) resolve({ error: "The simulated node stopped: " + event.message });
        this.waiting.clear();
      };
      return this;
    })();
    return this.starting;
  }

  async send(message) {
    await this.start();
    return new Promise((resolve) => {
      const id = this.nextId++;
      this.waiting.set(id, resolve);
      this.worker.postMessage(Object.assign({ id }, message));
      setTimeout(() => {
        if (this.waiting.delete(id)) resolve({ error: "The simulated node did not answer." });
      }, 8000);
    });
  }

  request(method, path, form) {
    return this.send({ kind: "request", method, path, form: form || null });
  }

  async setSpeed(value) {
    await this.start();
    this.worker.postMessage({ kind: "speed", value });
  }

  erase() {
    return this.send({ kind: "erase" });
  }
}

const onPhone = (text) => String(text || "").replace("ON THIS PC", "IN THIS APP").replace("on a PC", "in this app").replace("(PC simulator)", "(in-app simulator)");

export const SPEEDS = [1, 10, 30];

export class DeviceLink {
  constructor(onChange) {
    this.onChange = onChange;
    this.prefer = load("source", "auto");          // auto | node | sim
    this.speed = load("simSpeed", 1);
    this.mode = "offline";                         // offline | live | sim
    this.status = null;
    this.live = null;
    this.baseline = null;
    this.sessions = null;
    this.nodeError = "";
    this.simulated = new SimulatedNode();
    this.lastProbe = 0;
    this.polling = false;
    this.timer = null;
  }

  begin() {
    this.poll();
    this.timer = setInterval(() => this.poll(), 1200);
  }

  setPrefer(value) {
    this.prefer = value;
    save("source", value);
    this.lastProbe = 0;
    this.baseline = this.sessions = null;
    return this.poll();
  }

  setSpeed(value) {
    this.speed = value;
    save("simSpeed", value);
    return this.simulated.setSpeed(value);
  }

  /** True while the current source is in the middle of something that must not be interrupted by a change of source. */
  occupied() {
    return !!this.status && /PRECHECK|ARMED|RECORD|PROCESS|AWAIT/i.test(this.status.state || "");
  }

  async poll() {
    if (this.polling || document.hidden) return;
    this.polling = true;
    try {
      const now = Date.now();
      let fromNode = null;
      const simBusy = this.mode === "sim" && this.occupied();
      const due = this.mode === "live" || now - this.lastProbe > (this.mode === "sim" ? 9000 : 3500);
      if (this.prefer !== "sim" && !simBusy && due) {
        this.lastProbe = now;
        const answer = await native.device("GET", "/api/status");
        if (answer && !answer.error && answer.state) fromNode = answer;
        else this.nodeError = (answer && answer.error) || "no answer";
      }
      if (fromNode) {
        const changed = this.mode !== "live";
        this.mode = "live";
        this.status = fromNode;
        const live = await native.device("GET", "/api/live");
        if (live && !live.error) this.live = live;
        if (changed) this.baseline = this.sessions = null;
      } else if (this.prefer === "node") {
        this.mode = "offline";
        this.status = null;
        this.live = null;
      } else if (this.prefer === "sim" || this.mode !== "live" || due) {
        const changed = this.mode !== "sim";
        if (changed) await this.simulated.setSpeed(this.speed);
        const status = await this.simulated.request("GET", "/api/status");
        if (status && !status.error) {
          status.message = onPhone(status.message);
          status.front_end = onPhone(status.front_end);
          this.status = status;
          this.mode = "sim";
          const live = await this.simulated.request("GET", "/api/live");
          if (live && !live.error) this.live = live;
          if (changed) this.baseline = this.sessions = null;
        } else {
          this.mode = "offline";
          this.status = null;
          this.live = null;
          this.nodeError = (status && status.error) || "the simulated node did not start";
        }
      }
    } catch (problem) {
      console.error("poll", problem);
    } finally {
      this.polling = false;
    }
    this.onChange(this);
  }

  request(method, path, form) {
    if (this.mode === "live") return native.device(method, path, form);
    if (this.mode === "sim") return this.simulated.request(method, path, form);
    return Promise.resolve({ error: "No node is linked." });
  }

  capturing() {
    return !!this.status && /RECORD|ARMED/i.test(this.status.state || "");
  }

  /** The dominant frequency most worth drawing: the vertical axis first, then the others. */
  headline() {
    const sensors = (this.live && this.live.sensors) || [];
    for (const axis of ["z", "y", "x"])
      for (const sensor of sensors) {
        const entry = sensor.axes && sensor.axes[axis];
        if (entry && entry.valid_peak && Number.isFinite(entry.f_d_hz)) return { hz: entry.f_d_hz, sensor: sensor.id, axis };
      }
    return null;
  }

  async post(path, form) {
    const answer = await this.request("POST", path, form);
    if (answer && answer.message) answer.message = onPhone(answer.message);
    this.polling = false;
    await this.poll();
    return answer;
  }

  async refreshRecords() {
    if (this.mode === "offline") return;
    const [baseline, sessions] = await Promise.all([this.request("GET", "/api/baseline"), this.request("GET", "/api/sessions")]);
    if (baseline && !baseline.error) this.baseline = baseline;
    if (sessions && !sessions.error) this.sessions = sessions;
    this.onChange(this);
  }

  /** The stored summary of one session and its ten windows, from whichever source is in use. */
  async sessionFiles(id) {
    const summary = await this.request("GET", `/api/sessions/${id}/summary`);
    const windows = await this.request("GET", `/api/sessions/${id}/windows`);
    return { summary: summary && !summary.error ? summary : null, windowsCsv: windows && windows.text ? windows.text : "" };
  }
}
