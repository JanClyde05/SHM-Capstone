// Plane geometry on a local map of metres. Everything in the twin is drawn in this frame:
//   x = metres east of the origin, z = metres SOUTH of the origin (so north is -z), y = metres up.
// The projection is equirectangular about the origin. Over the few kilometres of one bridge site its error is far
// below what OpenStreetMap's own positions are good for (a 2 km offset is wrong by well under a metre).

export const EARTH_RADIUS_M = 6371008.8;
const RADIANS = Math.PI / 180;

export function projector(lat0, lon0) {
  const kx = EARTH_RADIUS_M * RADIANS * Math.cos(lat0 * RADIANS);
  const kz = EARTH_RADIUS_M * RADIANS;
  return {
    lat0,
    lon0,
    toXZ: (lat, lon) => [(lon - lon0) * kx, -(lat - lat0) * kz],
    toLatLon: (x, z) => [lat0 - z / kz, lon0 + x / kx],
  };
}

export function metresBetween(lat1, lon1, lat2, lon2) {
  const x = (lon2 - lon1) * RADIANS * Math.cos(((lat1 + lat2) / 2) * RADIANS);
  const y = (lat2 - lat1) * RADIANS;
  return Math.hypot(x, y) * EARTH_RADIUS_M;
}

/** A bounding box {south, west, north, east} that contains the circle of radiusM about a point. */
export function boxAround(lat, lon, radiusM) {
  const dLat = radiusM / (EARTH_RADIUS_M * RADIANS);
  const dLon = radiusM / (EARTH_RADIUS_M * RADIANS * Math.cos(lat * RADIANS));
  return { south: lat - dLat, west: lon - dLon, north: lat + dLat, east: lon + dLon };
}

// ---------------------------------------------------------------- polylines given as [[x, z], ...]
export function pathLength(points) {
  let total = 0;
  for (let k = 1; k < points.length; k++) total += Math.hypot(points[k][0] - points[k - 1][0], points[k][1] - points[k - 1][1]);
  return total;
}

/** A polyline that can be asked for the point, direction and left-hand normal at a distance along it. */
export class Path {
  constructor(points) {
    this.points = points.filter((point, k) => k === 0 || Math.hypot(point[0] - points[k - 1][0], point[1] - points[k - 1][1]) > 1e-6);
    if (this.points.length < 2) this.points = [[0, 0], [1, 0]];
    this.starts = [0];
    for (let k = 1; k < this.points.length; k++)
      this.starts.push(this.starts[k - 1] + Math.hypot(this.points[k][0] - this.points[k - 1][0], this.points[k][1] - this.points[k - 1][1]));
    this.length = this.starts[this.starts.length - 1];
  }

  /** Point at distance s (clamped), with the unit direction (tx, tz) and the unit normal to the RIGHT of travel (nx, nz). */
  at(s) {
    const clamped = Math.min(this.length, Math.max(0, s));
    let k = 1;
    while (k < this.starts.length - 1 && this.starts[k] < clamped) k++;
    const a = this.points[k - 1], b = this.points[k];
    const span = this.starts[k] - this.starts[k - 1] || 1;
    const f = (clamped - this.starts[k - 1]) / span;
    const tx = (b[0] - a[0]) / span, tz = (b[1] - a[1]) / span;
    return { x: a[0] + (b[0] - a[0]) * f, z: a[1] + (b[1] - a[1]) * f, tx, tz, nx: -tz, nz: tx };
  }

  /** World position of a point given along the path (s), to the right of it (t) and at height y. */
  place(s, t, y) {
    const p = this.at(s);
    const over = s < 0 ? s : s > this.length ? s - this.length : 0;      // beyond the ends the path continues straight
    return [p.x + p.tx * over + p.nx * t, y, p.z + p.tz * over + p.nz * t];
  }

  /** Nearest point of the path to (x, z): distance along it, signed offset to the right, and the gap. */
  project(x, z) {
    let best = { s: 0, t: 0, gap: Infinity };
    for (let k = 1; k < this.points.length; k++) {
      const a = this.points[k - 1], b = this.points[k];
      const dx = b[0] - a[0], dz = b[1] - a[1];
      const span2 = dx * dx + dz * dz || 1;
      const f = Math.min(1, Math.max(0, ((x - a[0]) * dx + (z - a[1]) * dz) / span2));
      const px = a[0] + dx * f, pz = a[1] + dz * f;
      const gap = Math.hypot(x - px, z - pz);
      if (gap < best.gap) {
        const span = Math.sqrt(span2);
        const side = ((x - a[0]) * -dz + (z - a[1]) * dx) / span;
        best = { s: this.starts[k - 1] + f * span, t: side, gap };
      }
    }
    return best;
  }
}

// ---------------------------------------------------------------- rings and segments
export function ringArea(ring) {
  let twice = 0;
  for (let k = 0, j = ring.length - 1; k < ring.length; j = k++) twice += ring[j][0] * ring[k][1] - ring[k][0] * ring[j][1];
  return twice / 2;
}

export function ringCentre(ring) {
  let x = 0, z = 0;
  for (const point of ring) {
    x += point[0];
    z += point[1];
  }
  return [x / ring.length, z / ring.length];
}

export function pointInRing(x, z, ring) {
  let inside = false;
  for (let k = 0, j = ring.length - 1; k < ring.length; j = k++) {
    const a = ring[k], b = ring[j];
    if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) inside = !inside;
  }
  return inside;
}

/** True when the open segments a-b and c-d properly cross. */
export function segmentsCross(ax, az, bx, bz, cx, cz, dx, dz) {
  const d1 = (bx - ax) * (cz - az) - (bz - az) * (cx - ax);
  const d2 = (bx - ax) * (dz - az) - (bz - az) * (dx - ax);
  if ((d1 > 0) === (d2 > 0)) return false;
  const d3 = (dx - cx) * (az - cz) - (dz - cz) * (ax - cx);
  const d4 = (dx - cx) * (bz - cz) - (dz - cz) * (bx - cx);
  return (d3 > 0) !== (d4 > 0);
}

/** Principal axis of a set of points: centre, unit direction, and the extent along and across it. */
export function principalAxis(points) {
  const [cx, cz] = ringCentre(points);
  let sxx = 0, sxz = 0, szz = 0;
  for (const [x, z] of points) {
    sxx += (x - cx) * (x - cx);
    sxz += (x - cx) * (z - cz);
    szz += (z - cz) * (z - cz);
  }
  const angle = 0.5 * Math.atan2(2 * sxz, sxx - szz);
  const ux = Math.cos(angle), uz = Math.sin(angle);
  let lo = Infinity, hi = -Infinity, across = 0;
  for (const [x, z] of points) {
    const along = (x - cx) * ux + (z - cz) * uz;
    lo = Math.min(lo, along);
    hi = Math.max(hi, along);
    across = Math.max(across, Math.abs((x - cx) * -uz + (z - cz) * ux));
  }
  return { cx, cz, ux, uz, lo, hi, halfWidth: across };
}

/** Douglas-Peucker: drops points that sit within `tolerance` metres of the line through their neighbours. */
export function simplify(points, tolerance) {
  if (points.length < 3) return points.slice();
  const keep = new Uint8Array(points.length);
  keep[0] = keep[points.length - 1] = 1;
  const stack = [[0, points.length - 1]];
  while (stack.length) {
    const [first, last] = stack.pop();
    const a = points[first], b = points[last];
    const dx = b[0] - a[0], dz = b[1] - a[1];
    const span = Math.hypot(dx, dz) || 1;
    let worst = 0, at = -1;
    for (let k = first + 1; k < last; k++) {
      const gap = Math.abs((points[k][0] - a[0]) * dz - (points[k][1] - a[1]) * dx) / span;
      if (gap > worst) {
        worst = gap;
        at = k;
      }
    }
    if (worst > tolerance && at > 0) {
      keep[at] = 1;
      stack.push([first, at], [at, last]);
    }
  }
  return points.filter((_, k) => keep[k]);
}
