// The twin: the pinned bridge drawn member by member on its real centre line, standing in a hologram of its
// surroundings (river, banks, roads and building footprints from OpenStreetMap, in metres). The camera is free:
// one finger turns, two fingers move and zoom, and a tap on the deck sets the device station.
// Draw calls: ground 1, roads 1, buildings 1, bridge 1 (instanced), joints 1, markers a few.
// The ripple and the colour that runs along the deck show WHERE the device is and HOW FAST the deck is reported to
// oscillate. It is an illustration: one station cannot measure a mode shape.

import * as THREE from "three";
import { OrbitControls } from "../vendor/OrbitControls.js";
import { Path, projector } from "./geo.js";
import { waterField, extendValley, sampleValley } from "./osm.js";
import { bridgeSpec, buildBridge, spanAt, MEMBER } from "./bridge-model.js";

const BACKGROUND = 0x05090d;
const DECK_Y = 0.35;                 // the road surface of the pinned bridge, just above the surrounding roads

const COMMON = /* glsl */ `
  uniform float uTime, uFogNear, uFogFar, uRadius, uPulse;
  uniform vec3 uFog;
  float fogAmount(float d) { return smoothstep(uFogNear, uFogFar, d); }
  float rimFade(vec2 xz) { return 1.0 - 0.8 * smoothstep(uRadius * 0.78, uRadius * 0.995, length(xz)); }
  float pulseAt(vec2 xz) { return 1.0 - smoothstep(0.0, 26.0, abs(length(xz) - uPulse)); }
`;

// ---------------------------------------------------------------- ground and water
const groundVertex = /* glsl */ `
  attribute float valley;
  varying vec3 vWorld;
  varying float vValley, vDist;
  void main() {
    vValley = valley;
    vec4 world = modelMatrix * vec4(position, 1.0);
    vWorld = world.xyz;
    vec4 mv = viewMatrix * world;
    vDist = -mv.z;
    gl_Position = projectionMatrix * mv;
  }
`;
const groundFragment = /* glsl */ `
  ${COMMON}
  uniform sampler2D uWet;
  uniform float uExtent;
  uniform vec2 uFlow;
  uniform vec3 uLand, uDot, uWater, uWaterLine, uContour;
  varying vec3 vWorld;
  varying float vValley, vDist;
  void main() {
    vec2 xz = vWorld.xz;
    float r = length(xz);
    if (r > uRadius) discard;
    float wet = texture2D(uWet, (xz + uExtent) / (2.0 * uExtent)).r;

    vec2 g = xz / 10.0;
    float px = max(fwidth(g.x), fwidth(g.y));
    float dots = 1.0 - smoothstep(0.1 + px * 0.5, 0.1 + px * 2.0, length(fract(g) - 0.5));
    dots *= 1.0 - smoothstep(0.22, 0.55, px);
    vec2 gCoarse = xz / 50.0;
    float pxCoarse = max(fwidth(gCoarse.x), fwidth(gCoarse.y));
    float dotsCoarse = 1.0 - smoothstep(0.05 + pxCoarse * 0.5, 0.05 + pxCoarse * 2.0, length(fract(gCoarse) - 0.5));
    dotsCoarse *= smoothstep(0.1, 0.4, px) * (1.0 - smoothstep(0.3, 0.7, pxCoarse));

    vec2 g2 = xz / 100.0;
    vec2 l = abs(fract(g2 - 0.5) - 0.5) / fwidth(g2);
    float grid = 1.0 - min(min(l.x, l.y), 1.0);

    float h = vWorld.y / 2.0;
    float contour = 1.0 - min(abs(fract(h - 0.5) - 0.5) / fwidth(h), 1.0);
    contour *= smoothstep(0.03, 0.12, vValley) * (1.0 - smoothstep(0.9, 0.985, vValley));

    vec3 colour = uLand * (1.0 - 0.35 * vValley);
    colour += uDot * (dots * 0.5 + dotsCoarse * 0.5 + grid * 0.13);
    colour += uContour * contour * 0.55;

    float w = smoothstep(0.42, 0.58, wet);
    float a = dot(xz, uFlow), b = dot(xz, vec2(-uFlow.y, uFlow.x));
    float lanes = (b + sin(a * 0.012) * 14.0) / 30.0;                 // one flow line every 30 m, gently meandering
    float lane = floor(lanes);
    float rnd = fract(sin(lane * 91.7) * 43758.5453);
    float across = abs(fract(lanes) - 0.5);
    float lanePx = fwidth(lanes);
    float thread = 1.0 - smoothstep(0.015 + lanePx * 0.6, 0.015 + lanePx * 1.8, across);
    float run = fract(a / (70.0 + 90.0 * rnd) - uTime * (0.05 + 0.06 * rnd) + rnd);
    float dash = smoothstep(0.0, 0.08, run) * (1.0 - smoothstep(0.18, 0.42, run));
    float flow = thread * dash * (1.0 - smoothstep(0.18, 0.5, lanePx));
    vec2 gw = xz / 20.0;
    float pxw = max(fwidth(gw.x), fwidth(gw.y));
    float lattice = (1.0 - smoothstep(0.07 + pxw * 0.5, 0.07 + pxw * 2.0, length(fract(gw) - 0.5))) * (1.0 - smoothstep(0.2, 0.5, pxw));
    vec3 water = uWater + uWaterLine * (flow * 0.6 + lattice * 0.2);
    colour = mix(colour, water, w);
    colour += uWaterLine * (1.0 - smoothstep(0.0, 0.1, abs(wet - 0.5))) * 0.5;

    colour += uDot * pulseAt(xz) * 0.22;
    colour += uDot * smoothstep(uRadius * 0.985, uRadius * 0.993, r) * 0.9;
    colour *= rimFade(xz);
    gl_FragColor = vec4(mix(colour, uFog, fogAmount(vDist) * 0.85), 1.0);
  }
`;

// ---------------------------------------------------------------- roads
const roadVertex = /* glsl */ `
  attribute float across, weight;
  varying float vAcross, vWeight, vDist;
  varying vec2 vXZ;
  void main() {
    vAcross = across;
    vWeight = weight;
    vec4 world = modelMatrix * vec4(position, 1.0);
    vXZ = world.xz;
    vec4 mv = viewMatrix * world;
    vDist = -mv.z;
    gl_Position = projectionMatrix * mv;
  }
`;
const roadFragment = /* glsl */ `
  ${COMMON}
  uniform vec3 uRoad, uRoadLine;
  varying float vAcross, vWeight, vDist;
  varying vec2 vXZ;
  void main() {
    if (length(vXZ) > uRadius) discard;
    float edge = abs(vAcross);
    float aa = fwidth(vAcross);
    float line = smoothstep(1.0 - aa * 2.5, 1.0 - aa * 0.5, edge);
    float centre = (1.0 - smoothstep(aa * 0.5, aa * 2.0, edge)) * step(0.75, vWeight);
    vec3 colour = uRoad * (0.55 + 0.45 * vWeight) + uRoadLine * (line * (0.35 + 0.65 * vWeight) + centre * 0.5);
    colour += uRoadLine * pulseAt(vXZ) * 0.3;
    colour *= rimFade(vXZ);
    gl_FragColor = vec4(mix(colour, uFog, fogAmount(vDist) * 0.85), 1.0);
  }
`;

// ---------------------------------------------------------------- buildings
const buildingVertex = /* glsl */ `
  attribute vec4 edge;
  attribute float rise;
  varying vec4 vEdge;
  varying float vRise, vDist;
  varying vec2 vXZ;
  void main() {
    vEdge = edge;
    vRise = rise;
    vec4 world = modelMatrix * vec4(position, 1.0);
    vXZ = world.xz;
    vec4 mv = viewMatrix * world;
    vDist = -mv.z;
    gl_Position = projectionMatrix * mv;
  }
`;
const buildingFragment = /* glsl */ `
  ${COMMON}
  uniform vec3 uFillLow, uFillHigh, uLine;
  varying vec4 vEdge;
  varying float vRise, vDist;
  varying vec2 vXZ;
  void main() {
    float d = min(min(vEdge.x, vEdge.y), min(vEdge.z, vEdge.w));
    float aa = fwidth(d) + 1e-4;
    float line = 1.0 - smoothstep(aa * 0.6, aa * 1.9, d);
    vec3 colour = mix(uFillLow, uFillHigh, clamp(vRise, 0.0, 1.0));
    colour = mix(colour, uLine, line * 0.85);
    colour += uLine * pulseAt(vXZ) * 0.35;
    colour *= rimFade(vXZ);
    gl_FragColor = vec4(mix(colour, uFog, fogAmount(vDist) * 0.8), 1.0);
  }
`;

// ---------------------------------------------------------------- the bridge (instanced boxes)
const MOTION = /* glsl */ `
  uniform float uActivity, uShownHz, uSpan0, uSpan1, uStationS, uSwing;
  float spanShape(float s) {
    float inside = step(uSpan0, s) * step(s, uSpan1);
    return inside * sin(3.14159265 * clamp((s - uSpan0) / max(uSpan1 - uSpan0, 1.0), 0.0, 1.0));
  }
  float lift(float s) { return uActivity * uSwing * spanShape(s) * sin(6.2831853 * uShownHz * uTime); }
  float heatAt(float s) {
    float away = abs(s - uStationS);
    float ripple = 0.6 + 0.4 * sin(6.2831853 * uShownHz * uTime - away * 0.21);
    return uActivity * (exp(-away / 46.0) * ripple + 0.35 * spanShape(s));
  }
`;
const bridgeVertex = /* glsl */ `
  uniform float uTime;
  ${MOTION}
  attribute vec2 aAlong;
  attribute float aKind;
  varying vec2 vUv, vFace;
  varying float vKind, vHeat, vDist, vAlong, vShade;
  void main() {
    vec3 scale = vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz));
    vFace = abs(normal.x) > 0.5 ? scale.zy : (abs(normal.y) > 0.5 ? scale.xz : scale.xy);
    vUv = uv;
    vKind = aKind;
    float s = mix(aAlong.x, aAlong.y, position.x + 0.5);
    vAlong = s;
    float still = step(5.5, aKind) * step(aKind, 6.5);
    vec4 world = modelMatrix * instanceMatrix * vec4(position, 1.0);
    world.y += (1.0 - still) * lift(s);
    vHeat = (1.0 - still) * heatAt(s);
    vec3 n = normalize(mat3(instanceMatrix) * (normal / scale));
    vShade = 0.42 + 0.58 * max(dot(n, normalize(vec3(0.35, 0.85, 0.4))), 0.0);
    vec4 mv = viewMatrix * world;
    vDist = -mv.z;
    gl_Position = projectionMatrix * mv;
  }
`;
const bridgeFragment = /* glsl */ `
  ${COMMON}
  uniform vec3 uGreen, uGreenFill, uSteelFill, uConcrete, uConcreteLine, uWarm, uHot, uMark;
  uniform float uScan, uLength;
  varying vec2 vUv, vFace;
  varying float vKind, vHeat, vDist, vAlong, vShade;
  void main() {
    vec2 toEdge = min(vUv, 1.0 - vUv) * vFace;
    float d = min(toEdge.x, toEdge.y);
    float aa = fwidth(d) + 1e-4;
    float line = 1.0 - smoothstep(aa * 0.7, aa * 2.1, d);
    vec3 fill = uSteelFill, edge = uGreen;
    float glow = 0.9;
    if (vKind < 0.5) { fill = uGreenFill; edge = uGreen; glow = 0.75; }                 // deck
    else if (vKind < 2.5) { fill = uSteelFill; edge = uGreen; glow = 1.0; }             // chords and web
    else if (vKind < 4.5) { fill = uSteelFill * 0.85; edge = uGreen * 0.8; glow = 0.8; } // bracing and floor
    else if (vKind < 5.5) { fill = uSteelFill; edge = uGreen * 0.9; glow = 0.9; }       // railing
    else if (vKind < 6.5) { fill = uConcrete; edge = uConcreteLine; glow = 0.7; }       // piers
    else if (vKind < 7.5) { fill = uGreen * 0.5; edge = uGreen; glow = 1.0; }           // cables
    else { fill = uMark; edge = uMark; glow = 1.0; }                                    // road markings
    vec3 colour = mix(fill * vShade, edge, line * glow);
    float heat = clamp(vHeat, 0.0, 1.4);
    vec3 warm = mix(uWarm, uHot, clamp(heat * 1.5 - 0.55, 0.0, 1.0));
    colour = mix(colour, warm * (0.55 + 0.45 * line + 0.25 * vShade), clamp(heat * 1.25, 0.0, 0.92));
    float sweep = 1.0 - smoothstep(0.0, 9.0, abs(vAlong - uScan * uLength));
    colour += edge * sweep * 0.35;
    gl_FragColor = vec4(mix(colour, uFog, fogAmount(vDist) * 0.7), 1.0);
  }
`;
const jointVertex = /* glsl */ `
  uniform float uTime, uPixel;
  ${MOTION}
  attribute float along;
  varying float vHeat;
  void main() {
    vec4 world = modelMatrix * vec4(position, 1.0);
    world.y += lift(along);
    vHeat = heatAt(along);
    vec4 mv = viewMatrix * world;
    gl_PointSize = clamp(uPixel * 150.0 / max(-mv.z, 1.0), 1.2 * uPixel, 5.0 * uPixel);
    gl_Position = projectionMatrix * mv;
  }
`;
const jointFragment = /* glsl */ `
  uniform vec3 uGreen, uWarm;
  varying float vHeat;
  void main() {
    vec2 c = gl_PointCoord - 0.5;
    float fall = 1.0 - smoothstep(0.0, 0.25, dot(c, c));
    gl_FragColor = vec4(mix(uGreen, uWarm, clamp(vHeat * 1.4, 0.0, 1.0)), fall * 0.75);
  }
`;

const ROAD_WEIGHT = { motorway: 1, trunk: 1, primary: 0.95, secondary: 0.85, tertiary: 0.75, unclassified: 0.5, residential: 0.45, living_street: 0.4,
  service: 0.3, track: 0.22, pedestrian: 0.3, footway: 0.18, path: 0.15, cycleway: 0.2, steps: 0.15, construction: 0.3 };

function dispose(object) {
  object.traverse((node) => {
    if (node.geometry) node.geometry.dispose();
    if (node.material) {
      for (const material of Array.isArray(node.material) ? node.material : [node.material]) {
        for (const value of Object.values(material.uniforms || {})) if (value && value.value && value.value.isTexture) value.value.dispose();
        material.dispose();
      }
    }
  });
}

export class Twin {
  constructor(canvas, { onPlace, labels } = {}) {
    this.canvas = canvas;
    this.onPlace = onPlace;
    this.labelLayer = labels || null;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: "high-performance" });
    this.renderer.setClearColor(BACKGROUND, 1);
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(46, 1, 1, 14000);
    this.camera.position.set(260, 220, 420);
    this.controls = new OrbitControls(this.camera, canvas);
    Object.assign(this.controls, { enableDamping: true, dampingFactor: 0.085, rotateSpeed: 0.55, zoomSpeed: 0.9, panSpeed: 0.95, screenSpacePanning: false,
      minDistance: 4, maxDistance: 6000, minPolarAngle: 0.02, maxPolarAngle: Math.PI * 0.6 });
    this.controls.touches = { ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_PAN };
    this.controls.addEventListener("start", () => { this.flight = null; this.touched = performance.now(); });

    this.shared = {
      uTime: { value: 0 }, uFog: { value: new THREE.Color(BACKGROUND) }, uFogNear: { value: 900 }, uFogFar: { value: 5200 }, uRadius: { value: 1500 }, uPulse: { value: -100 },
    };
    this.motion = {
      uActivity: { value: 0 }, uShownHz: { value: 2.4 }, uSpan0: { value: 0 }, uSpan1: { value: 1 }, uStationS: { value: 0 }, uSwing: { value: 0.3 },
    };
    this.palette = {
      uGreen: { value: new THREE.Color("#7dffa0") }, uGreenFill: { value: new THREE.Color("#0e2a22") }, uSteelFill: { value: new THREE.Color("#10302a") },
      uConcrete: { value: new THREE.Color("#12222b") }, uConcreteLine: { value: new THREE.Color("#5fc9d6") }, uWarm: { value: new THREE.Color("#ffb45c") },
      uHot: { value: new THREE.Color("#ff4f3f") }, uMark: { value: new THREE.Color("#c8ffd8") },
    };
    this.world = new THREE.Group();
    this.scene.add(this.world);
    this.markers = new THREE.Group();
    this.scene.add(this.markers);
    this.layers = { ground: null, roads: null, buildings: null, bridge: null, joints: null };
    this.tier = (navigator.hardwareConcurrency || 4) >= 6 ? 2 : 1;
    this.pixelRatio = Math.min(window.devicePixelRatio || 1, this.tier === 2 ? 2 : 1.5);
    this.running = false;
    this.wanted = false;
    this.target = { activity: 0, hz: 2.4 };
    this.station = { u: 0.5, v: 0 };
    this.otherStations = [];
    this.frameTimes = [];
    this.info = null;
    this.labels = [];
    this.insets = { top: 0, bottom: 0 };
    this.last = performance.now();
    this.frame = this.frame.bind(this);
    this.resize = this.resize.bind(this);
    window.addEventListener("resize", this.resize);
    document.addEventListener("visibilitychange", () => (document.hidden ? this.stop() : this.wanted && this.start()));
    this.attachTap();
    this.resize();
  }

  // ---------------------------------------------------------------- building the scene
  /**
   * Builds the scene. `site` is the pinned bridge ({line: [[lat, lon]...], lengthM, widthM, structure, ...}); `world`
   * is what osm.buildWorld made about the same origin, or null for a bridge pinned by hand. Returns what was drawn.
   */
  setScene(site, world, overrides = {}) {
    for (const key of Object.keys(this.layers)) {
      if (!this.layers[key]) continue;
      this.world.remove(this.layers[key]);
      dispose(this.layers[key]);
      this.layers[key] = null;
    }
    const started = performance.now();
    const spec = bridgeSpec(site, overrides);
    let pathPoints;
    if (world && site.line && site.line.length > 1) {
      const flat = projector(world.origin.lat, world.origin.lon);
      pathPoints = site.line.map(([lat, lon]) => flat.toXZ(lat, lon));
    } else {
      pathPoints = [[-spec.lengthM / 2, 0], [spec.lengthM / 2, 0]];
    }
    const path = new Path(pathPoints);
    spec.lengthM = path.length;
    const total = spec.spans.reduce((sum, value) => sum + value, 0);
    spec.spans = spec.spans.map((value) => (value * path.length) / total);
    const radius = world ? world.radiusM : Math.max(260, path.length * 0.85);
    const scene = world || { radiusM: radius, roads: [], rails: [], buildings: [], places: [], water: { rings: [], chains: [], centrelines: [], names: [] }, green: [] };
    const field = extendValley(waterField(scene, path, this.tier === 2 ? 512 : 384), path);
    const floor = DECK_Y - spec.clearanceM;
    const groundAt = (x, z) => {
      const v = sampleValley(field, x, z);
      const eased = v * v * (3 - 2 * v);
      return floor * eased;
    };
    this.path = path;
    this.spec = spec;
    this.field = field;
    this.groundAt = groundAt;
    this.radius = radius;
    this.shared.uRadius.value = radius;
    this.shared.uFogNear.value = radius * 0.9;
    this.shared.uFogFar.value = radius * 4.2;
    this.controls.maxDistance = radius * 3.4;

    const built = buildBridge(spec);
    this.built = built;
    this.layers.ground = this.makeGround(field, groundAt, scene, path);
    this.layers.roads = scene.roads.length ? this.makeRoads(scene, path, groundAt) : null;         // an empty layer would only draw a warning
    this.layers.buildings = scene.buildings.length ? this.makeBuildings(scene, groundAt) : null;
    this.layers.bridge = this.makeBridge(built, path);
    this.layers.joints = built.nodes.length ? this.makeJoints(built, path) : null;
    for (const layer of Object.values(this.layers)) if (layer) this.world.add(layer);
    this.makePickRibbon(path, spec);
    this.makeLabels(site, scene, path);
    this.setStation(this.station.u, this.station.v);
    this.setStations(this.otherStations);
    this.view("home", false);
    this.info = {
      members: built.count, spans: spec.spans.length, spanM: spec.spans[0], structure: spec.structure, form: spec.form, radiusM: radius,
      buildings: scene.buildings.length, roads: scene.roads.length, waterFrom: field.anchor, valleyFrom: field.valleyFrom, overWater: field.overWater,
      estimatedHeights: scene.estimatedHeights || 0, notes: spec.notes, profile: spec.profile, buildMs: Math.round(performance.now() - started),
      clearanceM: spec.clearanceM, mapped: !!world, spanSource: spec.spanSource,
    };
    this.renderOnce();
    return this.info;
  }

  makeGround(field, groundAt, scene, path) {
    const extent = field.extent;
    const cells = this.tier === 2 ? 200 : 150;
    const geometry = new THREE.PlaneGeometry(2 * extent, 2 * extent, cells, cells);
    geometry.rotateX(-Math.PI / 2);
    const position = geometry.attributes.position;
    const valley = new Float32Array(position.count);
    for (let k = 0; k < position.count; k++) {
      const x = position.getX(k), z = position.getZ(k);
      const v = sampleValley(field, x, z);
      valley[k] = v;
      position.setY(k, groundAt(x, z));
    }
    geometry.setAttribute("valley", new THREE.BufferAttribute(valley, 1));
    const bytes = new Uint8Array(field.size * field.size);
    for (let k = 0; k < bytes.length; k++) bytes[k] = Math.round(Math.min(1, Math.max(0, field.depth[k])) * 255);
    const wet = new THREE.DataTexture(bytes, field.size, field.size, THREE.RedFormat, THREE.UnsignedByteType);
    wet.magFilter = wet.minFilter = THREE.LinearFilter;
    wet.needsUpdate = true;
    let flow = [0, 1];
    const river = scene.water.centrelines.filter((line) => line.kind === "river" && line.pts.length > 1).sort((a, b) => b.pts.length - a.pts.length)[0];
    if (river) {
      const a = river.pts[0], b = river.pts[river.pts.length - 1];
      const size = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      flow = [(b[0] - a[0]) / size, (b[1] - a[1]) / size];
    } else {
      const mid = path.at(path.length / 2);
      flow = [mid.nx, mid.nz];
    }
    const material = new THREE.ShaderMaterial({
      vertexShader: groundVertex, fragmentShader: groundFragment,
      uniforms: Object.assign({ uWet: { value: wet }, uExtent: { value: extent }, uFlow: { value: new THREE.Vector2(flow[0], flow[1]) },
        uLand: { value: new THREE.Color("#071218") }, uDot: { value: new THREE.Color("#2f7f86") }, uWater: { value: new THREE.Color("#07202c") },
        uWaterLine: { value: new THREE.Color("#3fb8d8") }, uContour: { value: new THREE.Color("#2a8c8f") } }, this.shared),
    });
    const mesh = new THREE.Mesh(geometry, material);
    mesh.renderOrder = 0;
    return mesh;
  }

  makeRoads(scene, path, groundAt) {
    const positions = [], across = [], weight = [], indices = [];
    const onBridge = (points) => points.every(([x, z]) => {
      const at = path.project(x, z);
      return at.gap < 7 && at.s > -1 && at.s < path.length + 1;
    });
    for (const road of scene.roads) {
      if (road.tunnel || (road.bridge && onBridge(road.pts))) continue;
      const fine = [];
      for (let k = 0; k < road.pts.length; k++) {
        const a = road.pts[k];
        fine.push(a);
        const b = road.pts[k + 1];
        if (!b) continue;
        const pieces = Math.min(40, Math.floor(Math.hypot(b[0] - a[0], b[1] - a[1]) / 22));
        for (let p = 1; p <= pieces; p++) fine.push([a[0] + ((b[0] - a[0]) * p) / (pieces + 1), a[1] + ((b[1] - a[1]) * p) / (pieces + 1)]);
      }
      const half = Math.max(1.2, road.width / 2);
      const w = ROAD_WEIGHT[road.kind] || 0.3;
      const base = positions.length / 3;
      for (let k = 0; k < fine.length; k++) {
        const before = fine[Math.max(0, k - 1)], after = fine[Math.min(fine.length - 1, k + 1)];
        const dx = after[0] - before[0], dz = after[1] - before[1];
        const size = Math.hypot(dx, dz) || 1;
        const nx = -dz / size, nz = dx / size;
        const y = (road.bridge ? 0 : groundAt(fine[k][0], fine[k][1])) + 0.12 + w * 0.06;
        positions.push(fine[k][0] - nx * half, y, fine[k][1] - nz * half, fine[k][0] + nx * half, y, fine[k][1] + nz * half);
        across.push(-1, 1);
        weight.push(w, w);
        if (k) {
          const i = base + k * 2;
          indices.push(i - 2, i - 1, i, i - 1, i + 1, i);
        }
      }
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    geometry.setAttribute("across", new THREE.Float32BufferAttribute(across, 1));
    geometry.setAttribute("weight", new THREE.Float32BufferAttribute(weight, 1));
    geometry.setIndex(indices);
    const material = new THREE.ShaderMaterial({ vertexShader: roadVertex, fragmentShader: roadFragment, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
      uniforms: Object.assign({ uRoad: { value: new THREE.Color("#0d1d24") }, uRoadLine: { value: new THREE.Color("#58c7c9") } }, this.shared) });
    const mesh = new THREE.Mesh(geometry, material);
    mesh.renderOrder = 1;
    return mesh;
  }

  makeBuildings(scene, groundAt) {
    const positions = [], edge = [], rise = [], indices = [];
    const FAR = 1e3;
    for (const building of scene.buildings) {
      const ring = building.ring;
      let base = Infinity;
      for (const [x, z] of ring) base = Math.min(base, groundAt(x, z));
      const top = base + building.height;
      for (let k = 0; k < ring.length; k++) {
        const a = ring[k], b = ring[(k + 1) % ring.length];
        const span = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (span < 0.05) continue;
        const i = positions.length / 3;
        positions.push(a[0], base, a[1], b[0], base, b[1], b[0], top, b[1], a[0], top, a[1]);
        edge.push(0, span, 0, building.height, span, 0, 0, building.height, span, 0, building.height, 0, 0, span, building.height, 0);
        rise.push(0, 0, 0.8, 0.8);
        indices.push(i, i + 1, i + 2, i, i + 2, i + 3);
      }
      const contour = ring.map(([x, z]) => new THREE.Vector2(x, z));
      const faces = THREE.ShapeUtils.triangulateShape(contour, []);
      const i = positions.length / 3;
      for (const [x, z] of ring) {
        positions.push(x, top, z);
        edge.push(FAR, FAR, FAR, FAR);
        rise.push(1);
      }
      for (const face of faces) indices.push(i + face[0], i + face[1], i + face[2]);
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    geometry.setAttribute("edge", new THREE.Float32BufferAttribute(edge, 4));
    geometry.setAttribute("rise", new THREE.Float32BufferAttribute(rise, 1));
    geometry.setIndex(indices);
    const material = new THREE.ShaderMaterial({ vertexShader: buildingVertex, fragmentShader: buildingFragment, side: THREE.DoubleSide,
      uniforms: Object.assign({ uFillLow: { value: new THREE.Color("#081a20") }, uFillHigh: { value: new THREE.Color("#10333a") }, uLine: { value: new THREE.Color("#5fd6d9") } }, this.shared) });
    const mesh = new THREE.Mesh(geometry, material);
    mesh.renderOrder = 2;
    return mesh;
  }

  makeBridge(built, path) {
    const count = built.count;
    const geometry = new THREE.BoxGeometry(1, 1, 1);
    const along = new Float32Array(count * 2), kind = new Float32Array(count);
    const material = new THREE.ShaderMaterial({ vertexShader: bridgeVertex, fragmentShader: bridgeFragment,
      uniforms: Object.assign({ uScan: { value: 0 }, uLength: { value: path.length } }, this.shared, this.motion, this.palette) });
    const mesh = new THREE.InstancedMesh(geometry, material, count);
    const matrix = new THREE.Matrix4();
    const xAxis = new THREE.Vector3(), yAxis = new THREE.Vector3(), zAxis = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    const data = built.members;
    for (let k = 0; k < count; k++) {
      const o = k * 9;
      const a = path.place(data[o], data[o + 1], data[o + 2] + DECK_Y);
      const b = path.place(data[o + 3], data[o + 4], data[o + 5] + DECK_Y);
      xAxis.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      const length = xAxis.length() || 0.01;
      xAxis.divideScalar(length);
      if (Math.abs(xAxis.y) > 0.999) {
        const at = path.at(data[o]);
        zAxis.set(at.nx, 0, at.nz);                       // an upright member: "across" stays across the bridge
      } else {
        zAxis.crossVectors(xAxis, up).normalize();
      }
      yAxis.crossVectors(zAxis, xAxis).normalize();
      const across = data[o + 6], tall = data[o + 7];
      matrix.set(
        xAxis.x * length, yAxis.x * tall, zAxis.x * across, (a[0] + b[0]) / 2,
        xAxis.y * length, yAxis.y * tall, zAxis.y * across, (a[1] + b[1]) / 2,
        xAxis.z * length, yAxis.z * tall, zAxis.z * across, (a[2] + b[2]) / 2,
        0, 0, 0, 1);
      mesh.setMatrixAt(k, matrix);
      along[k * 2] = data[o];
      along[k * 2 + 1] = data[o + 3];
      kind[k] = data[o + 8];
    }
    geometry.setAttribute("aAlong", new THREE.InstancedBufferAttribute(along, 2));
    geometry.setAttribute("aKind", new THREE.InstancedBufferAttribute(kind, 1));
    mesh.instanceMatrix.needsUpdate = true;
    mesh.frustumCulled = false;
    mesh.renderOrder = 3;
    return mesh;
  }

  makeJoints(built, path) {
    const count = built.nodes.length / 3;
    const positions = new Float32Array(count * 3), along = new Float32Array(count);
    for (let k = 0; k < count; k++) {
      const p = path.place(built.nodes[k * 3], built.nodes[k * 3 + 1], built.nodes[k * 3 + 2] + DECK_Y);
      positions.set(p, k * 3);
      along[k] = built.nodes[k * 3];
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute("along", new THREE.BufferAttribute(along, 1));
    const material = new THREE.ShaderMaterial({ vertexShader: jointVertex, fragmentShader: jointFragment, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      uniforms: Object.assign({ uPixel: { value: this.pixelRatio } }, this.shared, this.motion, this.palette) });
    const points = new THREE.Points(geometry, material);
    points.frustumCulled = false;
    points.renderOrder = 4;
    return points;
  }

  makePickRibbon(path, spec) {
    if (this.pick) {
      this.scene.remove(this.pick);
      this.pick.geometry.dispose();
    }
    const steps = Math.max(2, Math.round(path.length / 20));
    const positions = [], indices = [];
    const half = spec.widthM / 2 + 0.6;
    for (let k = 0; k <= steps; k++) {
      const s = (path.length * k) / steps;
      positions.push(...path.place(s, -half, DECK_Y + 0.05), ...path.place(s, half, DECK_Y + 0.05));
      if (k) indices.push(k * 2 - 2, k * 2 - 1, k * 2, k * 2 - 1, k * 2 + 1, k * 2);
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    geometry.setIndex(indices);
    this.pick = new THREE.Mesh(geometry, new THREE.MeshBasicMaterial({ visible: false, side: THREE.DoubleSide }));
    this.scene.add(this.pick);
  }

  // ---------------------------------------------------------------- labels (plain HTML laid over the canvas)
  makeLabels(site, scene, path) {
    this.labels = [];
    if (!this.labelLayer) return;
    this.labelLayer.textContent = "";
    const add = (text, x, y, z, kind) => {
      const node = document.createElement("span");
      node.className = "label3d " + kind;
      node.textContent = text;
      this.labelLayer.append(node);
      this.labels.push({ node, at: new THREE.Vector3(x, y, z), kind });
    };
    const mid = path.at(path.length / 2);
    const top = this.spec.structure === "truss" ? this.spec.trussHeightMid + 6 : 10;
    add(site.name || "Bridge", mid.x, DECK_Y + top, mid.z, "bridge");
    const start = path.at(0), end = path.at(path.length);
    add("0 m", start.x, DECK_Y + 3, start.z, "end");
    add(Math.round(path.length) + " m", end.x, DECK_Y + 3, end.z, "end");
    for (const name of scene.water.names.slice(0, 1)) {
      const line = scene.water.centrelines.filter((item) => item.name === name).sort((a, b) => b.pts.length - a.pts.length)[0];
      if (!line) continue;
      let best = line.pts[0], gap = -1;
      for (const point of line.pts) {
        const away = path.project(point[0], point[1]).gap;
        if (Math.hypot(point[0], point[1]) < this.radius * 0.8 && away > gap && away < this.radius * 0.5) {
          gap = away;
          best = point;
        }
      }
      add(name, best[0], this.groundAt(best[0], best[1]) + 2, best[1], "water");
    }
    for (const place of scene.places.slice(0, 6)) {
      if (Math.hypot(place.x, place.z) > this.radius * 0.95) continue;
      add(place.name, place.x, 18, place.z, "place");
    }
    add("N", 0, 4, -this.radius * 0.93, "north");
  }

  placeLabels() {
    if (!this.labels.length) return;
    const width = this.canvas.clientWidth, height = this.canvas.clientHeight;
    const v = new THREE.Vector3();
    for (const label of this.labels) {
      v.copy(label.at).project(this.camera);
      const visible = v.z > -1 && v.z < 1 && Math.abs(v.x) < 1.05 && Math.abs(v.y) < 1.05;
      label.node.style.display = visible ? "block" : "none";
      if (visible) label.node.style.transform = `translate(-50%, -50%) translate(${((v.x + 1) / 2 * width).toFixed(1)}px, ${((1 - v.y) / 2 * height).toFixed(1)}px)`;
    }
  }

  // ---------------------------------------------------------------- station markers
  stationPoint(u, v) {
    const s = Math.min(1, Math.max(0, u)) * this.path.length;
    const t = Math.min(1, Math.max(-1, v)) * (this.spec.carriagewayM / 2 - 0.5);
    return { s, t, at: new THREE.Vector3(...this.path.place(s, t, DECK_Y + 0.02)) };
  }

  makeMarker(colour, tall) {
    const group = new THREE.Group();
    const material = new THREE.LineBasicMaterial({ color: colour, transparent: true, opacity: 0.95 });
    const box = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1.1, 0.35, 0.8)), material);
    box.position.y = 0.2;
    const circle = Array.from({ length: 49 }, (_, k) => new THREE.Vector3(Math.cos((k / 48) * 6.2832), 0.03, Math.sin((k / 48) * 6.2832)));
    const ring = new THREE.Line(new THREE.BufferGeometry().setFromPoints(circle), material.clone());
    const mast = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0.4, 0), new THREE.Vector3(0, tall, 0)]), material.clone());
    mast.material.opacity = 0.55;
    const head = new THREE.Mesh(new THREE.OctahedronGeometry(0.9), new THREE.MeshBasicMaterial({ color: colour, wireframe: true }));
    head.position.y = tall;
    group.add(box, ring, mast, head);
    group.userData = { ring, head };
    return group;
  }

  setStation(u, v) {
    this.station = { u, v };
    if (!this.path) return;
    const point = this.stationPoint(u, v);
    if (!this.marker) {
      this.marker = this.makeMarker(0xffb45c, 16);
      this.scene.add(this.marker);
    }
    this.marker.position.copy(point.at);
    const span = spanAt(this.built.spans, point.s);
    this.motion.uStationS.value = point.s;
    this.motion.uSpan0.value = span.s0;
    this.motion.uSpan1.value = span.s1;
    this.activeSpan = span;
    this.renderOnce();
  }

  /** Other stations that hold records: [{u, v, label}] */
  setStations(list) {
    this.otherStations = list || [];
    while (this.markers.children.length) {
      const child = this.markers.children.pop();
      dispose(child);
    }
    if (!this.path) return;
    for (const item of this.otherStations) {
      const marker = this.makeMarker(0x75e5e3, 9);
      marker.position.copy(this.stationPoint(item.u, item.v).at);
      marker.scale.setScalar(0.8);
      this.markers.add(marker);
    }
    this.renderOnce();
  }

  setActivity(level, hz) {
    this.target.activity = level;
    if (Number.isFinite(hz) && hz > 0) this.target.hz = hz;
  }

  setLayer(name, on) {
    if (this.layers[name]) this.layers[name].visible = on;
    if (name === "labels" && this.labelLayer) this.labelLayer.style.visibility = on ? "visible" : "hidden";
    this.renderOnce();
  }

  // ---------------------------------------------------------------- camera
  /** Flies to a named view: home (the whole bridge), top, side (the span in elevation), deck, station. */
  view(name, animate = true) {
    if (!this.path) return;
    const L = this.path.length;
    const mid = this.path.at(L / 2);
    const station = this.stationPoint(this.station.u, this.station.v);
    const here = this.path.at(station.s);
    const span = this.activeSpan || { s0: 0, s1: L };
    const spanMid = this.path.at((span.s0 + span.s1) / 2);
    const tall = this.spec.structure === "truss" ? this.spec.trussHeightMid : 3;
    const point = (s, y) => new THREE.Vector3(...this.path.place(s, 0, DECK_Y + y));
    const portrait = this.camera.aspect < 0.85;
    const aim = (centre, angle, lift) => {                       // unit vector from the target toward the camera
      const flat = new THREE.Vector3(centre.nx * Math.cos(angle) - centre.tx * Math.sin(angle), 0, centre.nz * Math.cos(angle) - centre.tz * Math.sin(angle));
      return flat.multiplyScalar(Math.cos(lift)).setY(Math.sin(lift)).normalize();
    };
    let target, position;
    if (name === "top") {
      target = new THREE.Vector3(mid.x, 0, mid.z);
      const along = portrait ? new THREE.Vector3(mid.tx, 0, mid.tz) : new THREE.Vector3(mid.nx, 0, mid.nz);
      const direction = new THREE.Vector3(0, 1, 0).addScaledVector(along, 0.012).normalize();        // the bridge runs up the screen on a phone held upright
      position = target.clone().addScaledVector(direction, this.fitDistance(target, direction, [point(0, 0), point(L, 0)]));
    } else if (name === "side") {
      target = new THREE.Vector3(spanMid.x, DECK_Y + tall * 0.25, spanMid.z);
      const direction = aim(spanMid, 0, 0.06);
      position = target.clone().addScaledVector(direction, this.fitDistance(target, direction, [point(span.s0 - 4, 0), point(span.s1 + 4, 0), point((span.s0 + span.s1) / 2, tall + 2), point(span.s0, -this.spec.clearanceM)]));
    } else if (name === "deck") {
      target = new THREE.Vector3(...this.path.place(Math.min(L, station.s + 60), 0, DECK_Y + 1.6));
      position = new THREE.Vector3(...this.path.place(Math.max(0, station.s - 16), 0, DECK_Y + 1.7));
    } else if (name === "station" || name === "span") {
      target = new THREE.Vector3(here.x, DECK_Y + tall * 0.3, here.z);
      const direction = aim(here, portrait ? 0.95 : 0.6, 0.36);
      position = target.clone().addScaledVector(direction, this.fitDistance(target, direction, [point(span.s0, 0), point(span.s1, 0), point((span.s0 + span.s1) / 2, tall + 1)]));
    } else {
      target = new THREE.Vector3(mid.x, DECK_Y - this.spec.clearanceM * 0.3, mid.z);
      const direction = aim(mid, portrait ? 1.02 : 0.62, portrait ? 0.34 : 0.42);
      const reach = Math.max(L / 2, 75);                         // a short bridge is shown with some of its surroundings
      position = target.clone().addScaledVector(direction, this.fitDistance(target, direction, [point(L / 2 - reach, 0), point(L / 2 + reach, 0), point(L / 2, tall + 4)]));
    }
    if (!animate) {
      this.camera.position.copy(position);
      this.controls.target.copy(target);
      this.controls.update();
      this.flight = null;
    } else {
      this.flight = { from: this.camera.position.clone(), to: position, targetFrom: this.controls.target.clone(), targetTo: target, started: performance.now(), length: 900 };
    }
    this.renderOnce();
  }

  /** Pixels at the top and bottom of the canvas that the interface covers; the picture is centred in what is left. */
  setInsets(top, bottom) {
    if (this.insets.top === top && this.insets.bottom === bottom) return;
    this.insets = { top, bottom };
    this.resize();
  }

  /** The distance from `target`, along `direction`, at which all `points` fit in the free part of the picture. */
  fitDistance(target, direction, points) {
    const probe = this.camera.clone();
    const height = this.canvas.clientHeight || 1;
    const top = 1 - (2 * this.insets.top) / height - 0.08 + (this.insets.bottom - this.insets.top) / height;
    const bottom = -1 + (2 * this.insets.bottom) / height + 0.08 + (this.insets.bottom - this.insets.top) / height;
    const v = new THREE.Vector3();
    let near = 8, far = Math.max(600, this.radius * 6);
    for (let k = 0; k < 22; k++) {
      const distance = (near + far) / 2;
      probe.position.copy(target).addScaledVector(direction, distance);
      probe.lookAt(target);
      probe.updateMatrixWorld();
      const fits = points.every((point) => {
        v.copy(point).project(probe);
        return v.z < 1 && Math.abs(v.x) < 0.9 && v.y < top && v.y > bottom;
      });
      if (fits) far = distance;
      else near = distance;
    }
    return far;
  }

  attachTap() {
    let down = null;
    this.canvas.addEventListener("pointerdown", (event) => {
      down = { x: event.clientX, y: event.clientY, at: performance.now(), id: event.pointerId, many: false };
    });
    this.canvas.addEventListener("pointermove", (event) => {
      if (down && event.pointerId !== down.id) down.many = true;
    });
    this.canvas.addEventListener("pointerup", (event) => {
      if (!down || event.pointerId !== down.id) return;
      const moved = Math.hypot(event.clientX - down.x, event.clientY - down.y);
      const quick = performance.now() - down.at < 420;
      const many = down.many;
      down = null;
      if (moved > 9 || !quick || many || !this.pick || !this.onPlace) return;
      const rect = this.canvas.getBoundingClientRect();
      const pointer = new THREE.Vector2(((event.clientX - rect.left) / rect.width) * 2 - 1, -((event.clientY - rect.top) / rect.height) * 2 + 1);
      const ray = new THREE.Raycaster();
      ray.setFromCamera(pointer, this.camera);
      const hit = ray.intersectObject(this.pick, false)[0];
      if (!hit) return;
      const at = this.path.project(hit.point.x, hit.point.z);
      const reach = this.spec.carriagewayM / 2 - 0.5;
      const v = Math.min(1, Math.max(-1, at.t / (reach || 1)));
      this.onPlace(Math.min(1, Math.max(0, at.s / this.path.length)), Math.abs(v) < 0.34 ? 0 : v > 0 ? 1 : -1);
    });
  }

  // ---------------------------------------------------------------- frames
  resize() {
    const width = this.canvas.clientWidth || window.innerWidth, height = this.canvas.clientHeight || window.innerHeight;
    this.renderer.setPixelRatio(this.pixelRatio);
    this.renderer.setSize(width, height, false);
    const shift = Math.round((this.insets.bottom - this.insets.top) / 2);
    if (shift) this.camera.setViewOffset(width, height, 0, shift, width, height);
    else this.camera.clearViewOffset();
    this.camera.aspect = width / Math.max(1, height);
    this.camera.updateProjectionMatrix();
    if (this.layers.joints) this.layers.joints.material.uniforms.uPixel.value = this.pixelRatio;
    this.renderOnce();
  }

  start() {
    this.wanted = true;
    if (this.running || document.hidden) return;
    this.running = true;
    this.last = performance.now();
    requestAnimationFrame(this.frame);
  }

  pause() {
    this.wanted = false;
    this.stop();
  }

  stop() {
    this.running = false;
  }

  renderOnce() {
    if (this.running) return;
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
    this.placeLabels();
  }

  frame(now) {
    if (!this.running) return;
    const dt = Math.min(0.1, (now - this.last) / 1000);
    this.last = now;
    this.shared.uTime.value += dt;
    const time = this.shared.uTime.value;
    const motion = this.motion;
    motion.uActivity.value += (this.target.activity - motion.uActivity.value) * Math.min(1, dt * 2.5);
    const shown = Math.min(this.target.hz, 4);                       // above 4 Hz the picture is slowed so that it can be followed
    motion.uShownHz.value += (shown - motion.uShownHz.value) * Math.min(1, dt * 2);
    if (this.layers.bridge) this.layers.bridge.material.uniforms.uScan.value = (time * 0.07) % 1.25 - 0.1;
    this.shared.uPulse.value = ((time * 0.11) % 1.3) * this.radius;
    if (this.marker) {
      const beat = 1 + 0.5 * (0.5 + 0.5 * Math.sin(time * (2 + motion.uActivity.value * 6)));
      this.marker.userData.ring.scale.setScalar(2.2 * beat);
      this.marker.userData.ring.material.opacity = 1.3 - beat * 0.5;
      this.marker.userData.head.rotation.y = time * 1.2;
      const span = this.activeSpan;
      if (span && this.path) {
        const point = this.stationPoint(this.station.u, this.station.v);
        const shape = Math.sin(Math.PI * Math.min(1, Math.max(0, (point.s - span.s0) / Math.max(1, span.s1 - span.s0))));
        this.marker.position.y = point.at.y + motion.uActivity.value * motion.uSwing.value * shape * Math.sin(6.2831853 * motion.uShownHz.value * time);
      }
    }
    if (this.flight) {
      const f = Math.min(1, (now - this.flight.started) / this.flight.length);
      const eased = f * f * (3 - 2 * f);
      this.camera.position.lerpVectors(this.flight.from, this.flight.to, eased);
      this.controls.target.lerpVectors(this.flight.targetFrom, this.flight.targetTo, eased);
      if (f >= 1) this.flight = null;
    }
    const target = this.controls.target;
    const reach = this.radius * 1.05, away = Math.hypot(target.x, target.z);
    if (away > reach) {
      target.x *= reach / away;
      target.z *= reach / away;
    }
    target.y = Math.min(80, Math.max(-(this.spec ? this.spec.clearanceM : 10), target.y));
    this.controls.update();
    if (this.groundAt) {
      const floor = this.groundAt(this.camera.position.x, this.camera.position.z) + 1.4;
      if (this.camera.position.y < floor) this.camera.position.y = floor;
    }
    this.renderer.render(this.scene, this.camera);
    this.placeLabels();

    this.frameTimes.push(dt);
    if (this.frameTimes.length >= 50) {
      const mean = this.frameTimes.reduce((sum, value) => sum + value, 0) / this.frameTimes.length;
      this.fps = 1 / mean;
      this.frameTimes.length = 0;
      if (mean > 0.027 && this.pixelRatio > 1) {                     // a slow phone gets a smaller picture, never fewer members
        this.pixelRatio = Math.max(1, this.pixelRatio - 0.25);
        this.resize();
      }
    }
    requestAnimationFrame(this.frame);
  }

  stats() {
    const render = this.renderer.info.render;
    return { fps: this.fps || 0, pixelRatio: this.pixelRatio, triangles: render.triangles, calls: render.calls, members: this.built ? this.built.count : 0 };
  }
}

export { MEMBER };
