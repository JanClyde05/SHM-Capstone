// VIBE: Vibration Inspection & Bridge Evaluation, the assistant of this app.
// It listens for its name ("hey vibe"), understands a fixed set of spoken or typed requests, does them through the
// same functions the buttons use, and answers questions from notes written from the project's own documents.
// It runs on the phone. It is rules and notes, NOT a trained language model, and it says so when asked.
// The planned trained replacement is described in docs/AI_PLAN.md; this file is what it must at least match.

// ---------------------------------------------------------------- hearing its name
// Speech services rarely write "vibe" the way it is said, least of all with a Filipino accent (v and b, f and p
// are close). So the name is accepted in the spellings such services actually produce.
// A clear greeting ("hey", "hi", "okay"...) may be followed by any of the near-misses; a mumbled one ("a", "the")
// only by the name itself, or ordinary sentences would wake it.
const GREETING = "(?:h[eaiy]{1,3}y?|hello|halo|ok(?:ay)?|yo|hoy|uy|oy|high|ey|ay)";
const NAME = "(?:vibe?s?|vybes?|vaibs?|vives?|bibes?|bives?|baibs?|vibez|vibs|fives?|vines?|hives?|vice|wipes?|wife|vape|babe|bae|vi|v|5)";
const WAKE = new RegExp(`\\b${GREETING}[\\s,]*${NAME}\\b[\\s,.!?]*`, "i");
const DIRECT = /\b(?:(?:a|the|he|eh|oh)\s+)?(?:vibes?|vybes?|vaibs?|heyvibes?|hey5|hi5)\b[\s,.!?]*/i;

/** Was the assistant's name said? Returns {woke, rest}: rest is whatever followed the name in the same breath. */
export function heardName(text) {
  const tidy = String(text || "").toLowerCase().replace(/[’']/g, "").trim();
  let match = WAKE.exec(tidy);
  if (!match) match = DIRECT.exec(tidy);
  if (!match) return { woke: false, rest: "" };
  return { woke: true, rest: tidy.slice(match.index + match[0].length).trim() };
}

// ---------------------------------------------------------------- numbers as words
const SMALL = { zero: 0, oh: 0, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, thirteen: 13,
  fourteen: 14, fifteen: 15, sixteen: 16, seventeen: 17, eighteen: 18, nineteen: 19 };
const TENS = { twenty: 20, thirty: 30, forty: 40, fourty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90 };

/** The first number in a phrase, as digits or as words ("twenty five", "a hundred and three"). NaN when there is none. */
export function numberIn(text) {
  const tidy = String(text || "").toLowerCase();
  const digits = /(\d+(?:\.\d+)?)/.exec(tidy);
  if (digits) return parseFloat(digits[1]);
  let total = 0, current = 0, seen = false;
  for (const word of tidy.replace(/-/g, " ").split(/\s+/)) {
    if (word in SMALL) { current += SMALL[word]; seen = true; }
    else if (word in TENS) { current += TENS[word]; seen = true; }
    else if (word === "hundred" && (seen || true)) { current = (current || 1) * 100; seen = true; }
    else if (word === "thousand") { total += (current || 1) * 1000; current = 0; seen = true; }
    else if (word === "and" && seen) continue;
    else if (word === "a" || word === "an") continue;
    else if (seen) break;
  }
  return seen ? total + current : NaN;
}

// ---------------------------------------------------------------- what was asked
const has = (text, pattern) => pattern.test(text);

/** Turns a phrase into {intent, ...details}. intent "ask" means: answer from the notes. */
export function understand(phrase) {
  const text = " " + String(phrase || "").toLowerCase().replace(/[’']/g, "").replace(/[^a-z0-9.%\s]/g, " ").replace(/\s+/g, " ").trim() + " ";
  const n = numberIn(text);
  if (!text.trim()) return { intent: "nothing" };

  if (has(text, / (stop listening|go to sleep|sleep now|good ?bye|never ?mind|thats all|that is all|dismiss) /)) return { intent: "sleep" };
  if (has(text, / (be quiet|quiet|stop talking|shut up|silence|hush) /)) return { intent: "hush" };
  if (has(text, / (repeat|say (that|it) again|come again|pardon|what did you say) /)) return { intent: "repeat" };

  // vehicle tally
  if (has(text, / how many (vehicles?|cars?|trucks?)/) || has(text, / (what is|whats) the (count|tally) /)) return { intent: "tally_ask" };
  if (has(text, / (set|make|change) (the )?(count|tally|vehicles?)( count)? (to|at) /) || has(text, / (count|tally) is /) || has(text, / i counted /)) return Number.isFinite(n) ? { intent: "tally_set", n } : { intent: "tally_ask" };
  if (has(text, / (minus|remove|subtract|take away|take off|undo|less) /) && has(text, / (one|vehicles?|cars?|trucks?|count|tally|\d+) /)) return { intent: "tally_add", n: -(Number.isFinite(n) ? n : 1) };
  const vehicleWord = / (vehicles?|cars?|trucks?|bus|buses|jeeps?|jeepneys?|tricycles?|motorcycles?|motors?|vans?|trailers?) /;
  if (has(text, / (add|plus|another|one more|count) /) && (has(text, vehicleWord) || Number.isFinite(n) || has(text, / (another|one more) /)) && !has(text, / (record|session|bridge|map|span) /))
    return { intent: "tally_add", n: Number.isFinite(n) ? n : 1 };
  if (has(text, vehicleWord) && Number.isFinite(n) && text.trim().split(" ").length <= 4) return { intent: "tally_add", n };

  // the session
  if ((has(text, / (auto|automatic|automatically|automate|by yourself|yourself|for me|on your own) /) && has(text, / (session|record|recording|collect|collection|data|measurement|measure|run|extraction) /)) ||
    has(text, / (collect|gather|take) (the |some )?(data|readings?|frequenc)/)) return { intent: "auto" };
  if (has(text, / (pre ?check|precheck|sensor check) /) || has(text, / (check|test) (the |my )?(sensors?|node|device|board|hardware) /)) return { intent: "precheck" };
  if (has(text, / (stop|abort|cancel|end|halt) (the |this )?(record|recording|session|measurement|capture|extraction|run) /) || text.trim() === "stop" || text.trim() === "abort") return { intent: "stop" };
  if (has(text, / (start|begin|commence|go ahead and) (the |a |an |another |new )?(record|recording|session|measurement|measuring|extraction|capture|run|ten minute) /) ||
    /^(start|begin|record|start now|start it|start recording)$/.test(text.trim())) return { intent: "start" };
  if (has(text, / (save|finali[sz]e|submit|store|finish) /) && !has(text, / (file|csv|export) /)) return Number.isFinite(n) ? { intent: "save", n } : { intent: "save" };

  // looking at the twin
  if (has(text, / (top|plan|birds? eye|overhead|from above) /)) return { intent: "view", view: "top" };
  if (has(text, / (side|profile) view /) || has(text, / elevation /) || has(text, / from the side /)) return { intent: "view", view: "side" };
  if (has(text, / (deck|drivers?|road|street|walk) (view|level)/) || has(text, / (stand|walk|drive) on (the )?(deck|bridge) /)) return { intent: "view", view: "deck" };
  if (has(text, / (whole|entire|full|all of the) (bridge|scene|map|site) /) || has(text, / (reset|home|default) (the )?(view|camera)? ?/) && has(text, / (view|camera|home) /)) return { intent: "view", view: "home" };
  if (has(text, / (zoom|fly|go|look|show|focus) (in |me )?(to|on|at)? ?(the |my )?(station|device|node|sensor|marker) /) || has(text, / where is (the |my )?(device|node|station|sensor) /)) return { intent: "view", view: "station" };

  // placing the device
  const asking = /^ (where|how|what|why|when|which|should|can|could|do|does|is|are) /.test(text);
  if (!asking && has(text, / (move|put|place|set|shift|position|bring|relocate) /) && has(text, / (device|node|station|sensor|marker|it) /)) {
    if (has(text, / (mid ?span|middle|centre|center|half ?way) /) && !has(text, / (lane|line|side) /)) return { intent: "place", where: "mid" };
    if (has(text, / (three quarter|3 quarter|third quarter) /)) return { intent: "place", where: "fraction", value: 0.75 };
    if (has(text, / quarter /)) return { intent: "place", where: "fraction", value: 0.25 };
    if (has(text, / span /) && Number.isFinite(n)) return { intent: "place", where: "span", value: Math.round(n) };
    if (has(text, / (percent|%) /) && Number.isFinite(n)) return { intent: "place", where: "percent", value: n };
    if (has(text, / (met(er|re)s?|m) /) && Number.isFinite(n)) return { intent: "place", where: "metres", value: n };
    if (has(text, / left /)) return { intent: "place", where: "side", value: -1 };
    if (has(text, / right /)) return { intent: "place", where: "side", value: 1 };
    if (has(text, / (centre|center|middle) (lane|line|side)? ?/)) return { intent: "place", where: "side", value: 0 };
    if (Number.isFinite(n)) return { intent: "place", where: "metres", value: n };
    return { intent: "go", screen: "twin" };
  }

  // source of the numbers
  if (has(text, / (simulat\w*|demo|demonstration|virtual|fake|pretend|without (the |a )?(device|node|hardware)|no (device|node|hardware)) /)) return { intent: "source", source: "sim" };
  if (has(text, / (real|actual|physical|true) (node|device|hardware|board|sensor) /) || has(text, / connect (to )?(the )?(node|device|board) /)) return { intent: "source", source: "node" };
  if (has(text, / (faster|speed up|fast forward|quick(er|ly)?) /) || (has(text, / (times|x) /) && Number.isFinite(n))) return { intent: "speed", value: Number.isFinite(n) ? n : 30 };
  if (has(text, / (real ?time|normal speed|slow down|slower) /)) return { intent: "speed", value: 1 };

  // the map
  if (has(text, / buntun /)) return { intent: "pin_bundled" };
  if (has(text, / (find|search|look for|show|list|any) (the |me |for )?(nearest |nearby |closest )?bridges? /) || has(text, / bridges? (near|around|close) /) || has(text, / nearest bridge /)) return { intent: "find" };
  if (has(text, / (clone|rebuild|refresh|reload|redo|download|update) (the |this )?(map|area|site|surroundings|scene|hologram|3d|twin) /)) return { intent: "clone" };

  // going somewhere in the app
  const target = has(text, / (site|map|pin|bridge list|location) /) ? "site" : has(text, / (twin|3d|three d|model|hologram|bridge view) /) ? "twin"
    : has(text, / (session|recorder|record screen|timer) /) ? "session" : has(text, / (records?|history|results|data|log|logs) /) ? "records"
      : has(text, / (settings?|options|preferences|setup|guide|instructions?|manual|tutorial|credits?|legal|privacy|licen[cs]es?|about) /) ? "settings" : "";
  const moving = has(text, / (open|go|show|switch|take|bring|navigate|display|see|view|back) /);
  const section = has(text, / (guide|instructions?|manual|tutorial|how to use) /) ? "guide" : has(text, / credits? /) ? "credits" : has(text, / (legal|privacy|licen[cs]es?|terms) /) ? "legal" : "";
  if (target && (moving || text.trim().split(" ").length <= 2)) return { intent: "go", screen: target, section };

  // what is going on, what came out
  if (has(text, / (export|share|send|download|email) /) && has(text, / (records?|data|csv|file|results?|report) /)) return { intent: "export" };
  if (has(text, / (explain|interpret|engineer\w*|what does (it|that|this) mean|meaning|stiffness|deflection|make sense of) /) && !has(text, / (how do|how to|what is a) /)) return { intent: "explain" };
  if (has(text, / (compare|baseline|normal|usual|history|before|changed?|shift) /) && has(text, / (result|reading|frequency|session|it|this|that|bridge) /)) return { intent: "compare" };
  if (has(text, / (status|progress|whats happening|what is happening|how long|time left|remaining|how much (time|longer)|are (you|we) recording|still recording) /)) return { intent: "status" };
  if (has(text, / (results?|readings?|frequency now|current frequency|latest|last (result|session|frequency)|what did (you|we) (get|measure|find)|how many hertz|the frequency) /) &&
    !has(text, / (mean|means|meaning|natural|resonan\w*|dominant|what is a|define|definition|why) /)) return { intent: "result" };

  if (has(text, / (who are you|your name|what are you|are you (an? )?(ai|robot|human)|introduce yourself|what does vibe (mean|stand for)) /)) return { intent: "about" };
  if (has(text, / (what can you do|help me|commands?|what can i (say|ask)|options|abilities) /) || text.trim() === "help") return { intent: "help" };
  if (has(text, / (thank|thanks|salamat) /)) return { intent: "thanks" };
  if (/^(hello|hi|hey|good (morning|afternoon|evening)|kumusta|kamusta)( there| vibe)?$/.test(text.trim())) return { intent: "greet" };
  return { intent: "ask", question: phrase };
}

// ---------------------------------------------------------------- notes it answers from
const NOTES = [
  { id: "place", ask: ["where", "place", "position", "mount", "station", "put", "midspan", "pier", "location"],
    title: "Where to put the node",
    say: "Put it on the deck at mid-span of one span, flat and stiff, and always on the same mark. Not over a pier: the deck hardly moves there.",
    body: ["The method uses one fixed station on the roadway deck. Mark it once and return to the same mark and the same orientation for every session: the baseline only means something if the station does not move.",
      "Mid-span of a span shows the first vertical bending mode most strongly; a quarter point also shows the second. Directly over a pier the deck hardly moves, so avoid it.",
      "Fix the node flat and stiffly (screws or a clamp onto a plate). A loose or padded mount adds its own resonance to the record. X on the lid points along the span."] },
  { id: "session", ask: ["session", "start", "record", "long", "minutes", "600", "window", "ten"],
    title: "What one session is",
    say: "One session is ten minutes of recording, cut into ten one-minute windows. You count vehicles for the same ten minutes. All ten windows must be valid for the session to count.",
    body: ["Ten minutes (600 s) of continuous recording, cut into ten one-minute windows. Each window gives one dominant frequency per sensor and axis; the session result is the median of the ten.",
      "Count vehicles for the whole ten minutes. The count puts the session into one of three traffic groups (near zero, medium, heavy) with the two cut-offs frozen after the pilot.",
      "A session is used only if all ten windows are valid. Stopping early, clipping or a timing gap makes it a record you keep but do not add to the baseline."] },
  { id: "baseline", ask: ["baseline", "review", "band", "average", "outside", "normal", "sd", "deviation"],
    title: "Baseline and review band",
    say: "The baseline is the mean and standard deviation of accepted sessions for one traffic group, sensor and axis. A new session outside mean plus or minus two s is marked for review. That is a prompt to look again, not a finding.",
    body: ["The baseline for a traffic group, sensor and axis is the mean and sample standard deviation of the accepted session results. It needs at least five sessions before it says anything.",
      "A new session is compared before it is added. Outside mean ± 2 s it is marked for review. That is a prompt to look again (station, mounting, traffic, weather), not a finding about the bridge."] },
  { id: "frequency", ask: ["frequency", "peak", "dominant", "fft", "hz", "hertz", "resonant", "resonance", "natural", "mode"],
    title: "What the frequency means",
    say: "The number is the strongest spectral line between half a hertz and twenty hertz in a one-minute window. Under ordinary traffic that is usually a natural frequency of the span, but a passing truck can add its own bounce.",
    body: ["The number shown is the largest spectral line between 0.5 and 20 Hz in a one-minute window: mean removed, Hann window, one FFT line every 1/60 Hz.",
      "It is the frequency at which the deck moved most under the traffic of that minute. Under ordinary traffic that is usually a natural frequency of the span, but a passing truck can put its own bounce (a few hertz) on top. That is why the result is a median of ten windows and why sessions are grouped by traffic.",
      "One station cannot give a mode shape. The motion drawn on the Twin shows where the node is and how fast the deck is reported to oscillate; it is not a measured shape."] },
  { id: "engineer", ask: ["engineer", "stiffness", "deflection", "interpret", "civil", "rigidity", "beam", "rule", "thumb", "period"],
    title: "The engineer's reading",
    say: "The engineer's reading turns the frequency into a period, a shift against the station's history, the stiffness change that shift would mean if the mass were the same, and the sag of an equivalent simple beam. It describes; it does not judge the bridge.",
    body: ["Each record can be opened as an engineer's reading: period, scatter between the ten windows, shift against the station's own history in hertz, per cent and standard deviations, and the stiffness change that shift would mean with the mass unchanged (2 × Δf / f).",
      "With the span length it also gives the rule-of-thumb frequency for such a span and the self-weight deflection of an equivalent simply supported beam, δ = (17.75 / f)² in millimetres.",
      "These are ways to picture one number. Frequency also moves with temperature and traffic, so a change is a reason for an engineer to look, never a rating."] },
  { id: "wifi", ask: ["wifi", "connect", "device", "offline", "internet", "link", "network", "password", "join"],
    title: "Connecting to the node",
    say: "The node is its own Wi-Fi access point named S H M and six characters. Join it in Android's Wi-Fi settings and keep the connection when Android says it has no internet.",
    body: ["The node is its own Wi-Fi access point (SHM-xxxxxx). Join it in Android's Wi-Fi settings; the name and the 16-character password are printed on the USB serial port at start-up. Keep 'stay connected' when Android says the network has no internet.",
      "The app needs the internet once per bridge, to download its map. Everything after that (twin, sessions, records, this assistant) works with no connection."] },
  { id: "simulated", ask: ["simulated", "simulation", "simulator", "demo", "fake", "without", "hardware", "virtual"],
    title: "The simulated node",
    say: "With no node on the Wi-Fi the app runs a simulated node: the firmware's own arithmetic fed by a made-up signal. Everything works, and everything it produces is marked simulated. It says nothing about a real bridge.",
    body: ["When no node answers, the app runs a simulated node inside itself: the firmware's filter, windows, peak search, session rules and baseline, fed by a made-up vibration signal. It is the same code as the PC simulator.",
      "It exists so the app can be learned and tested without hardware. Every status line and every record it makes is marked SIMULATED, and simulated records are never compared with real ones."] },
  { id: "clone", ask: ["clone", "map", "download", "area", "radius", "buildings", "openstreetmap", "osm", "hologram", "surroundings", "river"],
    title: "How the bridge site is cloned",
    say: "The app downloads the roads, building outlines, water and the bridge itself from OpenStreetMap for a circle around the bridge, once, and keeps it on the phone. Buntun Bridge is built in.",
    body: ["Positions and outlines come from OpenStreetMap: the bridge's centre line, roads, building footprints and the water. They are drawn at their real size in metres.",
      "What the map does not hold is estimated and listed under Twin, Model: building heights, the depth of the river, the number of spans. Buntun Bridge uses published figures: fourteen 73-metre steel truss spans.",
      "One download per bridge, then it works offline. Buntun Bridge ships inside the app."] },
  { id: "selftest", ask: ["self", "test", "check", "sensor", "working", "calibrate", "calibration", "selftest"],
    title: "Checking the sensors",
    say: "Run the pre-check before every session. For a deeper test send SELFTEST on the USB serial port: each sensor should shift on all three axes.",
    body: ["Pre-check runs for ten seconds and confirms that all three converters deliver samples at the right rate with no clipping.",
      "For a deeper test send SELFTEST on the USB serial port: each ADXL335 should shift by about -1.3 g on X, +1.3 g on Y and +2.2 g on Z at 3.3 V. A sensor that does not move at all is not soldered or not powered.",
      "For amplitudes in g, do the static calibration once (CAL commands). Frequencies do not depend on it."] },
  { id: "leds", ask: ["led", "leds", "light", "lights", "blink", "blinking", "indicator"],
    title: "The three lights on the board",
    say: "Power is on whenever U S B power is present. Status is on when the three converters answered at start-up. Activity blinks while samples are being taken.",
    body: ["PWR: lit whenever USB power is present.", "STATUS: lit when the three converters identified themselves at start-up; dark means the front end is not answering.",
      "ACT: blinks about one and a half times a second while samples are being taken."] },
  { id: "export", ask: ["export", "share", "csv", "file", "copy", "backup", "send", "save"],
    title: "Getting the data out",
    say: "Open Records and press Export. You get a C S V table of every session kept on this phone. The raw samples stay on the node and are downloaded from its own dashboard.",
    body: ["Records, Export writes a CSV table of every session kept on the phone: bridge, station, time, traffic count and the nine median frequencies.",
      "The raw 100 Hz samples, the ten-window table and the summary stay on the node; download them from its dashboard at 192.168.4.1 after each session."] },
  { id: "limits", ask: ["damage", "safe", "safety", "condition", "diagnose", "health", "crack", "limit", "collapse", "dangerous", "rating"],
    title: "What this cannot tell you",
    say: "I cannot tell you whether a bridge is safe or damaged. The device reports frequencies and whether a session sits inside or outside its own history. A change is a reason for an engineer to look.",
    body: ["The device reports frequencies and whether a session sits inside or outside its own history. It does not diagnose damage and it is not an inspection.",
      "Frequency also moves with temperature, traffic mass and how the node is mounted. A change is a reason to look, with an engineer, not a conclusion."] },
  { id: "privacy", ask: ["privacy", "microphone", "mic", "listening", "audio", "location", "permission", "permissions", "spy", "tracking"],
    title: "What the app does with the microphone and location",
    say: "Location is read once when you ask for bridges near you. The microphone is used only while the app is open and listening is on. The app stores no audio and has no account or advertising.",
    body: ["Location: one fix when you press Bridges near me. It is sent, as a map area, to OpenStreetMap's servers to fetch the map.",
      "Microphone: only while the app is open and VIBE's listening is on. Speech is turned into text by the phone's speech service; this app stores no audio.",
      "No account, no advertising, no analytics. Records stay on the phone until you export them."] },
];

const WORDS = /[a-z0-9]+/g;

export function answerFromNotes(question) {
  const words = new Set((String(question).toLowerCase().match(WORDS) || []));
  let best = null;
  for (const note of NOTES) {
    let score = 0;
    for (const key of note.ask) {
      const weight = 1 + key.length / 20;                 // a longer key word is a more particular one
      if (words.has(key)) score += weight;
      else if ([...words].some((word) => word.length > 3 && (word.startsWith(key) || key.startsWith(word)))) score += 0.6 * weight;
    }
    if (score > 0 && (!best || score > best.score)) best = { score, note };
  }
  return best ? best.note : null;
}

export const SUGGESTIONS = ["Run a session for me", "Where do I place it?", "Explain the last result", "Top view", "Add one vehicle", "What can you do?"];

export const HELP_LINES = [
  "Open the twin · Go to records · Open settings",
  "Top view · Side view · Deck view · Show the whole bridge",
  "Move the device to mid-span · to 365 metres · to span 5",
  "Check the sensors · Start recording · Stop recording",
  "Run a session for me",
  "Add one vehicle · Add three trucks · Minus one · How many vehicles?",
  "Save with 42 vehicles",
  "What is the status? · What is the result? · Explain it",
  "Use the simulated node · Thirty times faster · Real time",
  "Find bridges near me · Use Buntun Bridge",
  "Stop listening",
];

// ---------------------------------------------------------------- the assistant itself
/**
 * `voice` is native.voice, `listen` is native's on(); `actions` are the app's own functions (see app.js); each
 * returns the sentence to say, or a promise of it.
 */
export class Vibe {
  constructor({ voice, listen, actions, onChange, settings }) {
    this.voice = voice;
    this.actions = actions;
    this.onChange = onChange || (() => {});
    this.handsFree = !!(settings && settings.handsFree);
    this.spoken = settings ? settings.spoken !== false : true;
    this.state = "off";               // off | wake | command | hearing | thinking | speaking | asking | blocked | unavailable | error
    this.detail = "";
    this.stage = "idle";              // idle | wake (waiting for the name) | command (waiting for a request)
    this.partial = "";
    this.level = 0;
    this.log = [];
    this.lastReply = "";
    this.expect = null;               // a question VIBE asked: {kind: "count"}
    this.commandTimer = null;
    listen("voice", (event) => this.onVoice(event));
    listen("app", (event) => {
      if (event.state === "resume" && this.handsFree) this.listenForName();
    });
  }

  note(who, text) {
    this.log.push({ who, text, at: Date.now() });
    if (this.log.length > 40) this.log.shift();
  }

  setHandsFree(on) {
    this.handsFree = on;
    if (on) this.listenForName();
    else {
      this.stage = "idle";
      this.voice.stop();
    }
    this.onChange();
  }

  listenForName() {
    this.stage = "wake";
    this.voice.start(true);
  }

  /** The button: listen for one request right now. */
  pushToTalk() {
    this.voice.hush();
    this.awaitCommand();
    this.voice.start(this.handsFree);
  }

  awaitCommand(seconds = 9) {
    this.stage = "command";
    clearTimeout(this.commandTimer);
    this.commandTimer = setTimeout(() => {
      if (this.stage !== "command") return;
      this.stage = this.handsFree ? "wake" : "idle";
      this.expect = null;
      this.onChange();
    }, seconds * 1000);
    this.onChange();
  }

  onVoice(event) {
    if (event.type === "level") {
      this.level = Math.min(1, Math.max(0, (event.db + 2) / 12));
      this.onChange(true);
      return;
    }
    if (event.type === "state") {
      const map = { listening: this.stage === "command" ? "command" : "wake", starting: this.stage === "command" ? "command" : "wake", hearing: "hearing", thinking: "thinking",
        speaking: "speaking", asking: "asking", blocked: "blocked", unavailable: "unavailable", error: "error", retrying: "wake", off: "off" };
      this.state = map[event.state] || "off";
      this.detail = event.detail || "";
      if (["blocked", "unavailable", "error"].includes(this.state)) {
        this.stage = "idle";
        if (this.detail) this.note("vibe", this.detail);
      }
      if (this.state === "off" && this.stage === "command" && !this.handsFree) this.stage = "idle";
      this.onChange();
      return;
    }
    if (event.type === "partial") {
      this.partial = event.text;
      this.onChange(true);
      return;
    }
    if (event.type === "final") {
      this.partial = "";
      const texts = (event.texts || []).filter((text) => text && text.trim());
      if (!texts.length) {
        if (this.stage === "command" && !this.handsFree) this.stage = "idle";
        this.onChange();
        return;
      }
      if (this.stage === "command") {
        clearTimeout(this.commandTimer);
        const named = texts.map(heardName).find((item) => item.woke && item.rest);
        this.handle(named ? named.rest : this.best(texts), true);
        return;
      }
      for (const text of texts) {
        const heard = heardName(text);
        if (!heard.woke) continue;
        this.voice.chirp();
        if (heard.rest.split(" ").filter(Boolean).length >= 2) this.handle(heard.rest, true);
        else this.awaitCommand();
        return;
      }
      this.onChange();
    }
  }

  /** Of several transcriptions of one phrase, the first that is a known request; otherwise the first. */
  best(texts) {
    if (this.expect && this.expect.kind === "count") return texts.find((text) => Number.isFinite(numberIn(text))) || texts[0];
    return texts.find((text) => understand(text).intent !== "ask") || texts[0];
  }

  async say(text, { ask = false } = {}) {
    this.lastReply = text;
    this.note("vibe", text);
    this.onChange();
    if (this.spoken) this.voice.speak(text, "reply" + Date.now());
    if (ask) this.awaitCommand(14);
    else {
      this.stage = this.handsFree ? "wake" : "idle";
      this.onChange();
    }
  }

  /** A request, spoken or typed. */
  async handle(phrase, viaVoice = false) {
    const text = String(phrase || "").trim();
    if (!text) return;
    this.note("you", text);
    this.onChange();
    let reply = "", ask = false;
    try {
      if (this.expect && this.expect.kind === "count") {
        const n = numberIn(text);
        const said = understand(text);
        if (said.intent === "tally_add" || said.intent === "tally_set" || said.intent === "tally_ask" || said.intent === "stop" || said.intent === "sleep") {
          this.expect = null;
        } else if (Number.isFinite(n) && n >= 0 && n <= 100000) {
          this.expect = null;
          reply = await this.actions.save(Math.round(n));
          return this.say(reply);
        } else if (/\b(yes|yeah|yep|correct|right|okay|ok|save|oo|opo|sige)\b/i.test(text)) {
          this.expect = null;
          reply = await this.actions.save();
          return this.say(reply);
        } else if (/\b(no|nope|wrong|hindi)\b/i.test(text)) {
          return this.say("Tell me the number of vehicles.", { ask: true });
        }
      }
      const want = understand(text);
      const a = this.actions;
      switch (want.intent) {
        case "nothing": return;
        case "sleep":
          this.setHandsFree(false);
          reply = "Listening is off. Tap my button when you need me.";
          break;
        case "hush":
          this.voice.hush();
          this.stage = this.handsFree ? "wake" : "idle";
          this.onChange();
          return;
        case "repeat": reply = this.log.filter((item) => item.who === "vibe").slice(-1)[0]?.text || "I have not said anything yet."; break;
        case "tally_ask": reply = await a.tally(0); break;
        case "tally_set": reply = await a.tallySet(want.n); break;
        case "tally_add": reply = await a.tally(want.n); break;
        case "auto": {
          const out = await a.auto();
          reply = out.text;
          break;
        }
        case "precheck": reply = await a.precheck(); break;
        case "start": reply = await a.start(); break;
        case "stop": reply = await a.stop(); break;
        case "save": reply = await a.save(want.n); break;
        case "view": reply = await a.view(want.view); break;
        case "place": reply = await a.place(want); break;
        case "source": reply = await a.source(want.source); break;
        case "speed": reply = await a.speed(want.value); break;
        case "pin_bundled": reply = await a.pinBundled(); break;
        case "find": reply = await a.find(); break;
        case "clone": reply = await a.clone(); break;
        case "go": reply = await a.go(want.screen, want.section); break;
        case "export": reply = await a.exportRecords(); break;
        case "explain": reply = await a.explain(); break;
        case "compare": reply = await a.compare(); break;
        case "status": reply = await a.status(); break;
        case "result": reply = await a.result(); break;
        case "about": reply = "I am VIBE: Vibration Inspection and Bridge Evaluation. I run on this phone, I work the app for you and I answer from the project's notes. I am rules and notes, not a trained language model."; break;
        case "help": reply = "You can ask me to open a screen, change the view, move the device, check the sensors, run a session for me, count vehicles, save, or explain a result. The full list is on my panel."; break;
        case "thanks": reply = "You are welcome."; break;
        case "greet": reply = "Hello. Say what you need, or ask what I can do."; break;
        default: {
          const note = answerFromNotes(text);
          if (note) {
            this.note("vibe-note", note.id);
            reply = note.say;
            this.lastNote = note;
          } else {
            reply = viaVoice ? "I did not catch a request in that. Ask what I can do to hear the list." : "I have no note on that. Try: where to place the node, what a session is, what the review band means, or what the result means for an engineer.";
          }
        }
      }
    } catch (problem) {
      console.error("vibe", problem);
      reply = "That did not work: " + (problem && problem.message ? problem.message : "an error in the app") + ".";
    }
    if (reply && typeof reply === "object") {
      ask = !!reply.ask;
      if (reply.expect) this.expect = reply.expect;
      reply = reply.text;
    }
    if (reply) await this.say(reply, { ask });
  }

  /** Called by the app when it needs an answer by voice, for example the vehicle count at the end of a session. */
  question(text, expect) {
    this.expect = expect;
    return this.say(text, { ask: true });
  }

  note_for(id) {
    return NOTES.find((note) => note.id === id) || null;
  }
}

export { NOTES };
