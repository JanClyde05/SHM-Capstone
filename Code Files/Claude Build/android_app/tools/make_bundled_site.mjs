// Makes the map extract that ships inside the app, so the thesis site can be opened with no connection.
//   node tools/make_bundled_site.mjs <raw OpenStreetMap answer.json> <lat> <lon> <radiusM> <bridge id> <out.json> <fetched date> <source note>
// The raw answer is what the OSM API "map" call or an Overpass "out geom" query returns for the area.
import { readFileSync, writeFileSync } from "node:fs";
import { readOsm, packFeatures, unpackFeatures, describeBridges } from "../app/src/main/assets/www/js/osm.js";

const [rawPath, lat, lon, radius, bridgeId, outPath, fetched, sourceNote] = process.argv.slice(2);
const about = { lat: Number(lat), lon: Number(lon), radiusM: Number(radius) };
const packed = packFeatures(readOsm(JSON.parse(readFileSync(rawPath, "utf8"))), about);
packed.about = Object.assign(about, { bridgeId, fetched, source: sourceNote });
const bridge = describeBridges(unpackFeatures(packed)).find((item) => item.id === bridgeId);
if (!bridge) throw new Error("bridge " + bridgeId + " is not in the extract");
writeFileSync(outPath, JSON.stringify(packed));
console.log(JSON.stringify({ out: outPath, bytes: JSON.stringify(packed).length, ways: packed.ways.length, relations: packed.relations.length,
  bridge: { name: bridge.name, lengthM: bridge.lengthM, widthM: bridge.widthM, structure: bridge.structure } }));
