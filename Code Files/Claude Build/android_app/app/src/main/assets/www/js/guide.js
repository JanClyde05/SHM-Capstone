// The guide: how to use the app and the device, told in pictures. Each step is one drawing, a two- or three-word
// title and one short line. The drawings are plain SVG so they stay sharp on any screen and cost nothing to load.

const frame = (inner) => `<svg viewBox="0 0 320 180" role="img" aria-hidden="true">${inner}</svg>`;

/** A through truss in elevation from (x, y) with the given length and height. */
function truss(x, y, length, height, panels = 6, klass = "g-go") {
  const p = length / panels;
  let d = `M${x},${y} H${x + length} M${x},${y} L${x + p},${y - height * 0.72}`;
  const top = (i) => y - height * (0.72 + 0.28 * (1 - Math.pow((i - panels / 2) / (panels / 2 - 1), 2)));
  for (let i = 1; i < panels - 1; i++) d += ` L${x + (i + 1) * p},${top(i + 1)}`;
  d += ` L${x + length},${y}`;
  for (let i = 1; i < panels; i++) d += ` M${x + i * p},${y} V${top(i)}`;
  for (let i = 1; i < panels / 2; i++) d += ` M${x + i * p},${top(i)} L${x + (i + 1) * p},${y}`;
  for (let i = panels / 2 + 1; i < panels; i++) d += ` M${x + i * p},${top(i)} L${x + (i - 1) * p},${y}`;
  return `<path class="${klass}" d="${d}"/>`;
}
const pier = (x, y, depth = 34) => `<path class="g-line" d="M${x - 5},${y} h10 v${depth} h-10 z M${x - 9},${y + depth} h18"/>`;
const water = (y) => `<path class="g-dim" d="M10,${y} q12,-6 24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0"/>`;
const node = (x, y, scale = 1, klass = "g-hot") => `<g transform="translate(${x},${y}) scale(${scale})"><rect class="${klass}" x="-22" y="-13" width="44" height="26" rx="5"/>` +
  `<circle class="${klass}" cx="0" cy="5" r="2.4"/><circle class="${klass}" cx="-11" cy="-4" r="2.4"/><circle class="${klass}" cx="11" cy="-4" r="2.4"/></g>`;
const phone = (x, y, inner = "") => `<g transform="translate(${x},${y})"><rect class="g-line" x="-22" y="-42" width="44" height="84" rx="7"/><path class="g-dim" d="M-7,-36 h14"/>${inner}</g>`;
const tick = (x, y, s = 1) => `<path class="g-go g-bold" d="M${x - 7 * s},${y} l${5 * s},${6 * s} l${10 * s},-${12 * s}"/>`;
const cross = (x, y, s = 1) => `<path class="g-no g-bold" d="M${x - 7 * s},${y - 7 * s} l${14 * s},${14 * s} M${x + 7 * s},${y - 7 * s} l-${14 * s},${14 * s}"/>`;
const waves = (x, y, flip = 1) => [9, 17, 25].map((r) => `<path class="g-line" d="M${x + flip * r * 0.7},${y - r * 0.7} a${r},${r} 0 0 ${flip > 0 ? 1 : 0} 0,${r * 1.4}"/>`).join("");
const label = (x, y, text, klass = "g-text") => `<text class="${klass}" x="${x}" y="${y}" text-anchor="middle">${text}</text>`;
const arrow = (x1, y1, x2, y2, klass = "g-hot") => {
  const angle = Math.atan2(y2 - y1, x2 - x1), a = 0.45, size = 8;
  return `<path class="${klass}" d="M${x1},${y1} L${x2},${y2} M${x2},${y2} l${-size * Math.cos(angle - a)},${-size * Math.sin(angle - a)} M${x2},${y2} l${-size * Math.cos(angle + a)},${-size * Math.sin(angle + a)}"/>`;
};
const finger = (x, y) => `<g transform="translate(${x},${y})"><path class="g-line" d="M-6,24 v-26 a6,6 0 0 1 12,0 v26"/><circle class="g-hot" cx="0" cy="-4" r="11"/></g>`;

const APP = [
  { title: "Pin the bridge", line: "Internet once. Buntun Bridge is built in.",
    svg: frame(`${water(132)}${truss(40, 112, 110, 34)}${truss(150, 112, 110, 34)}${pier(150, 112)}
      <path class="g-hot g-bold" d="M150,22 a17,17 0 0 1 17,17 c0,13 -17,31 -17,31 c0,0 -17,-18 -17,-31 a17,17 0 0 1 17,-17 z"/><circle class="g-hot" cx="150" cy="39" r="6"/>
      <path class="g-line" d="M252,40 a12,12 0 0 1 22,-6 a10,10 0 0 1 14,11 a9,9 0 0 1 -4,17 h-30 a11,11 0 0 1 -2,-22 z"/>${label(268, 58, "1×")}`) },
  { title: "Clone the area", line: "Pick how wide. Real sizes, in metres.",
    svg: frame(`<path class="g-dim g-fill" d="M118,0 L176,0 L228,180 L150,180 Z"/><path class="g-go g-bold" d="M70,104 L250,76"/>
      <circle class="g-hot g-dash" cx="160" cy="90" r="78"/>${arrow(160, 90, 231, 58)}${label(204, 62, "R")}
      ${[[52, 48], [72, 62], [48, 124], [78, 138], [246, 110], [262, 128], [240, 40], [270, 54]].map(([x, y]) => `<rect class="g-line" x="${x}" y="${y}" width="13" height="10"/>`).join("")}
      <path class="g-line" d="M30,112 L70,104 M250,76 L300,68"/>`) },
  { title: "Turn · move · zoom", line: "One finger turns. Two fingers move and pinch.",
    svg: frame(`${finger(58, 96)}<path class="g-line" d="M22,70 a40,26 0 0 1 72,-8"/>${arrow(90, 58, 96, 66, "g-line")}
      ${finger(146, 96)}${finger(174, 96)}${arrow(134, 46, 186, 46)}${arrow(186, 54, 134, 54)}
      ${finger(246, 100)}${finger(290, 76)}${arrow(256, 86, 248, 94)}${arrow(280, 84, 288, 76)}
      ${label(58, 164, "turn")}${label(160, 164, "move")}${label(268, 164, "zoom")}<path class="g-dim" d="M108,30 v130 M212,30 v130"/>`) },
  { title: "Tap the deck", line: "Mid-span of one span. Never over a pier.",
    svg: frame(`${water(142)}${truss(20, 110, 140, 40, 8)}${truss(160, 110, 140, 40, 8)}${pier(160, 110)}
      <circle class="g-hot g-bold" cx="90" cy="104" r="9"/><path class="g-hot" d="M90,95 v-58"/>${tick(90, 30, 1.2)}
      <circle class="g-no" cx="160" cy="104" r="9"/>${cross(160, 30, 1.1)}<path class="g-no g-dash" d="M160,95 v-52"/>`) },
  { title: "Link the node", line: "Join Wi-Fi SHM-xxxxxx. No node? The app simulates one.",
    svg: frame(`${phone(84, 90, `<path class="g-go" d="M-12,10 l6,-14 l6,20 l6,-26 l6,20"/>`)}${waves(116, 90)}${waves(204, 90, -1)}${node(238, 90, 1.25)}
      ${label(160, 34, "SHM-xxxxxx")}${label(238, 138, "192.168.4.1")}<rect class="g-dim g-dash" x="50" y="148" width="68" height="22" rx="11"/>${label(84, 163, "or SIM")}`) },
  { title: "Pre-check", line: "Ten seconds. All three sensors must answer.",
    svg: frame(`${node(160, 78, 2.6, "g-line")}${tick(160, 60, 0.9)}${tick(131, 37, 0.9)}${tick(189, 37, 0.9)}
      <circle class="g-hot" cx="60" cy="140" r="20"/><path class="g-hot g-bold" d="M60,120 a20,20 0 0 1 17,30"/>${label(60, 145, "10 s")}
      <path class="g-go" d="M110,140 h30 l8,-16 l10,32 l10,-28 l8,12 h100"/>`) },
  { title: "Record 10:00", line: "Ten one-minute windows. Leave the node alone.",
    svg: frame(`<circle class="g-dim" cx="110" cy="88" r="54"/><path class="g-hot g-bold" d="M110,34 a54,54 0 1 1 -51,36"/>${label(110, 96, "10:00", "g-text g-big")}
      ${Array.from({ length: 10 }, (_, k) => `<rect class="${k < 7 ? "g-go g-fill" : "g-dim"}" x="${192 + (k % 5) * 22}" y="${62 + Math.floor(k / 5) * 26}" width="16" height="16" rx="3"/>`).join("")}
      ${label(246, 134, "10 × 60 s")}`) },
  { title: "Count vehicles", line: "Tap + for every vehicle, or say “add one”.",
    svg: frame(`<path class="g-go" d="M10,108 H310"/><path class="g-line" d="M40,106 v-30 h46 v30 M86,90 h20 l10,10 v6 M54,106 a7,7 0 1 0 0.1,0 M100,106 a7,7 0 1 0 0.1,0"/>
      <path class="g-line" d="M150,106 v-10 l8,-12 h24 l8,12 v10 M160,106 a6,6 0 1 0 0.1,0 M182,106 a6,6 0 1 0 0.1,0"/>${arrow(124, 62, 96, 62, "g-dim")}
      <circle class="g-hot g-bold" cx="258" cy="76" r="34"/><path class="g-hot g-bold" d="M258,58 v36 M240,76 h36"/>${label(258, 142, "42", "g-text g-big")}`) },
  { title: "Save and read", line: "Records keep every session by bridge and station.",
    svg: frame(`<rect class="g-line" x="24" y="22" width="272" height="40" rx="8"/><rect class="g-line" x="24" y="70" width="272" height="40" rx="8"/><rect class="g-dim" x="24" y="118" width="272" height="40" rx="8"/>
      ${[42, 90].map((y) => `<path class="g-dim" d="M150,${y} h130"/><rect class="g-go g-fill" x="196" y="${y - 6}" width="44" height="12" rx="3"/><path class="g-text-line" d="M${y === 42 ? 221 : 232},${y - 10} v20"/>`).join("")}
      ${label(70, 47, "2.417 Hz")}${label(70, 95, "2.433 Hz")}<circle class="g-hot g-fill" cx="262" cy="90" r="4"/>`) },
  { title: "Say “Hey VIBE”", line: "It opens screens, runs a session, explains results.",
    svg: frame(`<circle class="g-go g-bold" cx="96" cy="92" r="38"/><circle class="g-line" cx="96" cy="92" r="50"/><path class="g-go g-bold" d="M78,92 v-10 M87,92 v-22 M96,92 v-30 M105,92 v-18 M114,92 v-8 M78,92 v10 M87,92 v22 M96,92 v30 M105,92 v18 M114,92 v8"/>
      <path class="g-hot" d="M170,48 h112 a12,12 0 0 1 12,12 v44 a12,12 0 0 1 -12,12 h-70 l-22,20 v-20 h-20 a12,12 0 0 1 -12,-12 v-44 a12,12 0 0 1 12,-12 z"/>
      ${label(226, 78, "“Hey VIBE,")}${label(226, 98, "run a session”")}`) },
];

const DEVICE = [
  { title: "Power", line: "USB-C from a power bank. PWR lights up.",
    svg: frame(`<rect class="g-line" x="26" y="58" width="76" height="64" rx="10"/><path class="g-go g-bold" d="M50,98 l14,-22 v14 h12 l-14,22 v-14 z"/>
      <path class="g-hot" d="M102,90 h64"/><rect class="g-hot" x="166" y="83" width="18" height="14" rx="3"/>${node(238, 90, 1.7, "g-line")}<circle class="g-go g-fill" cx="274" cy="66" r="5"/>${label(274, 54, "PWR")}`) },
  { title: "Mount it stiff", line: "Flat on the deck, screwed or clamped. No padding.",
    svg: frame(`<path class="g-line" d="M14,112 H150"/>${node(82, 98, 1.25)}<path class="g-line" d="M60,112 v10 M104,112 v10"/>${tick(82, 54, 1.2)}
      <path class="g-line" d="M170,112 H306"/><path class="g-no" d="M206,112 q8,-14 16,0 t16,0 t16,0 t16,0"/>${node(238, 88, 1.25, "g-dim")}${cross(238, 44, 1.1)}
      ${label(82, 150, "rigid")}${label(238, 150, "soft or loose")}`) },
  { title: "Point X along the span", line: "The lid shows X, Y and Z. Z is up.",
    svg: frame(`<path class="g-go" d="M14,150 L306,150 M14,40 L306,40"/><path class="g-dim g-dash" d="M14,95 H306"/>${node(160, 95, 1.8, "g-line")}
      ${arrow(204, 95, 278, 95)}${label(292, 100, "X")}${arrow(160, 68, 160, 20)}${label(174, 28, "Y")}<circle class="g-hot" cx="118" cy="128" r="9"/><circle class="g-hot g-fill" cx="118" cy="128" r="2.5"/>${label(98, 133, "Z")}
      ${label(250, 172, "along the span →")}`) },
  { title: "Three lights", line: "PWR on · STATUS on = sensors ready · ACT blinks = sampling.",
    svg: frame(`${[["PWR", 70, "g-go g-fill"], ["STATUS", 160, "g-go g-fill"], ["ACT", 250, "g-hot g-fill g-blink"]].map(([name, x, klass]) =>
      `<circle class="g-line" cx="${x}" cy="76" r="26"/><circle class="${klass}" cx="${x}" cy="76" r="13"/>${label(x, 128, name)}`).join("")}
      ${label(70, 148, "power")}${label(160, 148, "ready")}${label(250, 148, "sampling")}`) },
  { title: "Hands off", line: "Do not touch or stand beside it for ten minutes.",
    svg: frame(`${node(160, 96, 1.5)}<circle class="g-no g-dash" cx="160" cy="96" r="66"/>
      <path class="g-line" d="M40,60 a10,10 0 1 0 0.1,0 M40,80 v40 M40,90 l-16,18 M40,90 l16,18 M40,120 l-12,34 M40,120 l12,34"/>${arrow(66, 100, 88, 100, "g-no")}
      ${label(270, 100, "10:00", "g-text g-big")}`) },
  { title: "Afterwards", line: "Download raw, windows and summary from 192.168.4.1.",
    svg: frame(`${node(70, 90, 1.5, "g-line")}${arrow(116, 90, 176, 90)}<path class="g-go" d="M190,62 h34 l10,12 h56 v58 h-100 z"/>
      ${label(240, 92, "raw")}${label(240, 108, "windows")}${label(240, 124, "summary")}`) },
];

export const GUIDE = { app: APP, device: DEVICE };

export function guideHtml(steps) {
  return steps.map((step, k) => `<article class="step"><div class="art">${step.svg}<span class="n">${k + 1}</span></div><h3>${step.title}</h3><p>${step.line}</p></article>`).join("");
}
