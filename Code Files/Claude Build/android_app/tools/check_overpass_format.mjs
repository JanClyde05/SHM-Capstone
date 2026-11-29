// Checks that an Overpass "out geom" answer is read the same way as an OpenStreetMap API answer.
//   node tools/check_overpass_format.mjs <overpass.json> [osm-api.json]
import { readFileSync } from "node:fs";
import { readOsm, describeBridges, buildWorld } from "../app/src/main/assets/www/js/osm.js";

const [overpassPath, apiPath] = process.argv.slice(2);
const overpass = readOsm(JSON.parse(readFileSync(overpassPath, "utf8")));
const bridges = describeBridges(overpass).sort((a, b) => b.lengthM - a.lengthM);
console.log("overpass:", JSON.stringify({ ways: overpass.ways.length, relations: overpass.relations.length,
  bridges: bridges.slice(0, 4).map((b) => `${b.name} ${b.lengthM} m ${b.widthM} m ${b.structure || "-"} ${b.id}`) }));
if (bridges[0]) {
  const world = buildWorld(overpass, { lat: bridges[0].lat, lon: bridges[0].lon, radiusM: 1400 });
  console.log("world from overpass:", JSON.stringify({ roads: world.roads.length, buildings: world.buildings.length, rings: world.water.rings.length, chains: world.water.chains.length,
    centrelines: world.water.centrelines.length }));
}
if (apiPath) {
  const api = describeBridges(readOsm(JSON.parse(readFileSync(apiPath, "utf8")))).sort((a, b) => b.lengthM - a.lengthM);
  const same = bridges[0] && api[0] && bridges[0].id === api[0].id && Math.abs(bridges[0].lengthM - api[0].lengthM) < 0.2 && bridges[0].widthM === api[0].widthM;
  console.log("same first bridge from both sources:", same, api[0] && `${api[0].name} ${api[0].lengthM} m`);
  process.exit(same ? 0 : 1);
}
