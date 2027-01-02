// Flyovers and underpasses: how high the roads are where they cross without a junction. Heights are
// worked out ahead of time by tools/osm/flyovers.py and read from flyovers.json; below zero a road
// runs in a cutting. Everything that drives asks roadHeight() in bridges.ts, which asks here, and
// flyoverLayer.ts draws them. Until setFlyovers() is called every road lies flat.
// Pure TypeScript: no React, no map imports.
import { CITY } from "./city";
import { KX, KY, TRAM, type LL } from "./traffic";

/** Steps in millionths of a degree, and centimetres of height: a first point, then differences. */
export interface RawFlyovers {
  /** Class (tiles' road classes, 3 for trams), the signs of each stretch, then x, y, z. */
  roads: [cls: number, signs: string, ...steps: number[]][];
  /** The ground round the cuttings: outlines, each with its holes. */
  masks: number[][][];
  /** Where a cutting ends at something that crosses it on the ground. */
  mouths: number[][];
  /** The other edges of the deeper cuttings. */
  rims: number[][];
  piers: [x: number, y: number, heading: number, z: number, half: number][];
}

/** Metres from here, x east and y north, as for the bridges over the Danube. */
export const FLYOVER_ORIGIN: LL = [CITY.grid.west / 1e6, CITY.grid.south / 1e6];

/** What the signs of a stretch say. */
export const NO_LEFT = 1; // no edge on this side: another road joins
export const NO_RIGHT = 2;
export const OPEN_BELOW = 4; // something passes underneath, so it is a bridge

export type V3 = [x: number, y: number, z: number];
export interface FlyoverRoad {
  cls: number;
  pts: V3[];
  signs: number[]; // one for each stretch between two points
}
export interface Flyovers {
  roads: FlyoverRoad[];
  masks: LL[][][];
  mouths: LL[][];
  rims: LL[][];
  piers: { at: V3; ux: number; uy: number; half: number }[];
}

const metres = (x: number, y: number): LL => [
  (x / 1e6 - FLYOVER_ORIGIN[0]) * KX,
  (y / 1e6 - FLYOVER_ORIGIN[1]) * KY,
];
const lineOf = (steps: number[]): LL[] => {
  let [x, y] = [0, 0];
  const out: LL[] = [];
  for (let i = 0; i + 1 < steps.length; i += 2) {
    x += steps[i] ?? 0;
    y += steps[i + 1] ?? 0;
    out.push(metres(x, y));
  }
  return out;
};

export function unpackFlyovers(raw: RawFlyovers): Flyovers {
  return {
    roads: raw.roads.map(([cls, signs, ...steps]) => {
      let [x, y, z] = [0, 0, 0];
      const pts: V3[] = [];
      for (let i = 0; i + 2 < steps.length; i += 3) {
        x += steps[i] ?? 0;
        y += steps[i + 1] ?? 0;
        z += steps[i + 2] ?? 0;
        pts.push([...metres(x, y), z / 100]);
      }
      return { cls, pts, signs: [...signs].map(Number) };
    }),
    masks: raw.masks.map((rings) => rings.map(lineOf)),
    mouths: raw.mouths.map(lineOf),
    rims: raw.rims.map(lineOf),
    piers: raw.piers.map(([x, y, heading, z, half]) => {
      const a = (heading * Math.PI) / 180;
      return {
        at: [...metres(x, y), z / 100],
        ux: Math.cos(a),
        uy: Math.sin(a),
        half: half / 10,
      };
    }),
  };
}

interface Stretch {
  a: V3;
  b: V3;
  len: number;
  ux: number;
  uy: number;
  cls: number;
}

const SQUARE_M = 40;
const MARGIN_M = 5;
/** How far off the middle of its road something can be, by class: its lane and a bit. */
const OFF_ROAD_M = [3.6, 3, 2.4, 1.5];
const ALONG = 0.3; // least cosine between a road and what drives on it
const ASKEW_M = 40; // times one less that cosine: how much further away a road at an angle counts
const OTHER_CLASS_M = 0.5;
const JUMP_M = 8; // and each metre up or down at once
/** A road on the ground this much out of place is still the one that was lifted. */
const SAME_LINE_M = 2;
const LIFTED_M = 0.03;

let squares = new Map<string, Stretch[]>();
let packed: Flyovers | null = null;

const key = (x: number, y: number) => `${Math.floor(x / SQUARE_M)}_${Math.floor(y / SQUARE_M)}`;

/** Puts these flyovers on the map, or none. */
export function setFlyovers(all: Flyovers | null): void {
  packed = all;
  squares = new Map();
  for (const { cls, pts } of all?.roads ?? [])
    for (let i = 1; i < pts.length; i++) {
      const [a, b] = [pts[i - 1] as V3, pts[i] as V3];
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (len < 0.01) continue;
      const s = { a, b, len, ux: (b[0] - a[0]) / len, uy: (b[1] - a[1]) / len, cls };
      const [w, e] = [Math.min(a[0], b[0]) - MARGIN_M, Math.max(a[0], b[0]) + MARGIN_M];
      const [so, n] = [Math.min(a[1], b[1]) - MARGIN_M, Math.max(a[1], b[1]) + MARGIN_M];
      for (let x = Math.floor(w / SQUARE_M); x <= Math.floor(e / SQUARE_M); x++)
        for (let y = Math.floor(so / SQUARE_M); y <= Math.floor(n / SQUARE_M); y++) {
          const held = squares.get(`${x}_${y}`);
          if (held) held.push(s);
          else squares.set(`${x}_${y}`, [s]);
        }
    }
}

/** How far along a stretch the place nearest to this one is, and how far off. */
function beside(s: Stretch, x: number, y: number) {
  const t = Math.min(s.len, Math.max(0, (x - s.a[0]) * s.ux + (y - s.a[1]) * s.uy));
  return { t, d: Math.hypot(s.a[0] + s.ux * t - x, s.a[1] + s.uy * t - y) };
}

/**
 * Height above the ground of something that drives on the middle line of its road here, this way,
 * and how steeply it climbs. Where roads cross at a narrow angle, only that line tells them apart,
 * and in a turn right there, how high it was a moment ago.
 */
export function flyoverHeight(c: LL, ux: number, uy: number, cls: number, was?: number) {
  const [x, y] = [(c[0] - FLYOVER_ORIGIN[0]) * KX, (c[1] - FLYOVER_ORIGIN[1]) * KY];
  let best = Infinity;
  const out = { z: 0, climb: 0 };
  for (const s of squares.get(key(x, y)) ?? []) {
    if ((s.cls === TRAM) !== (cls === TRAM)) continue;
    const along = s.ux * ux + s.uy * uy;
    if (was === undefined && Math.abs(along) < ALONG) continue;
    const { t, d } = beside(s, x, y);
    if (d > (OFF_ROAD_M[cls] ?? 3)) continue;
    const slope = (s.b[2] - s.a[2]) / s.len;
    const z = s.a[2] + slope * t;
    const score =
      d +
      (1 - Math.abs(along)) * ASKEW_M +
      (s.cls === cls ? 0 : OTHER_CLASS_M) +
      Math.abs(z - (was ?? z)) * JUMP_M;
    if (score >= best) continue;
    best = score;
    out.z = z;
    out.climb = slope * Math.sign(along);
  }
  return out;
}

const inRing = ([x, y]: LL, ring: LL[]) => {
  let hit = false;
  ring.forEach(([xi, yi], i) => {
    const [xj, yj] = ring[(i || ring.length) - 1] as LL;
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) hit = !hit;
  });
  return hit;
};
/** Whether something below the ground here is in a tunnel, and not in an open cutting. */
export function isRoofed(c: LL): boolean {
  const p: LL = [(c[0] - FLYOVER_ORIGIN[0]) * KX, (c[1] - FLYOVER_ORIGIN[1]) * KY];
  return (packed?.masks ?? []).some(
    ([ground, ...holes]) => ground && inRing(p, ground) && !holes.some((h) => inRing(p, h)),
  );
}

/** Whether there are flyovers near any part of a line, to save looking closer. */
export function flyoversNear(line: LL[]): boolean {
  if (!squares.size) return false;
  for (let i = 1; i < line.length; i++) {
    const [a, b] = [line[i - 1] as LL, line[i] as LL];
    const [ax, ay] = [(a[0] - FLYOVER_ORIGIN[0]) * KX, (a[1] - FLYOVER_ORIGIN[1]) * KY];
    const [bx, by] = [(b[0] - FLYOVER_ORIGIN[0]) * KX, (b[1] - FLYOVER_ORIGIN[1]) * KY];
    const n = Math.ceil(Math.hypot(bx - ax, by - ay) / (SQUARE_M / 4)) || 1;
    for (let k = 0; k <= n; k++)
      if (squares.has(key(ax + ((bx - ax) * k) / n, ay + ((by - ay) * k) / n))) return true;
  }
  return false;
}

/** Whether a line drawn on the ground here, in metres and going this way, is one that was moved. */
export function isLifted([x, y]: LL, ux: number, uy: number, cls: number): boolean {
  // The nearest road decides: one that dips under another leaves the other where it is.
  let [best, z] = [SAME_LINE_M, 0];
  for (const s of squares.get(key(x, y)) ?? []) {
    if (s.cls !== cls || Math.abs(s.ux * ux + s.uy * uy) < 0.9) continue;
    const { t, d } = beside(s, x, y);
    if (d >= best) continue;
    best = d;
    z = s.a[2] + ((s.b[2] - s.a[2]) * t) / s.len;
  }
  return Math.abs(z) > LIFTED_M;
}

/** The ground that they take up, for whatever must not stand there, such as street lamps. */
export function flyoverGround(): LL[][] {
  const HALF_M = [4.4, 3.4, 2.3, 2.4];
  const back = (x: number, y: number): LL => [
    FLYOVER_ORIGIN[0] + x / KX,
    FLYOVER_ORIGIN[1] + y / KY,
  ];
  return (packed?.roads ?? []).flatMap(({ cls, pts }) =>
    pts.slice(1).flatMap((b, i) => {
      const a = pts[i] as V3;
      if (Math.max(Math.abs(a[2]), Math.abs(b[2])) < 0.2) return [];
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      const half = HALF_M[cls] ?? 3;
      const [nx, ny] = [(-(b[1] - a[1]) / len) * half, ((b[0] - a[0]) / len) * half];
      return [
        [
          back(a[0] + nx, a[1] + ny),
          back(b[0] + nx, b[1] + ny),
          back(b[0] - nx, b[1] - ny),
          back(a[0] - nx, a[1] - ny),
        ],
      ];
    }),
  );
}

/** The file is decoration: without it the roads cross on the ground. */
export async function loadFlyovers(): Promise<Flyovers | null> {
  try {
    const res = await fetch(`/${CITY.data}/flyovers.json`);
    return res.ok ? unpackFlyovers((await res.json()) as RawFlyovers) : null;
  } catch {
    return null;
  }
}
