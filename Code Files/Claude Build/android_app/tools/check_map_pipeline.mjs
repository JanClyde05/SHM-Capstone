// Runs the map pipeline of the app (assets/www/js/osm.js) on a saved OpenStreetMap answer, outside the phone.
//   node tools/check_map_pipeline.mjs <raw.json> <lat> <lon> <radiusM> [outDir]
// Prints what was found and writes field.bin (the water grid) and world.json for tools/draw_map_check.py.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { readOsm, describeBridges, buildWorld, waterField, extendValley, packFeatures, unpackFeatures } from "../app/src/main/assets/www/js/osm.js";
import { projector, Path } from "../app/src/main/assets/www/js/geo.js";

const [rawPath, latText, lonText, radiusText, outDir = "."] = process.argv.slice(2);
const site = { lat: Number(latText), lon: Number(lonText), radiusM: Number(radiusText) };
const started = performance.now();
const raw = JSON.parse(readFileSync(rawPath, "utf8"));
const features = readOsm(raw);
const packed = packFeatures(features, site);
const again = unpackFeatures(JSON.parse(JSON.stringify(packed)));
const bridges = describeBridges(again).sort((a, b) => b.lengthM - a.lengthM);
const world = buildWorld(again, site);
const flat = projector(site.lat, site.lon);
const pinned = bridges[0];
const path = new Path(pinned.line.map(([lat, lon]) => flat.toXZ(lat, lon)));
const t0 = performance.now();
const field = waterField(world, path, 512);
extendValley(field, path);
const fieldMs = performance.now() - t0;

console.log(JSON.stringify({
  read: { ways: features.ways.length, relations: features.relations.length, points: features.points.length },
  packedBytes: JSON.stringify(packed).length,
  bridges: bridges.slice(0, 8).map((b) => ({ id: b.id, name: b.name, lengthM: b.lengthM, listed: b.listedLengthM, widthM: b.widthM, widthSource: b.widthSource,
    structure: b.structure, carries: b.carries, lanes: b.lanes, points: b.line.length })),
  world: { roads: world.roads.length, buildings: world.buildings.length, rings: world.water.rings.length, chains: world.water.chains.length,
    centrelines: world.water.centrelines.length, waterNames: world.water.names, places: world.places.map((p) => p.name + " (" + p.kind + ")"),
    estimatedHeights: world.estimatedHeights, taggedHeights: world.taggedHeights, green: world.green.length },
  field: { valleyFrom: field.valleyFrom, overWater: Number(field.overWater.toFixed(3)), anchor: field.anchor, banks: field.banks, fraction: Number(field.fraction.toFixed(4)), ms: Math.round(fieldMs) },
  totalMs: Math.round(performance.now() - started),
}, null, 1));

mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, "field.bin"), Buffer.from(field.depth.buffer));
writeFileSync(join(outDir, "valley.bin"), Buffer.from(field.valley.buffer));
writeFileSync(join(outDir, "world.json"), JSON.stringify({ site, extent: field.extent, size: field.size,
  roads: world.roads.map((r) => ({ kind: r.kind, bridge: r.bridge, pts: r.pts })), buildings: world.buildings.map((b) => b.ring),
  bridge: path.points, chains: world.water.chains, rings: world.water.rings, centrelines: world.water.centrelines.map((c) => c.pts) }));
writeFileSync(join(outDir, "packed.json"), JSON.stringify(packed));
