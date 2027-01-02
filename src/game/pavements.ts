// Where people can walk: the pavements that roadModel.ts draws along every road on the ground,
// without the parts that another road's asphalt, a building, a bus shelter or water covers, joined round the corners and over the zebra
// crossings. Made for the streets around the view, from the roads as the map draws them.
// Pure data: no React, no map imports.
import { Squares, isInside } from "./lampPlanner";
import {
  fileRoad,
  KX,
  KY,
  roadsNear,
  type Edge,
  type Graph,
  type LL,
  type Traffic,
} from "./traffic";

/** Half the width of each class of road as the flat map draws it, with its pavement and without. */
export const EDGE_M = [3.47, 2.43, 1.39, 1.6];
export const ROAD_M = [2.71, 1.9, 1.08, 0];

const KERB_M = 0.1; // what the feet keep from the asphalt
const TOES_M = 0.3; // how far a short cut round a corner may come over it
const BODY_M = 0.3; // what people keep from walls
const JOIN_M = 1.6; // pavements that end this close to another lead onto it
const ZEBRA_JOIN_M = 2.5;
const SNAP_M = 0.7;
const SHORT_M = 60; // less pavement than this, leading nowhere, is a traffic island or a scrap
const WALLS_M = 20; // the squares that outlines are filed by
const TURN = Math.PI / 9; // the steps in which a pavement goes round the outside of a bend

export interface Street {
  cls: number;
  line: LL[];
  /** Motorways and the like: nobody walks beside them, or over them. */
  fast?: boolean;
  /** Among shops, where as many people walk as on a main road. */
  busy?: boolean;
}
export interface Zebra {
  site: number;
  at: LL; // lon, lat
  ux: number; // the way the road runs
  uy: number;
  cls: number;
}
export interface Pavements extends Pick<Graph, "pos" | "adj" | "near" | "origin"> {
  /** The name of each node, which is the same when the pavements are made again. */
  keys: string[];
  /** The stretches of road they run beside, and the same filed by place. */
  roads: Piece[];
  asphalt: Grid;
}

/** The zebras that streetLayer.ts paints, one at each set of lights that stops cars for people. */
export const zebrasOf = ({ signals, origin }: Traffic["graph"]): Zebra[] =>
  signals.sites.flatMap(({ kind, centre, ux, uy, cls }, site) =>
    kind === "crossing"
      ? [{ site, at: [origin[0] + centre[0] / KX, origin[1] + centre[1] / KY], ux, uy, cls }]
      : [],
  );

interface Piece {
  a: LL;
  b: LL;
  cls: number;
}
const gap = (a: LL, b: LL) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const between = (a: LL, b: LL, f: number): LL => [
  a[0] + (b[0] - a[0]) * f,
  a[1] + (b[1] - a[1]) * f,
];
const middleOf = (cls: number) => ((EDGE_M[cls] ?? 0) + (ROAD_M[cls] ?? 0)) / 2;

/** How far along a-b, from 0 to 1, the point nearest to p is. */
function nearestOn(p: LL, a: LL, b: LL): number {
  const [dx, dy] = [b[0] - a[0], b[1] - a[1]];
  const f = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1);
  return Math.min(1, Math.max(0, f));
}

/** The part of a-b, from 0 to 1, within r of the stretch c-d. It is one part, as the shape is round. */
function covered(a: LL, b: LL, c: LL, d: LL, r: number): [number, number] | null {
  const len = gap(c, d);
  const [ux, uy] = [(d[0] - c[0]) / len, (d[1] - c[1]) / len];
  const local = (p: LL): LL => [
    (p[0] - c[0]) * ux + (p[1] - c[1]) * uy,
    (p[1] - c[1]) * ux - (p[0] - c[0]) * uy,
  ];
  const [p, q] = [local(a), local(b)];
  const [dx, dy] = [q[0] - p[0], q[1] - p[1]];
  let [from, to] = [Infinity, -Infinity];
  const add = (lo: number, hi: number) => {
    if (hi <= lo) return;
    from = Math.min(from, lo);
    to = Math.max(to, hi);
  };
  // The straight part is where the line is between the sides and the ends at once.
  const slab = (at: number, step: number, lo: number, hi: number): [number, number] => {
    if (Math.abs(step) < 1e-9) return at > lo && at < hi ? [-Infinity, Infinity] : [1, 0];
    const [s, e] = [(lo - at) / step, (hi - at) / step];
    return s < e ? [s, e] : [e, s];
  };
  const [x, y] = [slab(p[0], dx, 0, len), slab(p[1], dy, -r, r)];
  add(Math.max(x[0], y[0]), Math.min(x[1], y[1]));
  for (const end of [0, len]) {
    const [ex, ey] = [p[0] - end, p[1]];
    const [qa, qb, qc] = [dx * dx + dy * dy, ex * dx + ey * dy, ex * ex + ey * ey - r * r];
    const root = qb * qb - qa * qc;
    if (root > 0 && qa > 0) add((-qb - Math.sqrt(root)) / qa, (-qb + Math.sqrt(root)) / qa);
  }
  from = Math.max(0, from);
  to = Math.min(1, to);
  return to > from ? [from, to] : null;
}

/** Stretches by the small squares they run through, as many are looked up at once. */
type Grid = Map<number, number[]>;
const CELL_M = 10;
const cell = (x: number) => Math.floor(x / CELL_M);
const cellKey = (i: number, j: number) => (i + 50000) * 100000 + j + 50000;
function gridOf(pieces: Piece[]): Grid {
  const grid: Grid = new Map();
  pieces.forEach(({ a, b }, i) => {
    const steps = Math.ceil(gap(a, b) / (CELL_M / 2));
    for (let k = 0; k <= steps; k++) {
      const [x, y] = between(a, b, k / steps);
      const key = cellKey(cell(x), cell(y));
      const there = grid.get(key);
      if (!there) grid.set(key, [i]);
      else if (there[there.length - 1] !== i) there.push(i);
    }
  });
  return grid;
}
/** The stretches that may lie within r metres of a-b. */
function piecesNear(grid: Grid, a: LL, b: LL, r: number): Set<number> {
  const out = new Set<number>();
  const more = r + CELL_M / 4; // they are filed at points half a square apart
  const [w, e] = [cell(Math.min(a[0], b[0]) - more), cell(Math.max(a[0], b[0]) + more)];
  const [s, n] = [cell(Math.min(a[1], b[1]) - more), cell(Math.max(a[1], b[1]) + more)];
  for (let i = w; i <= e; i++)
    for (let j = s; j <= n; j++) for (const k of grid.get(cellKey(i, j)) ?? []) out.add(k);
  return out;
}

/** The parts of a-b, from 0 to 1, inside an outline or within r metres of it. */
function inside(a: LL, b: LL, ring: LL[], r: number): [number, number][] {
  const out = ring.flatMap((p, i) => {
    const q = ring[(i + 1) % ring.length]!;
    for (const k of [0, 1] as const)
      // most walls are nowhere near
      if (
        Math.max(p[k], q[k]) + r < Math.min(a[k], b[k]) ||
        Math.min(p[k], q[k]) - r > Math.max(a[k], b[k])
      )
        return [];
    const part = gap(p, q) > 0.01 ? covered(a, b, p, q, r) : null;
    return part ? [part] : [];
  });
  const at = [0, ...out.flat(), 1].sort((p, q) => p - q);
  for (let i = 1; i < at.length; i++)
    if (at[i]! > at[i - 1]! && isInside(between(a, b, (at[i]! + at[i - 1]!) / 2), ring))
      out.push([at[i - 1]!, at[i]!]);
  return out;
}

/** The pavements on both sides of every stretch, and round the outside of every bend and corner. */
function besides(roads: (Piece & { fast: boolean; busy: boolean })[]): Piece[] {
  const out: Piece[] = [];
  interface Arm {
    angle: number;
    off: number;
    cls: number;
    fast: boolean;
  }
  const corners = new Map<string, { at: LL; arms: Arm[] }>();
  for (const { a, b, cls: drawn, fast, busy } of roads) {
    const len = gap(a, b);
    const off = middleOf(drawn);
    const cls = busy ? 0 : drawn;
    const [nx, ny] = [(-(b[1] - a[1]) / len) * off, ((b[0] - a[0]) / len) * off];
    for (const k of fast ? [] : [1, -1])
      out.push({ a: [a[0] + nx * k, a[1] + ny * k], b: [b[0] + nx * k, b[1] + ny * k], cls });
    for (const [at, to] of [
      [a, b],
      [b, a],
    ] as const) {
      const key = keyOf(at);
      const corner = corners.get(key) ?? { at, arms: [] };
      corners.set(key, corner);
      corner.arms.push({ angle: Math.atan2(to[1] - at[1], to[0] - at[0]), off, cls, fast });
    }
  }
  for (const { at, arms } of corners.values()) {
    if (arms.length < 2) continue; // round the end of a road would be across it
    arms.sort((p, q) => p.angle - q.angle);
    arms.forEach((arm, i) => {
      const next = arms[(i + 1) % arms.length]!;
      const turn = ((next.angle - arm.angle + 2 * Math.PI) % (2 * Math.PI)) - Math.PI;
      if (turn < 0.02 || arm.fast || next.fast) return;
      const steps = Math.ceil(turn / TURN);
      const rim = (k: number): LL => {
        const angle = arm.angle + Math.PI / 2 + (turn * k) / steps;
        const off = arm.off + ((next.off - arm.off) * k) / steps;
        return [at[0] + Math.cos(angle) * off, at[1] + Math.sin(angle) * off];
      };
      for (let k = 0; k < steps; k++)
        out.push({ a: rim(k), b: rim(k + 1), cls: Math.max(arm.cls, next.cls) });
    });
  }
  return out;
}
const keyOf = (p: LL) => `${Math.round(p[0] * 10)}_${Math.round(p[1] * 10)}`;

/**
 * The pavements of these streets, clear of the `solid` outlines. Places are in metres from `origin`.
 */
export function buildPavements(
  streets: Street[],
  zebras: Zebra[],
  origin: LL,
  solid: LL[][] = [],
): Pavements {
  const toM = (c: LL): LL => [(c[0] - origin[0]) * KX, (c[1] - origin[1]) * KY];
  const roads: (Piece & { fast: boolean; busy: boolean })[] = [];
  const known = new Set<string>();
  for (const { cls, line, fast = false, busy = false } of streets) {
    const pts = line.map(toM);
    for (let i = 1; i < pts.length; i++) {
      const [a, b] = [pts[i - 1]!, pts[i]!];
      const key = [keyOf(a), keyOf(b)].sort().join(); // two tiles may both have it
      if (gap(a, b) < 0.1 || known.has(key)) continue;
      known.add(key);
      roads.push({ a, b, cls, fast, busy });
    }
  }
  const asphalt = gridOf(roads);
  const widest = Math.max(...ROAD_M) + KERB_M;
  const wallsAt = new Squares<LL[]>(WALLS_M);
  for (const ring of solid.map((g) => g.map(toM))) wallsAt.add(ring, ring, WALLS_M);
  /** What between two points is asphalt, less `over` metres at the kerb, or within `body` of a wall. */
  const blocked = (a: LL, b: LL, over: number, body: number): [number, number][] => {
    const out: [number, number][] = [];
    for (const i of piecesNear(asphalt, a, b, widest)) {
      const r = roads[i]!;
      const part = covered(a, b, r.a, r.b, (ROAD_M[r.cls] ?? 0) - over);
      if (part) out.push(part);
    }
    const rings = new Set<LL[]>();
    const steps = Math.ceil(gap(a, b) / WALLS_M) || 1;
    for (let k = 0; k <= steps; k++)
      for (const ring of wallsAt.at(between(a, b, k / steps))) rings.add(ring);
    for (const ring of rings) out.push(...inside(a, b, ring, body));
    return out;
  };

  const pieces: Piece[] = [];
  for (const { a, b, cls } of besides(roads)) {
    const len = gap(a, b);
    const keep = (from: number, to: number) => {
      if ((to - from) * len > 0.15)
        pieces.push({ a: between(a, b, from), b: between(a, b, to), cls });
    };
    let at = 0;
    for (const [from, to] of blocked(a, b, -KERB_M, BODY_M).sort((p, q) => p[0] - q[0])) {
      keep(at, from);
      at = Math.max(at, to);
    }
    keep(at, 1);
  }

  const paths = gridOf(pieces);
  const breaks = pieces.map(({ a, b }) => [
    { f: 0, p: a },
    { f: 1, p: b },
  ]);
  const links: { a: LL; b: LL; cls: number; site?: number }[] = [];
  /** Leads from a place onto the pavements beside it. */
  const join = (p: LL, cls: number, reach: number, self = -1, free = false): number => {
    const near = [...piecesNear(paths, p, p, reach)]
      .filter((i) => i !== self)
      .map((i) => {
        const { a, b } = pieces[i]!;
        const len = gap(a, b);
        let f = nearestOn(p, a, b);
        if (gap(p, between(a, b, f)) < reach) {
          if (f * len < SNAP_M) f = 0;
          else if ((1 - f) * len < SNAP_M) f = 1;
        }
        const q = between(a, b, f);
        return { i, f, q, d: gap(p, q) };
      })
      .filter(({ q, d }) => d < reach && (free || d < 0.05 || !blocked(p, q, TOES_M, 0).length))
      .sort((m, n) => m.d - n.d)
      .slice(0, 3);
    for (const { i, f, q } of near) {
      breaks[i]!.push({ f, p: q });
      links.push({ a: p, b: q, cls: Math.min(cls, pieces[i]!.cls) });
    }
    return near.length;
  };
  pieces.forEach(({ a, b, cls }, i) => {
    join(a, cls, JOIN_M, i);
    join(b, cls, JOIN_M, i);
  });
  for (const { site, at, ux, uy, cls } of zebras) {
    const [x, y] = toM(at);
    const off = middleOf(cls);
    const [a, b]: LL[] = [
      [x - uy * off, y + ux * off],
      [x + uy * off, y - ux * off],
    ];
    const held = links.length;
    // A zebra that leads to the middle of a wider road is no use to anyone.
    if (join(a!, cls, ZEBRA_JOIN_M) && join(b!, cls, ZEBRA_JOIN_M))
      links.push({ a: a!, b: b!, cls, site });
    else links.length = held;
  }

  const pos: LL[] = [];
  const keys: string[] = [];
  const adj: Edge[][] = [];
  const index = new Map<string, number>();
  const node = (p: LL) => {
    const key = keyOf(p);
    let i = index.get(key);
    if (i === undefined) {
      index.set(key, (i = pos.length));
      pos.push(p);
      keys.push(key);
      adj.push([]);
    }
    return i;
  };
  const link = (p: LL, q: LL, cls: number, site?: number) => {
    const [a, b] = [node(p), node(q)];
    if (a === b || adj[a]!.some((e) => e.to === b)) return;
    const more = { len: gap(pos[a]!, pos[b]!), cls, ...(site === undefined ? {} : { site }) };
    adj[a]!.push({ to: b, ...more });
    adj[b]!.push({ to: a, ...more });
  };
  pieces.forEach(({ cls }, i) => {
    const at = breaks[i]!.sort((m, n) => m.f - n.f);
    for (let k = 1; k < at.length; k++) link(at[k - 1]!.p, at[k]!.p, cls);
  });
  for (const { a, b, cls, site } of links) link(a, b, cls, site);

  // Leave out the scraps.
  const near: Graph["near"] = new Map();
  const seen = new Set<number>();
  for (let start = 0; start < pos.length; start++) {
    if (seen.has(start)) continue;
    seen.add(start);
    const group = [start];
    let twice = 0;
    for (const i of group)
      for (const e of adj[i]!) {
        twice += e.len;
        if (!seen.has(e.to)) group.push(e.to);
        seen.add(e.to);
      }
    for (const i of group)
      if (twice / 2 < SHORT_M) adj[i] = [];
      else for (const e of adj[i]!) fileRoad(near, pos[i]!, pos[e.to]!, [i, e]);
  }
  return { pos, adj, near, origin, keys, roads, asphalt };
}

/** The place on a pavement nearest to p, if there is one within r metres, facing the road. */
export function pavementAt(
  g: Pavements,
  p: LL,
  r: number,
): { m: LL; ux: number; uy: number } | null {
  let m: LL | null = null;
  for (const [from, e] of roadsNear(g, p, r)) {
    if (e.site !== undefined) continue;
    const [a, b] = [g.pos[from]!, g.pos[e.to]!];
    const q = between(a, b, nearestOn(p, a, b));
    if (gap(q, p) < (m ? gap(m, p) : r)) m = q;
  }
  if (!m) return null;
  let road: LL = [m[0] + 1, m[1]];
  let least = Infinity;
  for (const i of piecesNear(g.asphalt, m, m, 6)) {
    const { a, b } = g.roads[i]!;
    const q = between(a, b, nearestOn(m, a, b));
    if (gap(q, m) >= least) continue;
    least = gap(q, m);
    road = q;
  }
  const d = gap(road, m) || 1;
  return { m, ux: (road[0] - m[0]) / d, uy: (road[1] - m[1]) / d };
}
