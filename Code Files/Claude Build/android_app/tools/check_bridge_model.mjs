import { bridgeSpec, buildBridge, MEMBER } from "../app/src/main/assets/www/js/bridge-model.js";
const cases = [
  { id: "way/1013418602", name: "Buntun Bridge", lengthM: 1022.3, widthM: 9.6, structure: "truss", carries: "trunk" },
  { id: "x1", name: "girder", lengthM: 28, widthM: 15, structure: "", carries: "secondary" },
  { id: "x2", name: "footbridge", lengthM: 36, widthM: 2.5, structure: "", carries: "footway" },
  { id: "x3", name: "arch small", lengthM: 40, widthM: 8, structure: "arch", carries: "primary" },
  { id: "x4", name: "arch long", lengthM: 140, widthM: 12, structure: "arch", carries: "primary" },
  { id: "x5", name: "suspension", lengthM: 900, widthM: 20, structure: "suspension", carries: "trunk" },
  { id: "x6", name: "cable", lengthM: 420, widthM: 22, structure: "cable-stayed", carries: "trunk" },
  { id: "x7", name: "warren", lengthM: 45, widthM: 7, structure: "truss", carries: "tertiary" },
];
for (const bridge of cases) {
  const spec = bridgeSpec(bridge);
  const built = buildBridge(spec);
  const kinds = {};
  let bad = 0;
  for (let k = 0; k < built.count; k++) {
    const row = built.members.subarray(k * 9, k * 9 + 9);
    if (row.some((v) => !Number.isFinite(v))) bad++;
    const name = Object.keys(MEMBER).find((key) => MEMBER[key] === row[8]);
    kinds[name] = (kinds[name] || 0) + 1;
  }
  console.log(bridge.name, JSON.stringify({ structure: spec.structure, form: spec.form, spans: spec.spans.length, span: +spec.spans[0].toFixed(2),
    clearance: +spec.clearanceM.toFixed(1), carriageway: +spec.carriagewayM.toFixed(2), sidewalk: spec.sidewalkM, hMid: +spec.trussHeightMid.toFixed(2),
    hEnd: +spec.trussHeightEnd.toFixed(2), members: built.count, nodes: built.nodes.length / 3, bad, kinds, notes: spec.notes.length }));
}
