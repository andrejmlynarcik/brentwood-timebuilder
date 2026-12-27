// The bridges over the Danube: how high each stands along its length, and which roads, slip roads
// and rails it carries. The deck rises from the ground, so that boats fit underneath, and whatever
// drives along one of its roads is lifted with it. Lines come from bratislava/bridges.json, made by
// tools/osm/bratislava/bridges.py. bridgeLayer.ts draws them.
// Pure TypeScript: no React, no map imports.
import raw from "./bratislava/bridges.json";
import { CITY } from "./city";
import { flyoverHeight, flyoversNear, isLifted } from "./flyovers";
import { KX, KY, type LL } from "./traffic";

export type BridgeId = keyof typeof raw;

/** So far along a slip road it is so high, and falls so steeply. */
type Knot = [s: number, z: number, fall: number];

interface Shape {
  /** Height of the road over the water, in metres. */
  top: number;
  /** Where along the middle line it has climbed that high, and where it starts down again. */
  level: [from: number, to: number];
  /** From the middle to the edge of the whole deck, with its footpaths. */
  half: number;
  /** The same for the roads alone, which is all there is over land. */
  road: number;
  /** Where the footpaths begin and end. */
  paths: [from: number, to: number];
  /** Places each slip road goes through on its way down, the last one on the ground. */
  slips?: Knot[][];
  /** The same for the rails underneath, if it has a deck for them. */
  rail?: { top: number; span: [number, number]; level: [number, number] };
}

const SHAPES: Record<BridgeId, Shape> = {
  lanfranconi: { top: 9, level: [950, 1060], half: 16, road: 11.5, paths: [800, 1230] },
  // High enough at the Old Town end for the houses that stand under its ramps.
  snp: {
    top: 9.6,
    level: [560, 902],
    half: 10.5,
    road: 7.6,
    paths: [450, 880],
    slips: [
      [[104, 0, 0.13]], // on into an underpass
      [
        [70, 7.9, 0.05], // over the roof of a house
        [170, 0, 0.04],
      ],
    ],
  },
  stary: { top: 8, level: [500, 590], half: 10.5, road: 5.4, paths: [330, 740] },
  apollo: { top: 10, level: [330, 640], half: 15.5, road: 11, paths: [270, 700] },
  pristavny: {
    top: 13.5,
    level: [390, 770],
    half: 15.5,
    road: 11.5,
    paths: [300, 850],
    rail: { top: 5.5, span: [200, 985], level: [380, 780] },
  },
};
/** A slip road keeps level with the deck beside it for this many metres. */
const SLIP_BESIDE_M = 25;
/** How far from the line of a road something can be and still be on it. */
const ON_ROAD_M = 2;
/** Least cosine between a road and what moves along it. Roads passing under the bridge fail it. */
const ALONG = 0.8;
/** Lines on the ground under a deck this high are left out, as the deck carries them. */
const LIFTED_M = 0.05;

/** A line in metres from ORIGIN, with the distance from its start to each point. */
export class Way {
  readonly at: number[] = [0];
  constructor(readonly pts: LL[]) {
    for (let i = 1; i < pts.length; i++) {
      const [a, b] = [pts[i - 1] as LL, pts[i] as LL];
      this.at.push((this.at[i - 1] ?? 0) + Math.hypot(b[0] - a[0], b[1] - a[1]));
    }
  }
  get length() {
    return this.at[this.at.length - 1] ?? 0;
  }
  /** The place s metres along, and the direction there. */
  point(s: number): { x: number; y: number; ux: number; uy: number } {
    let i = 1;
    while (i < this.pts.length - 1 && (this.at[i] ?? 0) < s) i++;
    const [a, b] = [this.pts[i - 1] as LL, this.pts[i] as LL];
    const from = this.at[i - 1] ?? 0;
    const len = (this.at[i] ?? 0) - from || 1;
    const [ux, uy] = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
    return { x: a[0] + ux * (s - from), y: a[1] + uy * (s - from), ux, uy };
  }
  /** The nearest place on the line: how far along, how far off, and the direction there. */
  nearest(p: LL): { s: number; d: number; ux: number; uy: number } {
    let best = { s: 0, d: Infinity, ux: 1, uy: 0 };
    for (let i = 1; i < this.pts.length; i++) {
      const [a, b] = [this.pts[i - 1] as LL, this.pts[i] as LL];
      const from = this.at[i - 1] ?? 0;
      const len = (this.at[i] ?? 0) - from || 1;
      const [ux, uy] = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
      const t = Math.min(len, Math.max(0, (p[0] - a[0]) * ux + (p[1] - a[1]) * uy));
      const d = Math.hypot(a[0] + ux * t - p[0], a[1] + uy * t - p[1]);
      if (d < best.d) best = { s: from + t, d, ux, uy };
    }
    return best;
  }
}

/** Everything about bridges is worked out in metres from here, x east and y north. */
export const BRIDGE_ORIGIN: LL = [CITY.grid.west / 1e6, CITY.grid.south / 1e6];
const metres = (p: number[]): LL => [
  ((p[0] ?? 0) - BRIDGE_ORIGIN[0]) * KX,
  ((p[1] ?? 0) - BRIDGE_ORIGIN[1]) * KY,
];
const wayOf = (line: number[][]) => new Way(line.map(metres));

const smooth = (t: number) => {
  const k = Math.min(1, Math.max(0, t));
  return k * k * (3 - 2 * k);
};
const hump = (s: number, top: number, [s0, s3]: [number, number], [s1, s2]: [number, number]) =>
  top * smooth((s - s0) / (s1 - s0)) * smooth((s3 - s) / (s3 - s2));

/** Height on the smooth curve from one knot to the next. */
const between = ([s0, z0, f0]: Knot, [s1, z1, f1]: Knot, s: number) => {
  const long = s1 - s0;
  const t = (s - s0) / long;
  const u = 1 - t;
  return u * u * (z0 * (1 + 2 * t) - f0 * long * t) + t * t * (z1 * (1 + 2 * u) + f1 * long * u);
};

/** A road or railway on the bridge, with the height of its surface at each place. */
export interface Carried {
  way: Way;
  height: (s: number) => number;
}
export interface Slip extends Carried {
  /** Where it is down on the ground. */
  down: number;
}
export interface Bridge {
  id: BridgeId;
  name: string;
  axis: Way;
  span: [number, number];
  half: number;
  road: number;
  paths: [number, number];
  piers: number[];
  /** Height of the deck, by metres along the axis. */
  height: (s: number) => number;
  roads: Carried[];
  slips: Slip[];
  rails: Carried[];
  /** Height of the lower deck, on the bridge that has one. */
  railHeight?: (s: number) => number;
  railSpan?: [number, number];
}

function bridgeOf(id: BridgeId): Bridge {
  const { name, axis: line, span: ends, roads, slips, rails, piers } = raw[id];
  const shape = SHAPES[id];
  const axis = wayOf(line);
  const span: [number, number] = [ends[0] ?? 0, ends[1] ?? 0];
  const height = (s: number) => hump(s, shape.top, span, shape.level);
  const { rail } = shape;
  const railHeight = rail && ((s: number) => hump(s, rail.top, rail.span, rail.level));
  const along = (way: Way, h: (s: number) => number): Carried => ({
    way,
    height: (s) => {
      const { x, y } = way.point(s);
      return h(axis.nearest([x, y]).s);
    },
  });
  return {
    id,
    name,
    axis,
    span,
    half: shape.half,
    road: shape.road,
    paths: shape.paths,
    piers,
    height,
    roads: roads.map((r) => along(wayOf(r), height)),
    slips: (slips as number[][][]).map((r, i) => {
      const way = wayOf(r);
      const beside = along(way, height).height;
      const z = beside(SLIP_BESIDE_M);
      const start: Knot = [SLIP_BESIDE_M, z, (beside(SLIP_BESIDE_M - 5) - z) / 5];
      const knots = [start, ...(shape.slips?.[i] ?? [[way.length, 0, 0] as Knot])];
      const down = knots[knots.length - 1]?.[0] ?? 0;
      return {
        way,
        down,
        height: (s) => {
          if (s <= SLIP_BESIDE_M) return beside(s);
          const k = knots.findIndex((q) => q[0] > s);
          return k < 1 ? 0 : between(knots[k - 1] as Knot, knots[k] as Knot, s);
        },
      };
    }),
    rails: (rails as number[][][]).map((r) => along(wayOf(r), railHeight ?? height)),
    ...(railHeight && rail && { railHeight, railSpan: rail.span }),
  };
}

export const BRIDGES: Bridge[] =
  CITY.id === "bratislava" ? (Object.keys(raw) as BridgeId[]).map(bridgeOf) : [];

const box = (w: Way, margin: number) => {
  const xs = w.pts.map((p) => p[0]);
  const ys = w.pts.map((p) => p[1]);
  return [
    Math.min(...xs) - margin,
    Math.min(...ys) - margin,
    Math.max(...xs) + margin,
    Math.max(...ys) + margin,
  ] as const;
};
const inBox = ([w, s, e, n]: readonly [number, number, number, number], [x, y]: LL) =>
  x > w && x < e && y > s && y < n;

const SERVICE = 2; // the class of small roads
const LANES = BRIDGES.flatMap((b) =>
  [...b.roads, ...b.slips, ...(b.railHeight ? [] : b.rails)].map((r) => ({
    ...r,
    box: box(r.way, ON_ROAD_M),
    // Small roads run right underneath the main ones, but the Old Bridge is one of them itself.
    service: b.id === "stary",
  })),
);

const FLAT = { z: 0, climb: 0 };
/** How high the bridges over the Danube carry something, going this way on a road of this class. */
export function danubeHeight(
  c: LL,
  ux: number,
  uy: number,
  cls: number,
): { z: number; climb: number } {
  if (!LANES.length) return FLAT;
  const p = metres(c);
  let best: { z: number; climb: number; d: number } | null = null;
  for (const r of LANES) {
    if (!inBox(r.box, p) || (cls === SERVICE && !r.service)) continue;
    const n = r.way.nearest(p);
    const along = n.ux * ux + n.uy * uy;
    if (n.d > (best?.d ?? ON_ROAD_M) || Math.abs(along) < ALONG) continue;
    const [a, b] = [Math.max(0, n.s - 2), Math.min(r.way.length, n.s + 2)];
    const climb = ((r.height(b) - r.height(a)) / (b - a || 1)) * Math.sign(along);
    best = { z: r.height(n.s), climb, d: n.d };
  }
  return best ?? FLAT;
}

/**
 * How high something stands at a place on a road of this class, going this way, and how steeply it
 * climbs. Below zero it is in an underpass. `c` is on the middle line of the road, see midRoad();
 * `was` is how high it stood a moment ago, if it did.
 */
export function roadHeight(c: LL, ux: number, uy: number, cls: number, was?: number) {
  const over = danubeHeight(c, ux, uy, cls);
  return over.z > 0.01 ? over : flyoverHeight(c, ux, uy, cls, was);
}

const DECKS = BRIDGES.map((b) => ({ b, box: box(b.axis, b.half + 2) }));
const SLIPS = BRIDGES.flatMap((b) => b.slips).map((r) => ({ ...r, box: box(r.way, ON_ROAD_M) }));

/** Whether a line drawn on the ground here, going this way, belongs up on a bridge. */
function isCarried(p: LL, ux: number, uy: number): boolean {
  for (const { b, box } of DECKS) {
    if (!inBox(box, p)) continue;
    const n = b.axis.nearest(p);
    if (n.d > b.half + 2 || Math.abs(n.ux * ux + n.uy * uy) < ALONG) continue;
    if (b.height(n.s) > LIFTED_M && carries(b, p)) return true;
  }
  return SLIPS.some((r) => {
    if (!inBox(r.box, p)) return false;
    const n = r.way.nearest(p);
    return n.d < 1 && r.height(n.s) > LIFTED_M;
  });
}

/** Over the river every line along a bridge is on it. Over land only its own roads and rails are. */
function carries(b: Bridge, p: LL): boolean {
  const s = b.axis.nearest(p).s;
  if (b.height(s) > 0.45 * Math.max(...b.piers.map(b.height))) return true;
  return [...b.roads, ...b.rails].some((r) => r.way.nearest(p).d < 1);
}

const STEP_M = 4;
/**
 * The parts of a road (or tram track) on the map that lie on the ground, without what a bridge
 * carries and what is raised or sunk where roads cross.
 */
export function onGround(line: LL[], cls: number): LL[][] {
  const crossing = flyoversNear(line);
  if (!BRIDGES.length && !crossing) return [line];
  const pts = line.map(metres);
  const near = [...DECKS, ...SLIPS].some(({ box: [w, s, e, n] }) => {
    const xs = pts.map((p) => p[0]);
    const ys = pts.map((p) => p[1]);
    return Math.max(...xs) > w && Math.min(...xs) < e && Math.max(...ys) > s && Math.min(...ys) < n;
  });
  if (!near && !crossing) return [line];
  const out: LL[][] = [];
  let run: LL[] = [];
  let cut = false;
  const end = () => {
    if (run.length > 1) out.push(run);
    run = [];
  };
  for (let i = 1; i < pts.length; i++) {
    const [a, b] = [pts[i - 1] as LL, pts[i] as LL];
    const [from, to] = [line[i - 1] as LL, line[i] as LL];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const [ux, uy] = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
    const steps = Math.ceil(len / STEP_M);
    const at = (t: number): LL => [
      from[0] + (to[0] - from[0]) * t,
      from[1] + (to[1] - from[1]) * t,
    ];
    for (let k = 0; k < steps; k++) {
      const t = (k + 0.5) / steps;
      const p: LL = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
      if ((near && isCarried(p, ux, uy)) || (crossing && isLifted(p, ux, uy, cls))) {
        cut = true;
        end();
        continue;
      }
      if (!run.length) run.push(at(k / steps));
      // Points in the middle of a straight stretch are only needed where the line is cut.
      if (run.length > 1 && k > 0) run.pop();
      run.push(at((k + 1) / steps));
    }
  }
  end();
  return cut ? out : [line];
}

/** The ground that the bridges take up, for whatever must not stand there, such as street lamps. */
export function bridgeGround(): LL[][] {
  const back = ([x, y]: LL): LL => [BRIDGE_ORIGIN[0] + x / KX, BRIDGE_ORIGIN[1] + y / KY];
  const strip = (way: Way, from: number, to: number, half: number): LL[][] => {
    const out: LL[][] = [];
    for (let s = from; s < to; s += 20) {
      const [a, b] = [way.point(s), way.point(Math.min(to, s + 20))];
      const side = (p: typeof a, d: number) => back([p.x - p.uy * d, p.y + p.ux * d]);
      out.push([side(a, half), side(b, half), side(b, -half), side(a, -half)]);
    }
    return out;
  };
  return BRIDGES.flatMap((b) => [
    ...strip(b.axis, b.span[0], b.span[1], b.half),
    ...b.slips.flatMap((r) => strip(r.way, 0, r.down, 4)),
  ]);
}
