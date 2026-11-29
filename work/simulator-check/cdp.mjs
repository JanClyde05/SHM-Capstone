// Drives a headless Edge through the DevTools protocol: go to a page, wait in real time, evaluate, take pictures.
// node cdp.mjs <port> <plan.json>   plan: [{"size":[w,h]}, {"go": url}, {"wait": ms}, {"eval": "js"}, {"shot": "file.png"}]
import fs from "node:fs";

const [port, planFile] = process.argv.slice(2);
const plan = JSON.parse(fs.readFileSync(planFile, "utf8"));
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function target() {
  for (let attempt = 0; attempt < 60; attempt++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      const page = list.find((entry) => entry.type === "page");
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(250);
  }
  throw new Error("no page target on port " + port);
}

const socket = new WebSocket(await target());
await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject; });
let nextId = 1;
const waiting = new Map(), events = [], problems = [];
socket.onmessage = (message) => {
  const data = JSON.parse(message.data);
  if (data.id && waiting.has(data.id)) { waiting.get(data.id)(data); waiting.delete(data.id); return; }
  if (data.method === "Runtime.exceptionThrown") problems.push("exception: " + (data.params.exceptionDetails.exception?.description || data.params.exceptionDetails.text));
  if (data.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(data.params.type))
    problems.push(data.params.type + ": " + data.params.args.map((arg) => arg.value ?? arg.description ?? "").join(" ").slice(0, 300));
  if (data.method === "Log.entryAdded" && data.params.entry.level === "error") problems.push("log: " + data.params.entry.text + " " + (data.params.entry.url || ""));
  events.push(data.method);
};
const send = (method, params = {}) => new Promise((resolve) => { const id = nextId++; waiting.set(id, resolve); socket.send(JSON.stringify({ id, method, params })); });

await send("Page.enable");
await send("Runtime.enable");
await send("Log.enable");
const results = [];
for (const step of plan) {
  if (step.size) await send("Emulation.setDeviceMetricsOverride", { width: step.size[0], height: step.size[1], deviceScaleFactor: step.size[2] || 1, mobile: false });
  if (step.go) {
    await send("Page.navigate", { url: step.go });
    for (let waited = 0; waited < 60000; waited += 150) {
      await sleep(150);
      const state = await send("Runtime.evaluate", { expression: "location.href + ' ' + document.readyState", returnByValue: true });
      const value = String(state.result?.result?.value || "");
      if (value.startsWith(step.go.split("?")[0]) && value.endsWith("complete")) break;
    }
  }
  if (step.cdp) {
    const answer = await send(step.cdp, step.params || {});
    if (answer.error) results.push({ cdp: step.cdp, error: answer.error.message });
  }
  if (step.wait) await sleep(step.wait);
  if (step.eval) {
    const answer = await send("Runtime.evaluate", { expression: step.eval, returnByValue: true, awaitPromise: true });
    results.push({ eval: step.eval.slice(0, 80), value: answer.result?.result?.value, error: answer.result?.exceptionDetails?.exception?.description });
  }
  if (step.shot) {
    const picture = await send("Page.captureScreenshot", { format: "png" });
    fs.writeFileSync(step.shot, Buffer.from(picture.result.data, "base64"));
    results.push({ shot: step.shot });
  }
}
console.log(JSON.stringify({ results, problems }, null, 1));
socket.close();
process.exit(0);
