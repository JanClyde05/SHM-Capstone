// Checks VIBE's hearing and understanding against phrases with known answers.  node tools/check_vibe.mjs
import { heardName, understand, numberIn, answerFromNotes } from "../app/src/main/assets/www/js/vibe.js";

const wake = [
  ["hey vibe", true], ["Hey Vibe, open the twin", true], ["hi five start recording", true], ["hey bibe", true], ["hey vibes", true], ["a vibe top view", true],
  ["okay vibe", true], ["hey vive add one vehicle", true], ["hey vine", true], ["high five", true], ["hey babe", true], ["vibe stop listening", true], ["hay vybe", true],
  ["hello vibe what is the status", true], ["hey v", true], ["hey 5", true],
  ["the vibration is high", false], ["start recording", false], ["we have five trucks", false], ["hey there", false], ["what is the frequency", false], ["i have a wife", false],
];
const intents = [
  ["open the twin", "go", { screen: "twin" }], ["go to records", "go", { screen: "records" }], ["open settings", "go", { screen: "settings" }], ["show me the guide", "go", { screen: "settings", section: "guide" }],
  ["take me to the session screen", "go", { screen: "session" }], ["back to the site", "go", { screen: "site" }], ["show the credits", "go", { screen: "settings", section: "credits" }],
  ["top view", "view", { view: "top" }], ["show me the side view", "view", { view: "side" }], ["deck view", "view", { view: "deck" }], ["show the whole bridge", "view", { view: "home" }],
  ["reset the camera", "view", { view: "home" }], ["zoom to the station", "view", { view: "station" }], ["where is the device", "view", { view: "station" }],
  ["move the device to mid span", "place", { where: "mid" }], ["put the node at 365 metres", "place", { where: "metres", value: 365 }], ["place the device on span five", "place", { where: "span", value: 5 }],
  ["move the station to forty percent", "place", { where: "percent", value: 40 }], ["put it at the quarter point", "place", { where: "fraction", value: 0.25 }], ["move the device to the left side", "place", { where: "side", value: -1 }],
  ["check the sensors", "precheck", {}], ["run a pre check", "precheck", {}], ["start recording", "start", {}], ["begin the session", "start", {}], ["start", "start", {}],
  ["stop the recording", "stop", {}], ["abort the session", "stop", {}], ["run a session for me", "auto", {}], ["collect the data automatically", "auto", {}], ["do the recording by yourself", "auto", {}],
  ["save with forty two vehicles", "save", { n: 42 }], ["finalize", "save", {}], ["save", "save", {}],
  ["add one vehicle", "tally_add", { n: 1 }], ["add three trucks", "tally_add", { n: 3 }], ["plus two", "tally_add", { n: 2 }], ["one more", "tally_add", { n: 1 }], ["another car", "tally_add", { n: 1 }],
  ["minus one", "tally_add", { n: -1 }], ["remove two vehicles", "tally_add", { n: -2 }], ["set the count to 17", "tally_set", { n: 17 }], ["i counted twenty five", "tally_set", { n: 25 }],
  ["how many vehicles", "tally_ask", {}], ["two trucks", "tally_add", { n: 2 }],
  ["use the simulated node", "source", { source: "sim" }], ["demo mode", "source", { source: "sim" }], ["use the real device", "source", { source: "node" }],
  ["thirty times faster", "speed", { value: 30 }], ["speed up", "speed", { value: 30 }], ["real time", "speed", { value: 1 }],
  ["find bridges near me", "find", {}], ["nearest bridge", "find", {}], ["use buntun bridge", "pin_bundled", {}], ["clone the area again", "clone", {}], ["refresh the map", "clone", {}],
  ["what is the status", "status", {}], ["how much time is left", "status", {}], ["what is the result", "result", {}], ["what did we get", "result", {}], ["explain the last result", "explain", {}],
  ["what does that mean for an engineer", "explain", {}], ["is it normal compared to the baseline", "compare", {}], ["export the records", "export", {}], ["share the data as csv", "export", {}],
  ["who are you", "about", {}], ["what can you do", "help", {}], ["thank you", "thanks", {}], ["hello", "greet", {}], ["stop listening", "sleep", {}], ["be quiet", "hush", {}], ["say that again", "repeat", {}],
  ["where do i place the node", "ask", {}], ["what is a session", "ask", {}], ["what does the frequency mean", "ask", {}], ["is the bridge safe", "ask", {}], ["what do the leds mean", "ask", {}],
  ["how do i connect to the wifi", "ask", {}], ["what is the natural frequency", "ask", {}],
];
const numbers = [["forty two", 42], ["a hundred and three", 103], ["17", 17], ["three", 3], ["one thousand two hundred", 1200], ["no number here", NaN], ["twenty", 20], ["2.5 metres", 2.5]];
const notes = [["where do i place the node", "place"], ["is the bridge safe", "limits"], ["what do the leds mean", "leds"], ["how do i connect to the wifi", "wifi"], ["what is a session", "session"],
  ["what does the frequency mean", "frequency"], ["how is the map cloned", "clone"], ["does it record my microphone", "privacy"], ["what is the simulated node", "simulated"]];

let failed = 0;
const check = (ok, text) => { if (!ok) { failed++; console.log("FAIL  " + text); } };
for (const [phrase, expected] of wake) check(heardName(phrase).woke === expected, `wake "${phrase}" -> ${heardName(phrase).woke}, expected ${expected}`);
for (const [phrase, intent, details] of intents) {
  const got = understand(phrase);
  let ok = got.intent === intent;
  for (const [key, value] of Object.entries(details)) if (got[key] !== value) ok = false;
  check(ok, `"${phrase}" -> ${JSON.stringify(got)}, expected ${intent} ${JSON.stringify(details)}`);
}
for (const [phrase, value] of numbers) check(Object.is(numberIn(phrase), value), `number "${phrase}" -> ${numberIn(phrase)}, expected ${value}`);
for (const [phrase, id] of notes) check((answerFromNotes(phrase) || {}).id === id, `note "${phrase}" -> ${(answerFromNotes(phrase) || {}).id}, expected ${id}`);
check(heardName("hey vibe open the twin").rest === "open the twin", "rest after the name");
const total = wake.length + intents.length + numbers.length + notes.length + 1;
console.log(`${total - failed} of ${total} checks passed`);
process.exit(failed ? 1 : 0);
