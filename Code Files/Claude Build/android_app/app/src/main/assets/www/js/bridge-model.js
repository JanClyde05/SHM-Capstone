// The bridge itself, member by member, in "path space": s = metres along the centre line from its first point,
// t = metres to the right of the centre line, y = metres above the road surface. twin.js lays the members along the
// real centre line from the map. What the map says is used as it stands (length, width, structure type, lanes).
// What it does not say (how many spans, how deep the trusses are, how high the deck stands) is ESTIMATED from the
// usual proportions of such bridges, unless a site profile below gives a published figure. Every estimate is listed
// in spec.notes so the app can show it. This is a drawing to place the device on, not an as-built model.

export const MEMBER = { DECK: 0, CHORD: 1, WEB: 2, BRACE: 3, FLOOR: 4, RAIL: 5, PIER: 6, CABLE: 7, MARK: 8 };

/** Published facts about particular bridges, keyed by OpenStreetMap id. Each carries its sources. */
export const SITE_PROFILES = {
  "way/1013418602": {
    name: "Buntun Bridge",
    structure: "truss", form: "parker", spanCount: 14, clearanceM: 12, material: "steel",
    facts: [
      "14 steel through-truss spans of 240 ft (73 m) each, with a 15 m I-beam approach span; deck 9.60 m wide; two lanes; opened 1 June 1969.",
      "The truss outline (polygonal top chord, verticals, diagonals falling toward mid-span) follows a 2024 photograph; member sizes and the panel count are estimates.",
      "Deck height above the river bed is an estimate from the same photograph, not a surveyed level.",
    ],
    sources: [
      "Wikipedia, 'Buntun Bridge' (en.wikipedia.org/wiki/Buntun_Bridge)",
      "OpenStreetMap way 1013418602, tagged from the DPWH Road and Bridge Inventory (ref B01926LZ): length 1103 m, width 9.6 m, steel truss",
      "Wikimedia Commons, 'Buntun Bridge (Tuguegarao, Cagayan; 04-28-2024).jpg'",
    ],
  },
};

const clamp = (value, lo, hi) => Math.min(hi, Math.max(lo, value));

const FAMILY = [
  [/truss|cantilever/, "truss"],
  [/cable.?stayed/, "cable-stayed"],
  [/suspension/, "suspension"],
  [/arch|humpback/, "arch"],
];

/** Turns a described bridge (osm.js) and the user's own corrections into the numbers the drawing needs. */
export function bridgeSpec(bridge, overrides = {}) {
  const profile = SITE_PROFILES[bridge.id] || null;
  const notes = [];
  const lengthM = Math.max(6, bridge.lengthM || 30);
  const widthM = clamp(bridge.widthM || 8, 1.5, 60);
  let structure = "beam";
  const tagged = String(overrides.structure || (profile && profile.structure) || bridge.structure || "").toLowerCase();
  for (const [pattern, family] of FAMILY) if (pattern.test(tagged)) structure = family;
  if (!tagged) notes.push("Structure type is not mapped: drawn as a girder bridge.");
  const footOnly = /^(footway|path|steps|pedestrian|cycleway)$/.test(bridge.carries || "");

  let spanCount = overrides.spanCount || (profile && profile.spanCount) || 0;
  if (!spanCount) {
    const typical = structure === "truss" ? 68 : structure === "arch" ? 90 : structure === "beam" ? (footOnly ? 18 : 30) : lengthM;
    spanCount = structure === "suspension" || structure === "cable-stayed" ? (lengthM > 160 ? 3 : 1) : Math.max(1, Math.round(lengthM / typical));
    notes.push(`Span arrangement is not mapped: ${spanCount} span${spanCount > 1 ? "s" : ""} assumed from the length.`);
  }
  let spans;
  if ((structure === "suspension" || structure === "cable-stayed") && spanCount === 3) spans = [0.22, 0.56, 0.22].map((share) => share * lengthM);
  else spans = Array.from({ length: spanCount }, () => lengthM / spanCount);

  const clearanceM = overrides.clearanceM || (profile && profile.clearanceM) || clamp(4 + lengthM * 0.035, 4.5, 16);
  if (!overrides.clearanceM && !(profile && profile.clearanceM)) notes.push(`Height above the ground or water is not mapped: ${clearanceM.toFixed(0)} m assumed.`);

  const kerb = footOnly ? 0 : 0.25;
  let sidewalkM = footOnly ? 0 : widthM >= 9 ? 1.1 : widthM >= 7.5 ? 0.6 : 0;
  let carriagewayM = footOnly ? widthM - 0.3 : widthM - 2 * sidewalkM - 2 * kerb;
  if (carriagewayM < 3 && !footOnly) {
    sidewalkM = 0;
    carriagewayM = Math.max(2.4, widthM - 2 * kerb);
  }
  const longest = Math.max(...spans);
  const form = overrides.form || (profile && profile.form) || (longest > 55 ? "parker" : "warren");
  const trussHeightMid = clamp(longest / 7, 5.6, 13);
  return {
    id: bridge.id, name: bridge.name, lengthM, widthM, structure, form, spans, clearanceM, carriagewayM, sidewalkM, kerb, footOnly,
    trussHeightMid, trussHeightEnd: form === "parker" ? trussHeightMid * 0.68 : trussHeightMid,
    material: bridge.material || (profile && profile.material) || "",
    widthSource: bridge.widthSource || "", profile, notes,
    spanSource: overrides.spanCount ? "set by you" : profile && profile.spanCount ? "published" : "estimated",
  };
}

class Members {
  constructor() {
    this.data = [];          // s1, t1, y1, s2, t2, y2, across, tall, kind  (nine numbers per member)
    this.nodes = [];         // s, t, y of joints that are drawn as points of light
  }
  add(kind, s1, t1, y1, s2, t2, y2, across, tall) {
    this.data.push(s1, t1, y1, s2, t2, y2, across, tall, kind);
  }
  /** A slab-like piece from s1 to s2: centred at t, top at yTop. */
  slab(kind, s1, s2, t, yTop, across, thick) {
    this.add(kind, s1, t, yTop - thick / 2, s2, t, yTop - thick / 2, across, thick);
  }
  /** An upright piece at s: from yBottom to yTop. `along` is its size in the direction of travel. */
  post(kind, s, t, yBottom, yTop, across, along) {
    this.add(kind, s, t, yBottom, s, t, yTop, across, along);
  }
}

function railing(m, s0, s1, spec, t, pieces) {
  const step = (s1 - s0) / pieces;
  for (let k = 0; k < pieces; k++) {
    const a = s0 + k * step, b = a + step;
    for (const y of [0.62, 1.08]) m.add(MEMBER.RAIL, a, t, y, b, t, y, 0.07, 0.07);
    const posts = Math.max(1, Math.round(step / 2.4));
    for (let p = 0; p < posts; p++) m.post(MEMBER.RAIL, a + (p * step) / posts, t, 0.05, 1.1, 0.09, 0.09);
  }
  m.post(MEMBER.RAIL, s1, t, 0.05, 1.1, 0.09, 0.09);
}

function deckPieces(m, s0, s1, spec, pieces, slabWidth, edgeT) {
  const step = (s1 - s0) / pieces;
  for (let k = 0; k < pieces; k++) {
    const a = s0 + k * step, b = a + step;
    m.slab(MEMBER.DECK, a, b, 0, 0, slabWidth, 0.24);
    if (!spec.footOnly) {
      m.slab(MEMBER.MARK, a + step * 0.2, b - step * 0.2, 0, 0.012, 0.14, 0.02);
      for (const side of [-1, 1]) {
        m.slab(MEMBER.MARK, a, b, side * (spec.carriagewayM / 2 - 0.25), 0.012, 0.1, 0.02);
        if (spec.kerb) m.slab(MEMBER.DECK, a, b, side * (spec.carriagewayM / 2 + spec.kerb / 2), 0.22, spec.kerb, 0.22);
      }
    }
  }
  railing(m, s0, s1, spec, -edgeT, pieces);
  railing(m, s0, s1, spec, edgeT, pieces);
}

function wallPier(m, s, spec, capTop, across, thick) {
  const floor = -spec.clearanceM;
  m.post(MEMBER.PIER, s, 0, capTop - 1.1, capTop, across + 1.4, thick + 0.7);                // cap
  m.post(MEMBER.PIER, s, 0, floor + 1.0, capTop - 1.1, across, thick);                        // shaft
  m.post(MEMBER.PIER, s, 0, floor - 0.6, floor + 1.0, across + 2.2, thick + 2.6);             // footing
}

function columnPier(m, s, spec, capTop, across) {
  const floor = -spec.clearanceM;
  m.post(MEMBER.PIER, s, 0, capTop - 1.2, capTop, across, 1.5);
  const columns = across > 9 ? 3 : across > 4 ? 2 : 1;
  for (let k = 0; k < columns; k++) {
    const t = columns === 1 ? 0 : -across / 2 + 0.9 + (k * (across - 1.8)) / (columns - 1);
    m.post(MEMBER.PIER, s, t, floor + 0.8, capTop - 1.2, 1.15, 1.15);
  }
  m.post(MEMBER.PIER, s, 0, floor - 0.5, floor + 0.8, across + 1.4, 4);
}

function abutment(m, s, spec, capTop, across, outward) {
  m.post(MEMBER.PIER, s + outward * 0.9, 0, capTop - 3.2, capTop, across + 1, 1.8);
  m.post(MEMBER.PIER, s + outward * 2.2, 0, capTop - 1.2, 0.0, across + 1, 0.5);              // back wall up to the road
  for (const side of [-1, 1]) m.add(MEMBER.PIER, s + outward * 1.8, side * (across / 2 + 0.7), capTop - 1.4, s + outward * 6.5, side * (across / 2 + 2.2), capTop - 1.4, 0.45, 3.4);
}

// ---------------------------------------------------------------- through truss
function trussSpan(m, s0, s1, spec) {
  const L = s1 - s0;
  const n = Math.max(6, 2 * Math.round(L / 14.6));                      // panels, an even number
  const p = L / n;
  const zT = spec.carriagewayM / 2 + spec.kerb + 0.3;                   // truss planes
  const yB = -0.55;                                                     // bottom chord axis
  const half = n / 2;
  const height = (i) => {
    if (spec.form !== "parker" || half < 2) return spec.trussHeightMid;
    const u = (i - half) / (half - 1);
    return spec.trussHeightEnd + (spec.trussHeightMid - spec.trussHeightEnd) * (1 - u * u);
  };
  const x = (i) => s0 + i * p;
  for (const side of [-1, 1]) {
    const t = side * zT;
    for (let i = 0; i < n; i++) m.add(MEMBER.CHORD, x(i), t, yB, x(i + 1), t, yB, 0.42, 0.5);
    for (let i = 1; i < n - 1; i++) m.add(MEMBER.CHORD, x(i), t, height(i), x(i + 1), t, height(i + 1), 0.42, 0.48);
    m.add(MEMBER.CHORD, x(0), t, yB, x(1), t, height(1), 0.42, 0.52);
    m.add(MEMBER.CHORD, x(n), t, yB, x(n - 1), t, height(n - 1), 0.42, 0.52);
    for (let i = 1; i < n; i++) {
      m.add(MEMBER.WEB, x(i), t, yB, x(i), t, height(i), 0.3, 0.3);
      m.nodes.push(x(i), t, height(i), x(i), t, yB);
    }
    m.nodes.push(x(0), t, yB, x(n), t, yB);
    if (spec.form === "warren") {
      for (let i = 1; i < n - 1; i++) {
        if (i % 2) m.add(MEMBER.WEB, x(i), t, height(i), x(i + 1), t, yB, 0.26, 0.3);
        else m.add(MEMBER.WEB, x(i), t, yB, x(i + 1), t, height(i + 1), 0.26, 0.3);
      }
    } else {
      for (let i = 1; i < half; i++) m.add(MEMBER.WEB, x(i), t, height(i), x(i + 1), t, yB, 0.26, 0.3);
      for (let i = half + 1; i < n; i++) m.add(MEMBER.WEB, x(i), t, height(i), x(i - 1), t, yB, 0.26, 0.3);
    }
  }
  // top lateral system and sway frames
  for (let i = 1; i < n; i++) {
    m.add(MEMBER.BRACE, x(i), -zT, height(i), x(i), zT, height(i), 0.26, 0.3);
    if (height(i) > 6.6) m.add(MEMBER.BRACE, x(i), -zT, height(i) - 1.5, x(i), zT, height(i) - 1.5, 0.16, 0.2);
  }
  for (let i = 1; i < n - 1; i++) {
    m.add(MEMBER.BRACE, x(i), -zT, height(i), x(i + 1), zT, height(i + 1), 0.14, 0.14);
    m.add(MEMBER.BRACE, x(i), zT, height(i), x(i + 1), -zT, height(i + 1), 0.14, 0.14);
  }
  // portal bracing on the inclined end posts
  for (const [from, to] of [[0, 1], [n, n - 1]]) {
    const f = 0.72, xs = x(from) + (x(to) - x(from)) * f, ys = yB + (height(to) - yB) * f;
    m.add(MEMBER.BRACE, xs, -zT, ys, xs, zT, ys, 0.22, 0.3);
  }
  // floor system
  for (let i = 0; i <= n; i++) m.add(MEMBER.FLOOR, x(i), -zT, -0.75, x(i), zT, -0.75, 0.3, 0.72);
  for (let i = 0; i < n; i++)
    for (const t of [-0.34, -0.12, 0.12, 0.34]) m.add(MEMBER.FLOOR, x(i), t * spec.carriagewayM, -0.47, x(i + 1), t * spec.carriagewayM, -0.47, 0.2, 0.42);
  // roadway between the trusses, walkways outside them
  for (let i = 0; i < n; i++) {
    m.slab(MEMBER.DECK, x(i), x(i + 1), 0, 0, spec.carriagewayM + 2 * spec.kerb, 0.24);
    m.slab(MEMBER.MARK, x(i) + p * 0.2, x(i + 1) - p * 0.2, 0, 0.012, 0.14, 0.02);
    for (const side of [-1, 1]) {
      m.slab(MEMBER.MARK, x(i), x(i + 1), side * (spec.carriagewayM / 2 - 0.25), 0.012, 0.1, 0.02);
      if (spec.kerb) m.slab(MEMBER.DECK, x(i), x(i + 1), side * (spec.carriagewayM / 2 + spec.kerb / 2), 0.2, spec.kerb, 0.2);
    }
  }
  const outer = spec.widthM / 2;
  const walk = outer - zT - 0.32;
  if (walk >= 0.45) {
    for (let i = 0; i < n; i++)
      for (const side of [-1, 1]) m.slab(MEMBER.DECK, x(i), x(i + 1), side * (zT + 0.32 + walk / 2), 0.02, walk, 0.14);
    for (let i = 0; i <= n; i++)
      for (const side of [-1, 1]) m.add(MEMBER.FLOOR, x(i), side * zT, -0.3, x(i), side * outer, -0.14, 0.16, 0.26);
    railing(m, s0, s1, spec, -(outer - 0.06), n);
    railing(m, s0, s1, spec, outer - 0.06, n);
  }
  // bearings
  for (const s of [s0 + 0.35, s1 - 0.35])
    for (const side of [-1, 1]) m.post(MEMBER.FLOOR, s, side * zT, -1.45, -0.8, 0.7, 0.6);
  return { zT, capTop: -1.45, pierAcross: 2 * zT + 0.9 };
}

// ---------------------------------------------------------------- girders
function girderSpan(m, s0, s1, spec) {
  const L = s1 - s0;
  const pieces = Math.max(1, Math.round(L / 9));
  const depth = clamp(L / 18, spec.footOnly ? 0.5 : 0.8, 2.6);
  const lines = spec.footOnly ? 2 : Math.max(3, Math.round(spec.widthM / 2.3));
  const reach = spec.widthM / 2 - (spec.footOnly ? 0.25 : 0.9);
  const step = L / pieces;
  for (let k = 0; k < pieces; k++)
    for (let g = 0; g < lines; g++) {
      const t = lines === 1 ? 0 : -reach + (2 * reach * g) / (lines - 1);
      m.add(MEMBER.CHORD, s0 + k * step, t, -0.24 - depth / 2, s0 + (k + 1) * step, t, -0.24 - depth / 2, spec.footOnly ? 0.3 : 0.55, depth);
    }
  const frames = Math.max(2, Math.round(L / 10) + 1);
  for (let k = 0; k < frames; k++) m.add(MEMBER.FLOOR, s0 + 0.3 + ((L - 0.6) * k) / (frames - 1), -reach, -0.24 - depth * 0.5, s0 + 0.3 + ((L - 0.6) * k) / (frames - 1), reach, -0.24 - depth * 0.5, 0.25, depth * 0.7);
  deckPieces(m, s0, s1, spec, pieces, spec.widthM, spec.widthM / 2 - 0.08);
  for (const s of [s0 + 0.4, s1 - 0.4])
    for (let g = 0; g < lines; g++) m.post(MEMBER.FLOOR, s, lines === 1 ? 0 : -reach + (2 * reach * g) / (lines - 1), -0.24 - depth - 0.25, -0.24 - depth, 0.6, 0.5);
  return { capTop: -0.24 - depth - 0.25, pierAcross: Math.max(2.4, spec.widthM - 1.2) };
}

// ---------------------------------------------------------------- arches
function archSpan(m, s0, s1, spec) {
  const L = s1 - s0;
  const through = L > 60;
  const pieces = Math.max(8, 2 * Math.round(L / 9));
  const step = L / pieces;
  const zT = spec.widthM / 2 - (through ? 0.5 : 1.2);
  const rise = through ? clamp(L / 5.5, 8, 60) : Math.min(spec.clearanceM - 1.5, L / 4.5);
  const yDeckLine = through ? -0.6 : -1.1;
  const shape = (i) => {
    const u = (i / pieces) * 2 - 1;
    return through ? yDeckLine + rise * (1 - u * u) : yDeckLine - rise * u * u;
  };
  for (const side of [-1, 1]) {
    for (let i = 0; i < pieces; i++) m.add(MEMBER.CHORD, s0 + i * step, side * zT, shape(i), s0 + (i + 1) * step, side * zT, shape(i + 1), 0.7, clamp(L / 60, 0.6, 2));
    for (let i = 1; i < pieces; i++) {
      const y = shape(i);
      if (Math.abs(y - yDeckLine) < 0.4) continue;
      m.add(through ? MEMBER.CABLE : MEMBER.WEB, s0 + i * step, side * zT, Math.min(y, yDeckLine), s0 + i * step, side * zT, Math.max(y, yDeckLine), through ? 0.12 : 0.35, through ? 0.12 : 0.35);
      m.nodes.push(s0 + i * step, side * zT, y);
    }
    m.add(MEMBER.CHORD, s0, side * zT, yDeckLine, s1, side * zT, yDeckLine, 0.6, through ? 1.2 : 0.7);
  }
  for (let i = 0; i <= pieces; i++) {
    m.add(MEMBER.FLOOR, s0 + i * step, -zT, -0.6, s0 + i * step, zT, -0.6, 0.25, 0.6);
    if (through && shape(i) > 6.5) m.add(MEMBER.BRACE, s0 + i * step, -zT, shape(i), s0 + i * step, zT, shape(i), 0.3, 0.35);
  }
  deckPieces(m, s0, s1, spec, pieces, spec.widthM, spec.widthM / 2 - 0.08);
  return { capTop: through ? -1.3 : -1.1 - rise - 0.3, pierAcross: spec.widthM };
}

// ---------------------------------------------------------------- cables
function cableBridge(m, spec, stayed) {
  const L = spec.lengthM;
  const towers = spec.spans.length === 3 ? [spec.spans[0], spec.spans[0] + spec.spans[1]] : [L / 2];
  const main = spec.spans.length === 3 ? spec.spans[1] : L / 2;
  const zT = spec.widthM / 2 - 0.4;
  const top = clamp(main / (stayed ? 4.5 : 8.5), 8, 120);
  const pieces = Math.max(6, Math.round(L / 9));
  const step = L / pieces;
  for (let k = 0; k < pieces; k++) m.add(MEMBER.CHORD, k * step, 0, -1.2, (k + 1) * step, 0, -1.2, spec.widthM * 0.72, 1.9);
  deckPieces(m, 0, L, spec, pieces, spec.widthM, spec.widthM / 2 - 0.08);
  for (const s of towers) {
    for (const side of [-1, 1]) {
      m.post(MEMBER.PIER, s, side * zT, -spec.clearanceM, top, 1.6, 2.4);
      m.nodes.push(s, side * zT, top);
    }
    m.add(MEMBER.PIER, s, -zT, top - 1.2, s, zT, top - 1.2, 1.4, 1.6);
    m.add(MEMBER.PIER, s, -zT, -2.2, s, zT, -2.2, 1.6, 1.8);
    m.post(MEMBER.PIER, s, 0, -spec.clearanceM - 0.6, -spec.clearanceM + 1.2, 2 * zT + 4, 6);
  }
  const hangerStep = clamp(L / 60, 6, 14);
  for (const side of [-1, 1]) {
    const t = side * zT;
    if (stayed) {
      for (const s of towers) {
        const reach = Math.min(main / (towers.length === 2 ? 2 : 1), s, L - s, main) * 0.94;
        const stays = Math.max(3, Math.round(reach / hangerStep));
        for (let k = 1; k <= stays; k++)
          for (const way of [-1, 1]) m.add(MEMBER.CABLE, s, t, top - 0.6 - (stays - k) * (top * 0.45 / stays), s + (way * reach * k) / stays, t, 0.1, 0.14, 0.14);
      }
    } else {
      const sag = (s) => {                               // height of the main cable above the road
        const first = towers[0], last = towers[towers.length - 1];
        if (s < first) return top * (s / first);
        if (s > last) return top * ((L - s) / (L - last));
        if (towers.length === 1) return top;
        const u = ((s - first) / (last - first)) * 2 - 1;
        return 2.2 + (top - 2.2) * u * u;
      };
      const cuts = Math.max(24, Math.round(L / 6));
      for (let k = 0; k < cuts; k++) m.add(MEMBER.CABLE, (L * k) / cuts, t, sag((L * k) / cuts), (L * (k + 1)) / cuts, t, sag((L * (k + 1)) / cuts), 0.34, 0.34);
      for (let s = hangerStep; s < L - 1; s += hangerStep) if (sag(s) > 1.4) m.add(MEMBER.CABLE, s, t, 0.1, s, t, sag(s), 0.08, 0.08);
    }
  }
}

/**
 * Builds the whole bridge. Returns {members (Float32Array, nine numbers each), nodes (Float32Array of s,t,y),
 * spans [{s0, s1}], piers [s...], count, spec}.
 */
export function buildBridge(spec) {
  const m = new Members();
  const spans = [];
  let at = 0;
  for (const length of spec.spans) {
    spans.push({ s0: at, s1: at + length });
    at += length;
  }
  const piers = [];
  if (spec.structure === "suspension" || spec.structure === "cable-stayed") {
    cableBridge(m, spec, spec.structure === "cable-stayed");
    abutment(m, 0, spec, -2.2, spec.widthM, -1);
    abutment(m, spec.lengthM, spec, -2.2, spec.widthM, 1);
  } else {
    let seat = null;
    for (const span of spans) {
      if (spec.structure === "truss") seat = trussSpan(m, span.s0, span.s1, spec);
      else if (spec.structure === "arch") seat = archSpan(m, span.s0, span.s1, spec);
      else seat = girderSpan(m, span.s0, span.s1, spec);
    }
    for (let k = 1; k < spans.length; k++) {
      piers.push(spans[k].s0);
      if (spec.structure === "truss") wallPier(m, spans[k].s0, spec, seat.capTop, seat.pierAcross, 2.1);
      else if (spec.structure === "arch") wallPier(m, spans[k].s0, spec, Math.max(seat.capTop, -spec.clearanceM + 2.5), seat.pierAcross, 2.4);
      else columnPier(m, spans[k].s0, spec, seat.capTop, seat.pierAcross);
    }
    const capTop = spec.structure === "arch" ? -1.3 : seat.capTop;
    abutment(m, 0, spec, capTop, seat.pierAcross, -1);
    abutment(m, spec.lengthM, spec, capTop, seat.pierAcross, 1);
  }
  return { members: Float32Array.from(m.data), nodes: Float32Array.from(m.nodes), spans, piers, count: m.data.length / 9, spec };
}

/** The span that contains the distance s, as {index, s0, s1}. */
export function spanAt(spans, s) {
  for (let k = 0; k < spans.length; k++) if (s <= spans[k].s1 || k === spans.length - 1) return { index: k, s0: spans[k].s0, s1: spans[k].s1 };
  return { index: 0, s0: 0, s1: 1 };
}
