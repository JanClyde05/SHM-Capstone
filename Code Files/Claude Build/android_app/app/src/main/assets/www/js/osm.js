// From OpenStreetMap data to the things the twin draws.
//   readOsm()         raw answers (OSM API "map" JSON, or Overpass "out geom" JSON) -> plain features in lat/lon
//   packFeatures()    features -> a compact document that is kept on the phone (and bundled for Buntun Bridge)
//   describeBridges() the bridges in a set of features, each with a centre line, length, width and structure
//   buildWorld()      features -> roads, buildings, water and places in local metres about one origin
//   waterField()      where the water is, as a grid (used for the river bed, the bank slopes and the piers)
// Map data (c) OpenStreetMap contributors, Open Database Licence. Nothing here invents geometry: what the map does
// not say (building heights, river depth, span arrangement) is estimated in one place each and marked as such.

import { projector, metresBetween, Path, pathLength, ringArea, ringCentre, pointInRing, segmentsCross, principalAxis } from "./geo.js";

const KEPT_TAGS = ["highway", "name", "ref", "bridge", "bridge:structure", "bridge:name", "bridge:support", "layer", "lanes", "width", "length",
  "material", "building", "building:levels", "height", "natural", "water", "waterway", "landuse", "man_made", "railway", "place", "tunnel",
  "construction", "maxweight", "maxspeed", "start_date", "operator", "source", "type", "amenity", "leisure", "wikidata"];

function keptTags(tags) {
  const out = {};
  if (!tags) return out;
  for (const key of KEPT_TAGS) if (tags[key] !== undefined) out[key] = tags[key];
  return out;
}

const isInteresting = (tags) => !!tags && (tags.highway || tags.building || tags.natural || tags.waterway || tags.landuse || tags.man_made ||
  tags.railway || tags.bridge || tags.water || tags.leisure);

/** Reads one or more raw documents. Returns {ways, relations, points}; coordinates are [lat, lon]. */
export function readOsm(documents) {
  const nodes = new Map(), ways = new Map(), relations = new Map(), points = new Map();
  const list = Array.isArray(documents) ? documents : [documents];
  for (const document of list)
    for (const element of (document && document.elements) || [])
      if (element.type === "node" && Number.isFinite(element.lat)) {
        nodes.set(element.id, [element.lat, element.lon]);
        if (element.tags && (element.tags.place || element.tags["bridge:support"])) points.set(element.id, { id: element.id, tags: keptTags(element.tags), lat: element.lat, lon: element.lon });
      }
  // The pieces of a way. An Overpass answer cut to a box leaves the points outside it out (as null), so a way that
  // leaves the box and comes back arrives in pieces; joining them would draw a line that does not exist.
  const linesOf = (element) => {
    if (Array.isArray(element.geometry)) {
      const pieces = [[]];
      for (const point of element.geometry) {
        if (point && Number.isFinite(point.lat)) pieces[pieces.length - 1].push([point.lat, point.lon]);
        else if (pieces[pieces.length - 1].length) pieces.push([]);
      }
      return pieces.filter((piece) => piece.length > 1);
    }
    if (Array.isArray(element.nodes)) {
      const line = element.nodes.map((id) => nodes.get(id)).filter(Boolean);
      return line.length > 1 ? [line] : [];
    }
    return [];
  };
  const closedOf = (element, line) => {
    if (Array.isArray(element.nodes) && element.nodes.length > 3) return element.nodes[0] === element.nodes[element.nodes.length - 1];
    return line.length > 3 && line[0][0] === line[line.length - 1][0] && line[0][1] === line[line.length - 1][1];
  };
  const rawWays = new Map();          // key -> way; a way in pieces has one entry per piece
  const piecesOf = new Map();         // way id -> its entries
  for (const document of list)
    for (const element of (document && document.elements) || [])
      if (element.type === "way" && !piecesOf.has(element.id)) {
        const lines = linesOf(element);
        if (!lines.length) continue;
        const entries = lines.map((line, k) => ({ id: element.id, tags: keptTags(element.tags), line, closed: lines.length === 1 && closedOf(element, line) }));
        piecesOf.set(element.id, entries);
        entries.forEach((entry, k) => rawWays.set(element.id + "#" + k, entry));
      }
  for (const [key, way] of rawWays) if (isInteresting(way.tags)) ways.set(key, way);
  for (const document of list)
    for (const element of (document && document.elements) || []) {
      if (element.type !== "relation" || relations.has(element.id)) continue;
      const tags = element.tags || {};
      const wanted = tags.type === "multipolygon" && (tags.natural === "water" || tags.building || tags.waterway === "riverbank" || tags.landuse === "reservoir");
      if (!wanted) continue;
      const members = [];
      for (const member of element.members || []) {
        if (member.type !== "way") continue;
        const lines = Array.isArray(member.geometry) ? linesOf(member) : (piecesOf.get(member.ref) || []).map((entry) => entry.line);
        for (const line of lines) members.push({ role: member.role || "outer", line, ref: member.ref });
      }
      if (members.length) relations.set(element.id, { id: element.id, tags: keptTags(tags), members });
    }
  return { ways: [...ways.values()], relations: [...relations.values()], points: [...points.values()] };
}

// ---------------------------------------------------------------- compact form kept on the phone
const E7 = 1e7;
const packLine = (line) => {
  const out = new Array(line.length * 2);
  for (let k = 0; k < line.length; k++) {
    out[k * 2] = Math.round(line[k][0] * E7);
    out[k * 2 + 1] = Math.round(line[k][1] * E7);
  }
  return out;
};
const unpackLine = (flat) => {
  const out = new Array(flat.length / 2);
  for (let k = 0; k < out.length; k++) out[k] = [flat[k * 2] / E7, flat[k * 2 + 1] / E7];
  return out;
};

/** Keeps only what lies near the circle of interest and writes it compactly (integers of 1e-7 degree). */
export function packFeatures(features, about) {
  const near = (line) => line.some(([lat, lon]) => metresBetween(about.lat, about.lon, lat, lon) <= about.radiusM * 1.15);
  return {
    format: "span-features-1",
    about,
    attribution: "Map data (c) OpenStreetMap contributors, ODbL 1.0",
    ways: features.ways.filter((way) => near(way.line)).map((way) => ({ i: way.id, t: way.tags, c: way.closed ? 1 : 0, l: packLine(way.line) })),
    relations: features.relations.map((relation) => ({ i: relation.id, t: relation.tags,
      m: relation.members.filter((member) => near(member.line)).map((member) => ({ r: member.role, w: member.ref, l: packLine(member.line) })) })).filter((relation) => relation.m.length),
    points: features.points.filter((point) => metresBetween(about.lat, about.lon, point.lat, point.lon) <= about.radiusM * 1.6),
  };
}

export function unpackFeatures(packed) {
  return {
    about: packed.about,
    ways: packed.ways.map((way) => ({ id: way.i, tags: way.t, closed: !!way.c, line: unpackLine(way.l) })),
    relations: packed.relations.map((relation) => ({ id: relation.i, tags: relation.t, members: relation.m.map((member) => ({ role: member.r, ref: member.w, line: unpackLine(member.l) })) })),
    points: packed.points || [],
  };
}

// ---------------------------------------------------------------- bridges
const number = (text) => {
  const value = parseFloat(String(text || "").replace(",", "."));
  return Number.isFinite(value) ? value : NaN;
};
const metresOf = (text) => {
  const value = number(text);
  if (!Number.isFinite(value)) return NaN;
  return /ft|feet|'/.test(String(text)) ? value * 0.3048 : value;
};

const ROAD_WIDTH = { motorway: 14, trunk: 8.5, primary: 8, secondary: 7.3, tertiary: 6.7, unclassified: 5.5, residential: 5.5, service: 3.6,
  living_street: 4.5, track: 3, pedestrian: 4, footway: 1.6, path: 1.4, cycleway: 2, steps: 1.6, construction: 6.5 };
const roadKind = (tags) => String(tags.highway || "").replace(/_link$/, "");

function lineLengthM(line) {
  let total = 0;
  for (let k = 1; k < line.length; k++) total += metresBetween(line[k - 1][0], line[k - 1][1], line[k][0], line[k][1]);
  return total;
}

function samePoint(a, b) {
  return Math.abs(a[0] - b[0]) < 6e-6 && Math.abs(a[1] - b[1]) < 6e-6;       // about half a metre
}

/** Joins lines that share end points into as few longer lines as possible. */
export function stitch(lines) {
  const pool = lines.map((line) => line.slice());
  const out = [];
  while (pool.length) {
    let chain = pool.pop();
    let grown = true;
    while (grown) {
      grown = false;
      for (let k = 0; k < pool.length; k++) {
        const other = pool[k];
        const head = chain[0], tail = chain[chain.length - 1];
        if (samePoint(tail, other[0])) chain = chain.concat(other.slice(1));
        else if (samePoint(tail, other[other.length - 1])) chain = chain.concat(other.slice(0, -1).reverse());
        else if (samePoint(head, other[other.length - 1])) chain = other.slice(0, -1).concat(chain);
        else if (samePoint(head, other[0])) chain = other.slice(1).reverse().concat(chain);
        else continue;
        pool.splice(k, 1);
        grown = true;
        break;
      }
    }
    out.push(chain);
  }
  return out;
}

function bridgeFrom(id, line, tags, outline) {
  const lengthM = lineLengthM(line);
  const middle = line[Math.floor(line.length / 2)];
  const start = line[0], end = line[line.length - 1];
  const lat = line.length === 2 ? (start[0] + end[0]) / 2 : middle[0];
  const lon = line.length === 2 ? (start[1] + end[1]) / 2 : middle[1];
  const kind = roadKind(tags) || (tags.railway ? "rail" : "");
  const lanes = number(tags.lanes);
  let widthM = metresOf(tags.width), widthSource = "map tag";
  if (!(widthM > 0) && outline && lengthM > 1) {
    const flat = projector(lat, lon);
    const area = Math.abs(ringArea(outline.map(([a, b]) => flat.toXZ(a, b))));
    widthM = Math.round((area / lengthM) * 10) / 10;
    widthSource = "mapped outline";
  }
  if (!(widthM > 1)) {
    if (lanes > 0) {
      widthM = Math.round((lanes * 3.35 + 1.6) * 10) / 10;
      widthSource = "estimated from lanes";
    } else {
      widthM = (ROAD_WIDTH[kind] || 6) + (kind === "footway" || kind === "path" ? 0 : 1.6);
      widthSource = "estimated from road class";
    }
  }
  const structure = (tags["bridge:structure"] || (tags.bridge && !/^(yes|viaduct|movable)$/.test(tags.bridge) ? tags.bridge : "") || "").toLowerCase();
  const listedLength = metresOf(tags.length);
  return {
    id,
    name: tags["bridge:name"] || (outline ? tags.name : "") || (tags.name ? tags.name + " bridge" : "Unnamed bridge"),
    named: !!(tags["bridge:name"] || (outline && tags.name)),
    line, outline: outline || null, lat, lon,
    lengthM: Math.round(lengthM * 10) / 10,
    listedLengthM: listedLength > 0 ? listedLength : null,
    widthM, widthSource,
    structure, structureSource: structure ? "map tag" : "not mapped",
    material: tags.material || "",
    lanes: lanes > 0 ? lanes : null,
    carries: kind,
    roadName: tags.roadName || "",
    ref: tags.ref || "",
    layer: number(tags.layer) || 0,
    tags,
  };
}

/** Every bridge in the features. A mapped bridge outline (man_made=bridge) gathers the ways drawn inside it. */
export function describeBridges(features) {
  const deckWays = features.ways.filter((way) => (way.tags.highway || way.tags.railway) && way.tags.bridge && way.tags.bridge !== "no" && way.tags.highway !== "proposed");
  const used = new Set();
  const out = [];
  for (const outline of features.ways.filter((way) => way.tags.man_made === "bridge" && way.closed)) {
    const [lat0, lon0] = outline.line[0];
    const flat = projector(lat0, lon0);
    const ring = outline.line.map(([lat, lon]) => flat.toXZ(lat, lon));
    const axis = principalAxis(ring);
    const inside = deckWays.filter((way) => {
      const a = way.line[0], b = way.line[way.line.length - 1];
      const [mx, mz] = flat.toXZ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
      return pointInRing(mx, mz, ring) || Math.hypot(mx - axis.cx, mz - axis.cz) < 4;
    });
    let line;
    let carried = {};
    if (inside.length) {
      const chains = stitch(inside.map((way) => way.line)).sort((a, b) => lineLengthM(b) - lineLengthM(a));
      line = chains[0];
      inside.forEach((way) => used.add(way.id));
      carried = inside.slice().sort((a, b) => lineLengthM(b.line) - lineLengthM(a.line))[0].tags;
    } else {
      const from = flat.toLatLon(axis.cx + axis.ux * axis.lo, axis.cz + axis.uz * axis.lo);
      const to = flat.toLatLon(axis.cx + axis.ux * axis.hi, axis.cz + axis.uz * axis.hi);
      line = [from, to];
    }
    const tags = Object.assign({}, carried, outline.tags, { roadName: carried.name || "", highway: carried.highway, railway: carried.railway,
      lanes: carried.lanes, ref: outline.tags.ref || carried.ref, maxweight: carried.maxweight, maxspeed: carried.maxspeed, wikidata: carried.wikidata });
    out.push(bridgeFrom("way/" + outline.id, line, tags, outline.line));
  }
  const groups = new Map();
  for (const way of deckWays) {
    if (used.has(way.id)) continue;
    const key = [way.tags["bridge:name"] || way.tags.name || "", roadKind(way.tags) || way.tags.railway || "", way.tags.layer || ""].join("|");
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(way);
  }
  for (const group of groups.values()) {
    const remaining = group.slice();
    for (const chain of stitch(remaining.map((way) => way.line))) {
      const owner = remaining.find((way) => samePoint(way.line[0], chain[0]) || samePoint(way.line[way.line.length - 1], chain[0]) ||
        samePoint(way.line[0], chain[chain.length - 1]) || samePoint(way.line[way.line.length - 1], chain[chain.length - 1])) || remaining[0];
      out.push(bridgeFrom("way/" + owner.id, chain, Object.assign({ roadName: owner.tags.name || "" }, owner.tags), null));
    }
  }
  return out;
}

// ---------------------------------------------------------------- the world in local metres
function buildingHeight(tags, areaM2) {
  const tagged = metresOf(tags.height);
  if (tagged > 0) return { height: tagged, source: "map tag" };
  const levels = number(tags["building:levels"]);
  if (levels > 0) return { height: levels * 3 + 1, source: "levels tag" };
  const kind = tags.building;
  let height = areaM2 < 45 ? 3 : areaM2 < 160 ? 4.2 : areaM2 < 600 ? 6 : 8.5;
  if (kind === "roof" || kind === "shed" || kind === "garage" || kind === "hut") height = 3;
  if (kind === "church" || kind === "cathedral" || tags.amenity === "place_of_worship") height = Math.max(height, 10);
  if (kind === "school" || kind === "commercial" || kind === "retail") height = Math.max(height, 6.5);
  return { height, source: "estimated" };
}

/** Pieces of a polyline that lie inside the circle of radius r about the origin (cut exactly at the rim). */
function clipToCircle(points, r) {
  const pieces = [];
  let current = [];
  const inside = (p) => p[0] * p[0] + p[1] * p[1] <= r * r;
  const cut = (a, b) => {                              // the point where a-b crosses the rim, a inside and b outside
    const dx = b[0] - a[0], dz = b[1] - a[1];
    const A = dx * dx + dz * dz, B = 2 * (a[0] * dx + a[1] * dz), C = a[0] * a[0] + a[1] * a[1] - r * r;
    const root = Math.sqrt(Math.max(0, B * B - 4 * A * C));
    const f = Math.min(1, Math.max(0, (-B + root) / (2 * A || 1)));
    return [a[0] + dx * f, a[1] + dz * f];
  };
  for (let k = 0; k < points.length; k++) {
    const p = points[k], previous = points[k - 1];
    if (inside(p)) {
      if (previous && !inside(previous)) current.push(cut(p, previous));
      current.push(p);
    } else if (previous && inside(previous)) {
      current.push(cut(previous, p));
      pieces.push(current);
      current = [];
    }
  }
  if (current.length > 1) pieces.push(current);
  return pieces.filter((piece) => piece.length > 1);
}

/**
 * Builds the scene's contents about one origin. `site` = {lat, lon, radiusM}. Returns plain arrays of [x, z] metres.
 */
export function buildWorld(features, site) {
  const flat = projector(site.lat, site.lon);
  const r = site.radiusM;
  const project = (line) => line.map(([lat, lon]) => flat.toXZ(lat, lon));
  const world = { origin: { lat: site.lat, lon: site.lon }, radiusM: r, roads: [], rails: [], buildings: [], places: [],
    water: { rings: [], chains: [], centrelines: [], names: [] }, green: [], estimatedHeights: 0, taggedHeights: 0 };

  const waterMembers = new Set();
  for (const relation of features.relations)
    if (relation.tags.natural === "water" || relation.tags.waterway === "riverbank" || relation.tags.landuse === "reservoir")
      for (const member of relation.members) waterMembers.add(member.ref);

  for (const way of features.ways) {
    const tags = way.tags;
    const points = project(way.line);
    if (tags.highway && tags.highway !== "proposed" && !tags.building) {
      const kind = roadKind(tags);
      for (const piece of clipToCircle(points, r))
        world.roads.push({ id: way.id, kind, name: tags.name || "", width: metresOf(tags.width) > 1 && !tags.bridge ? metresOf(tags.width) : ROAD_WIDTH[kind] || 5,
          pts: piece, bridge: !!tags.bridge && tags.bridge !== "no", tunnel: !!tags.tunnel && tags.tunnel !== "no", building: tags.highway === "construction" });
      continue;
    }
    if (tags.railway && /^(rail|light_rail|tram|narrow_gauge)$/.test(tags.railway)) {
      for (const piece of clipToCircle(points, r)) world.rails.push({ id: way.id, pts: piece, bridge: !!tags.bridge });
      continue;
    }
    if (tags.building && tags.building !== "no" && way.closed && points.length >= 4) {
      const ring = points.slice(0, -1);
      const [cx, cz] = ringCentre(ring);
      if (cx * cx + cz * cz > r * r) continue;
      const area = Math.abs(ringArea(ring));
      if (area < 6) continue;
      const tall = buildingHeight(tags, area);
      if (tall.source === "estimated") world.estimatedHeights++;
      else world.taggedHeights++;
      world.buildings.push({ id: way.id, ring, height: tall.height, heightSource: tall.source, name: tags.name || "", kind: tags.building, area });
      continue;
    }
    const waterArea = tags.natural === "water" || tags.waterway === "riverbank" || tags.landuse === "reservoir" || tags.landuse === "basin";
    if (waterArea && way.closed && points.length >= 4) {
      if (!waterMembers.has(way.id)) world.water.rings.push(points.slice(0, -1));      // a member is drawn once, with its relation
      continue;
    }
    if (tags.waterway && /^(river|canal|stream|ditch|drain)$/.test(tags.waterway)) {
      for (const piece of clipToCircle(points, r * 1.3))
        world.water.centrelines.push({ name: tags.name || "", kind: tags.waterway, pts: piece });
      if (tags.name && !world.water.names.includes(tags.name)) world.water.names.push(tags.name);
      continue;
    }
    if (way.closed && (/^(wood|scrub|wetland|grassland)$/.test(tags.natural || "") || /^(forest|orchard|farmland|meadow|grass)$/.test(tags.landuse || "") || tags.leisure === "park")) {
      const ring = points.slice(0, -1);
      const [cx, cz] = ringCentre(ring);
      if (cx * cx + cz * cz < r * r * 1.2) world.green.push({ kind: tags.natural || tags.landuse || tags.leisure, ring });
    }
  }

  for (const relation of features.relations) {
    const tags = relation.tags;
    if (tags.natural === "water" || tags.waterway === "riverbank" || tags.landuse === "reservoir") {
      for (const chain of stitch(relation.members.map((member) => member.line))) {
        const points = project(chain);
        if (samePoint(chain[0], chain[chain.length - 1]) && points.length >= 4) world.water.rings.push(points.slice(0, -1));
        else world.water.chains.push(points);
      }
    } else if (tags.building) {
      for (const member of relation.members.filter((item) => item.role !== "inner")) {
        const points = project(member.line);
        if (points.length < 4 || !samePoint(member.line[0], member.line[member.line.length - 1])) continue;
        const ring = points.slice(0, -1);
        const [cx, cz] = ringCentre(ring);
        if (cx * cx + cz * cz > r * r) continue;
        const area = Math.abs(ringArea(ring));
        const tall = buildingHeight(tags, area);
        if (tall.source === "estimated") world.estimatedHeights++;
        else world.taggedHeights++;
        world.buildings.push({ id: relation.id, ring, height: tall.height, heightSource: tall.source, name: tags.name || "", kind: tags.building, area });
      }
    }
  }

  for (const point of features.points || []) {
    if (!point.tags.place || !point.tags.name) continue;
    const [x, z] = flat.toXZ(point.lat, point.lon);
    if (Math.hypot(x, z) <= r * 1.5) world.places.push({ name: point.tags.name, kind: point.tags.place, x, z });
  }
  return world;
}

// ---------------------------------------------------------------- water
/**
 * Where the water is, on a square grid of `size` cells that covers [-extent, extent] in x and z.
 * OpenStreetMap gives a river as bank lines that usually run out of the area, so there is no closed outline to
 * fill. Instead each row of the grid is swept from left to right and the state flips at every bank it crosses; the
 * state at the left end is fixed by counting the banks between that point and a point known to be in the water
 * (a vertex of the river's centre line, or the middle of the pinned bridge between two banks).
 * Returns {size, extent, cell, depth (Float32Array, 0 land .. 1 water, softened at the banks), fraction, anchor}.
 */
export function waterField(world, bridgePath, size = 512, softenM = 16) {
  const extent = world.radiusM * 1.06;
  const cell = (2 * extent) / size;
  const segments = [];
  const add = (points, closed) => {
    for (let k = 1; k < points.length; k++) segments.push(points[k - 1][0], points[k - 1][1] + 0.0137, points[k][0], points[k][1] + 0.0137);
    if (closed && points.length > 2) segments.push(points[points.length - 1][0], points[points.length - 1][1] + 0.0137, points[0][0], points[0][1] + 0.0137);
  };
  world.water.rings.forEach((ring) => add(ring, true));
  const closedCount = segments.length / 4;
  world.water.chains.forEach((chain) => add(chain, false));
  const count = segments.length / 4;
  const depth = new Float32Array(size * size);
  const result = { size, extent, cell, depth, fraction: 0, anchor: "none", banks: count };
  if (!count) return result;

  const crossings = (ax, az, bx, bz, limit) => {
    let n = 0;
    for (let k = 0; k < limit; k++)
      if (segmentsCross(ax, az, bx, bz, segments[k * 4], segments[k * 4 + 1], segments[k * 4 + 2], segments[k * 4 + 3])) n++;
    return n;
  };

  // a point known to be water
  let anchor = null;
  const centre = bridgePath ? bridgePath.at(bridgePath.length / 2) : { x: 0, z: 0 };
  let best = Infinity;
  for (const line of world.water.centrelines) {
    if (line.kind !== "river" && line.kind !== "canal") continue;
    for (const [x, z] of line.pts) {
      const gap = Math.hypot(x - centre.x, z - centre.z);
      if (gap < best && Math.hypot(x, z) < extent) {
        best = gap;
        anchor = [x, z];
      }
    }
  }
  if (anchor) result.anchor = "river centre line";
  if (!anchor && bridgePath) {
    const hits = [];
    const steps = Math.max(40, Math.round(bridgePath.length / 4));
    let previous = bridgePath.at(0);
    for (let k = 1; k <= steps; k++) {
      const next = bridgePath.at((bridgePath.length * k) / steps);
      if (crossings(previous.x, previous.z, next.x, next.z, count) % 2) hits.push((k - 0.5) / steps);
      previous = next;
    }
    if (hits.length >= 2) {
      const p = bridgePath.at(bridgePath.length * (hits[0] + hits[1]) / 2);
      anchor = [p.x, p.z];
      result.anchor = "between the banks under the bridge";
    }
  }
  const limit = anchor ? count : closedCount;           // without an anchor only closed outlines can be trusted
  if (!limit) return result;
  if (!anchor) result.anchor = "closed outlines only";

  const xs = [];
  let wet = 0;
  for (let j = 0; j < size; j++) {
    const z = -extent + (j + 0.5) * cell;
    xs.length = 0;
    for (let k = 0; k < limit; k++) {
      const z1 = segments[k * 4 + 1], z2 = segments[k * 4 + 3];
      if ((z1 <= z) === (z2 <= z)) continue;
      xs.push(segments[k * 4] + ((z - z1) / (z2 - z1)) * (segments[k * 4 + 2] - segments[k * 4]));
    }
    xs.sort((a, b) => a - b);
    const leftX = -extent - 5;
    let state = anchor ? (crossings(anchor[0], anchor[1], leftX, z, limit) % 2 === 0 ? 1 : 0) : 0;
    let next = 0;
    while (next < xs.length && xs[next] <= leftX) {       // banks to the left of the grid are already counted in the anchor test
      next++;
    }
    for (let i = 0; i < size; i++) {
      const x = -extent + (i + 0.5) * cell;
      while (next < xs.length && xs[next] <= x) {
        state = 1 - state;
        next++;
      }
      depth[j * size + i] = state;
      wet += state;
    }
  }
  result.fraction = wet / (size * size);

  // soften the banks: two box blurs
  const reach = Math.max(1, Math.round(softenM / cell / 2));
  const scratch = new Float32Array(size * size);
  const blur = (from, to, stepX, stepY) => {
    for (let j = 0; j < size; j++)
      for (let i = 0; i < size; i++) {
        let sum = 0, n = 0;
        for (let d = -reach; d <= reach; d++) {
          const ii = i + d * stepX, jj = j + d * stepY;
          if (ii < 0 || jj < 0 || ii >= size || jj >= size) continue;
          sum += from[jj * size + ii];
          n++;
        }
        to[j * size + i] = sum / n;
      }
  };
  blur(depth, scratch, 1, 0);
  blur(scratch, depth, 0, 1);
  blur(depth, scratch, 1, 0);
  blur(scratch, depth, 0, 1);
  return result;
}

/** Reads the field at (x, z): 0 on land, 1 in open water, in between on the bank slope. */
export function sampleField(field, x, z) {
  const fx = (x + field.extent) / field.cell - 0.5, fz = (z + field.extent) / field.cell - 0.5;
  const i = Math.floor(fx), j = Math.floor(fz);
  if (i < 0 || j < 0 || i >= field.size - 1 || j >= field.size - 1) return 0;
  const u = fx - i, v = fz - j, d = field.depth, n = field.size;
  return (d[j * n + i] * (1 - u) + d[j * n + i + 1] * u) * (1 - v) + (d[(j + 1) * n + i] * (1 - u) + d[(j + 1) * n + i + 1] * u) * v;
}

/** A trench under a bridge that crosses no mapped water, so that the deck has something to span. */
export function addCutUnder(field, bridgePath) {
  const reach = Math.max(30, bridgePath.length * 0.45);
  for (let j = 0; j < field.size; j++)
    for (let i = 0; i < field.size; i++) {
      const x = -field.extent + (i + 0.5) * field.cell, z = -field.extent + (j + 0.5) * field.cell;
      const at = bridgePath.project(x, z);
      const along = Math.min(at.s, bridgePath.length - at.s) / (bridgePath.length * 0.14 + 1e-6);
      const across = (reach - Math.abs(at.t)) / (reach * 0.5);
      const amount = Math.min(1, Math.max(0, along)) * Math.min(1, Math.max(0, across));
      if (amount > field.depth[j * field.size + i]) field.depth[j * field.size + i] = amount;
    }
  return field;
}

/**
 * The low ground that the bridge spans. The map only outlines the water; a river bridge also crosses the flood
 * plain between its abutments. So the water is widened along the direction of the bridge until it reaches both
 * ends of the pinned bridge (less a margin for the abutments), most strongly near the bridge and less far from it.
 * A bridge that crosses no mapped water gets a plain cut under it instead. The result is field.valley (0..1,
 * softened); field.depth keeps the water alone. This is an inference, not survey data: the map has no levels.
 */
export function extendValley(field, bridgePath) {
  const size = field.size;
  field.valley = new Float32Array(field.depth);
  const steps = Math.max(20, Math.round(bridgePath.length / 3));
  let first = -1, last = -1, wetSteps = 0;
  for (let k = 0; k <= steps; k++) {
    const p = bridgePath.at((bridgePath.length * k) / steps);
    if (sampleField(field, p.x, p.z) > 0.5) {
      if (first < 0) first = k;
      last = k;
      wetSteps++;
    }
  }
  field.overWater = wetSteps / (steps + 1);
  if (first < 0) {
    const holder = { size, extent: field.extent, cell: field.cell, depth: field.valley };
    addCutUnder(holder, bridgePath);
    field.valleyFrom = "a cut assumed under the bridge (no water is mapped there)";
    return field;
  }
  const margin = Math.min(26, bridgePath.length * 0.08);
  const before = Math.max(0, (bridgePath.length * first) / steps - margin);       // dry length before the water
  const after = Math.max(0, bridgePath.length - (bridgePath.length * last) / steps - margin);
  const mid = bridgePath.at(bridgePath.length / 2);
  const stride = Math.max(field.cell, 6);
  const taperStart = 160, taperLength = Math.max(380, bridgePath.length * 0.45);
  if (before > stride || after > stride) {
    for (let j = 0; j < size; j++)
      for (let i = 0; i < size; i++) {
        const index = j * size + i;
        if (field.depth[index] > 0.97) continue;
        const x = -field.extent + (i + 0.5) * field.cell, z = -field.extent + (j + 0.5) * field.cell;
        const lateral = Math.abs((x - mid.x) * mid.nx + (z - mid.z) * mid.nz);
        const weight = 1 - Math.min(1, Math.max(0, (lateral - taperStart) / taperLength));
        if (weight <= 0) continue;
        let reached = field.depth[index];
        for (let o = stride; o <= before * weight && reached < 0.97; o += stride) reached = Math.max(reached, sampleField(field, x + mid.tx * o, z + mid.tz * o));
        for (let o = stride; o <= after * weight && reached < 0.97; o += stride) reached = Math.max(reached, sampleField(field, x - mid.tx * o, z - mid.tz * o));
        field.valley[index] = reached;
      }
    // soften the new edges
    const reach = Math.max(1, Math.round(14 / field.cell / 2));
    const scratch = new Float32Array(size * size);
    const blur = (from, to, stepX, stepY) => {
      for (let j = 0; j < size; j++)
        for (let i = 0; i < size; i++) {
          let sum = 0, n = 0;
          for (let d = -reach; d <= reach; d++) {
            const ii = i + d * stepX, jj = j + d * stepY;
            if (ii < 0 || jj < 0 || ii >= size || jj >= size) continue;
            sum += from[jj * size + ii];
            n++;
          }
          to[j * size + i] = sum / n;
        }
    };
    blur(field.valley, scratch, 1, 0);
    blur(scratch, field.valley, 0, 1);
  }
  field.valleyFrom = "the mapped water, widened to the abutments of the bridge";
  return field;
}

/** Reads field.valley at (x, z). */
export function sampleValley(field, x, z) {
  return sampleField({ size: field.size, extent: field.extent, cell: field.cell, depth: field.valley || field.depth }, x, z);
}

export { pathLength, Path };
