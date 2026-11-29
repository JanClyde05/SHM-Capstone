// Getting and keeping the map of a bridge site.
//   The thesis site (Buntun Bridge) ships inside the app and needs no connection.
//   Any other bridge is found and cloned from OpenStreetMap once, then kept on the phone.
// The download goes through the phone (NativeBridge.fetchArea): Overpass first, the OpenStreetMap API when Overpass
// is busy. Whatever answers, the result is reduced to the same compact features (osm.js) before it is stored.

import { native, load, save } from "./native.js";
import { readOsm, packFeatures, unpackFeatures, describeBridges, buildWorld } from "./osm.js";
import { boxAround, metresBetween } from "./geo.js";

export const BUNDLED = { key: "bundled:buntun", file: "data/buntun.json", bridgeId: "way/1013418602", name: "Buntun Bridge", place: "Tuguegarao City – Solana, Cagayan" };
export const RADII = [300, 600, 1000, 1500];
export const ATTRIBUTION = "© OpenStreetMap contributors";

const memory = new Map();              // area key -> {features, about}

function areaKey(lat, lon, radiusM) {
  return `a_${lat.toFixed(4)}_${lon.toFixed(4)}_${Math.round(radiusM)}`.replace(/\./g, "p").replace(/-/g, "m");
}

/** Everything a clone needs, for one box. */
function fullQuery(box) {
  const b = `${box.south.toFixed(6)},${box.west.toFixed(6)},${box.north.toFixed(6)},${box.east.toFixed(6)}`;
  // Ways are asked for with their tags and shape only; relations (the river, large buildings) with their members,
  // because "out tags" leaves a relation's members out and the river would vanish.
  return `[out:json][timeout:40][bbox:${b}];(way["highway"];way["building"];way["natural"="water"];` +
    `way["waterway"];way["man_made"="bridge"];way["railway"];node["place"];way["landuse"~"^(forest|reservoir|basin)$"];way["natural"~"^(wood|scrub|wetland)$"];);out tags geom(${b});` +
    `(relation["natural"="water"];relation["building"];);out geom(${b});`;
}

/** Bridges only, in a circle: small and quick. */
function bridgeQuery(lat, lon, radiusM) {
  const around = `(around:${Math.round(radiusM)},${lat.toFixed(6)},${lon.toFixed(6)})`;
  return `[out:json][timeout:25];(way["bridge"]["bridge"!="no"]["highway"]${around};way["bridge"]["bridge"!="no"]["railway"]${around};way["man_made"="bridge"]${around};);out tags geom;`;
}

export async function bundledArea() {
  if (!memory.has(BUNDLED.key)) {
    const response = await fetch(BUNDLED.file);
    if (!response.ok) throw new Error("the built-in map is missing from this build");
    const packed = await response.json();
    memory.set(BUNDLED.key, { features: unpackFeatures(packed), about: packed.about });
  }
  return memory.get(BUNDLED.key);
}

/** The stored area for a key, or null. */
export async function loadArea(key) {
  if (!key) return null;
  if (key === BUNDLED.key) return bundledArea();
  if (memory.has(key)) return memory.get(key);
  const packed = load("area_" + key, null);
  if (!packed || !packed.ways) return null;
  const area = { features: unpackFeatures(packed), about: packed.about };
  memory.set(key, area);
  return area;
}

function keep(key, features, about) {
  const packed = packFeatures(features, about);
  packed.about = about;
  save("area_" + key, packed);
  const index = load("areas", []).filter((item) => item.key !== key);
  index.push({ key, lat: about.lat, lon: about.lon, radiusM: about.radiusM, fetched: about.fetched, source: about.source, full: about.full });
  save("areas", index);
  const area = { features: unpackFeatures(packed), about };
  memory.set(key, area);
  return area;
}

export function storedAreas() {
  return load("areas", []);
}

export function forgetArea(key) {
  native.remove("area_" + key);
  memory.delete(key);
  save("areas", load("areas", []).filter((item) => item.key !== key));
}

function withDistance(bridges, here) {
  return bridges.map((bridge) => Object.assign(bridge, { distanceM: Math.round(metresBetween(here.lat, here.lon, bridge.lat, bridge.lon)) }))
    .filter((bridge) => bridge.lengthM >= 8).sort((a, b) => a.distanceM - b.distanceM);
}

/**
 * Bridges around a point. Resolves to {bridges, source, areaKey?} or {error, attempts}. When the answer came from
 * the OpenStreetMap API it already holds the whole map of the box, so it is kept and can be cloned without asking again.
 */
export async function findBridges(here, radiusM = 4000) {
  const fallbackRadius = 1500;
  const key = areaKey(here.lat, here.lon, fallbackRadius);
  const answer = await native.area(key + "_find", boxAround(here.lat, here.lon, fallbackRadius), bridgeQuery(here.lat, here.lon, radiusM));
  if (answer.error) return answer;
  const features = readOsm(answer.documents);
  const full = /OpenStreetMap API/.test(answer.source || "");
  let kept = null;
  if (full) kept = keep(key, features, { lat: here.lat, lon: here.lon, radiusM: fallbackRadius, fetched: new Date().toISOString().slice(0, 10), source: answer.source, full: true });
  return { bridges: withDistance(describeBridges(kept ? kept.features : features), here), source: answer.source, attempts: answer.attempts, areaKey: kept ? key : null,
    reachM: full ? fallbackRadius : radiusM };
}

/** True when a stored area (centre, radius) fully contains the circle of `radiusM` about a point. */
function covers(about, lat, lon, radiusM) {
  return !!about && about.full !== false && metresBetween(about.lat, about.lon, lat, lon) + radiusM <= about.radiusM * 1.02;
}

/**
 * The map around one bridge, `radiusM` wide. Uses what is already on the phone when it covers the circle.
 * Resolves to {areaKey, source, reused} or {error, attempts}.
 */
export async function cloneArea(bridge, radiusM, haveKey = null) {
  const have = await loadArea(haveKey);
  if (have && covers(have.about, bridge.lat, bridge.lon, radiusM)) return { areaKey: haveKey, source: have.about.source, reused: true };
  for (const item of storedAreas()) {
    if (covers(item, bridge.lat, bridge.lon, radiusM) && (await loadArea(item.key))) return { areaKey: item.key, source: item.source, reused: true };
  }
  const key = areaKey(bridge.lat, bridge.lon, radiusM);
  const box = boxAround(bridge.lat, bridge.lon, radiusM * 1.08);
  const answer = await native.area(key, box, fullQuery(box));
  if (answer.error) return answer;
  keep(key, readOsm(answer.documents), { lat: bridge.lat, lon: bridge.lon, radiusM: radiusM * 1.08, fetched: new Date().toISOString().slice(0, 10), source: answer.source, full: true });
  return { areaKey: key, source: answer.source, attempts: answer.attempts, reused: false };
}

/** A pinned-site record from a described bridge. */
export function siteFrom(bridge, areaKey, radiusM, source) {
  return {
    id: bridge.id, name: bridge.name, lat: bridge.lat, lon: bridge.lon, line: bridge.line, lengthM: bridge.lengthM, listedLengthM: bridge.listedLengthM,
    widthM: bridge.widthM, widthSource: bridge.widthSource, structure: bridge.structure, structureSource: bridge.structureSource, material: bridge.material,
    lanes: bridge.lanes, carries: bridge.carries, ref: bridge.ref, roadName: bridge.roadName,
    tags: { operator: bridge.tags.operator || "", start_date: bridge.tags.start_date || "", maxweight: bridge.tags.maxweight || "", source: bridge.tags.source || "" },
    areaKey, radiusM, source, overrides: {}, pinnedAt: new Date().toISOString(),
  };
}

/** The scene's contents for a pinned site, or null when the site has no map (pinned by hand, or its map was erased). */
export async function worldFor(site) {
  if (!site || !site.areaKey || !site.line) return null;
  const area = await loadArea(site.areaKey);
  if (!area) return null;
  return buildWorld(area.features, { lat: site.lat, lon: site.lon, radiusM: site.radiusM || 1000 });
}

/** The bridges inside a stored area, nearest first to `here`. */
export async function bridgesIn(key, here) {
  const area = await loadArea(key);
  if (!area) return [];
  return withDistance(describeBridges(area.features), here || area.about);
}
