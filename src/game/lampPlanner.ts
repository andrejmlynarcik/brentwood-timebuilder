// Works out where the street lamps stand. The map data only records a few of the real ones, so
// this lines the streets with them, the way councils do. It takes a while for the whole map, so
// tools/osm/lamps.ts runs it once and the game reads the answer from lamps.json.
// Pure TypeScript: no React, no map imports.
import type { Plot } from "./rules";
import { ROAD_HALF_M } from "./signals";
import { KX, KY, type LL, type RoadIn } from "./traffic";

/** Metres of road from one lamp to the next, by road class: main, residential, service. */
export const LAMP_GAP_M = {
  centre: [26, 28, 32], // among shops
  town: [34, 36, 45],
  // Real country roads are mostly dark. A few lamps keep every part of the map from being black.
  country: [80, 120, Infinity],
};
type Setting = keyof typeof LAMP_GAP_M;

const AROUND_M = 60; // how far to look for the buildings that make a street part of a town
const TOWN_BUILDINGS = 3;
const CENTRE_SHOPS = 5;
const KERB_M = 1.2; // from the edge of the road to the lamp
const APART = 0.6; // share of the gap that two lamps of different streets must keep
const STEP_M = 2;
const STRAIGHT_ON = -0.5; // how far a street may bend at a junction and still be one street

// What a lamp keeps clear of, in metres.
export const CLEAR_M = {
  building: 1,
  park: 0.3,
  road: 0.5,
  path: 0.6,
  water: 0.5,
  rail: 4,
  post: 2.5,
};

export interface LampGround {
  roads: (RoadIn & { name?: string })[];
  plots: (Pick<Plot, "k" | "n" | "a"> & { g: LL[] })[];
  water: LL[][];
  rail: LL[][];
  /** Any other shapes to stay off: platforms, and models that reach past their plot. */
  solid: LL[][];
  /** Things on the pavement already: bus stops, traffic lights. */
  posts: LL[];
  /** Lamps the map data records. They stay, unless they stand somewhere they should not. */
  real: LL[];
}

interface Shape {
  kind: "building" | "park" | "verge" | "water";
  g: LL[];
  shop: boolean;
  big: boolean;
  mid: LL;
}
interface Seg {
  a: LL;
  b: LL;
  cls: number;
}

const dist = (a: LL, b: LL) => Math.hypot(a[0] - b[0], a[1] - b[1]);

export function distToSegment(p: LL, a: LL, b: LL): number {
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  const l = dx * dx + dy * dy;
  const t = l ? Math.min(1, Math.max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l)) : 0;
  return Math.hypot(a[0] + t * dx - p[0], a[1] + t * dy - p[1]);
}

export function isInside(p: LL, g: LL[]): boolean {
  let inside = false;
  for (let i = 0, j = g.length - 1; i < g.length; j = i++) {
    const a = g[i] as LL;
    const b = g[j] as LL;
    if (a[1] > p[1] !== b[1] > p[1])
      if (p[0] < ((b[0] - a[0]) * (p[1] - a[1])) / (b[1] - a[1]) + a[0]) inside = !inside;
  }
  return inside;
}

/** Within this many metres of a shape, or inside it. */
export const touches = (p: LL, g: LL[], m: number) =>
  isInside(p, g) || g.some((q, i) => distToSegment(p, q, g[(i + 1) % g.length] as LL) < m);

/** Things filed by the squares they cover, to find those near a point. */
export class Squares<T> {
  private cells = new Map<string, T[]>();
  constructor(private size: number) {}
  add(item: T, line: LL[], margin: number) {
    const xs = line.map((p) => p[0]);
    const ys = line.map((p) => p[1]);
    const cell = (v: number) => Math.floor(v / this.size);
    const min = (v: number[]) => cell(v.reduce((a, b) => Math.min(a, b), Infinity) - margin);
    const max = (v: number[]) => cell(v.reduce((a, b) => Math.max(a, b), -Infinity) + margin);
    for (let x = min(xs); x <= max(xs); x++)
      for (let y = min(ys); y <= max(ys); y++) {
        const held = this.cells.get(`${x}_${y}`);
        if (held) held.push(item);
        else this.cells.set(`${x}_${y}`, [item]);
      }
  }
  at(p: LL): T[] {
    return this.cells.get(`${Math.floor(p[0] / this.size)}_${Math.floor(p[1] / this.size)}`) ?? [];
  }
}

/**
 * Green space that is only the land beside a road: fields, woods and grass verges. Parks, pitches,
 * churchyards and the like are kept free of lamps altogether.
 */
export const isVerge = (p: { n?: string }) => !p.n || p.n === "Farmland" || p.n === "Meadow";

/** Joins pieces of road that carry straight on into whole streets, so the gaps run through. */
export function joinRoads(roads: (RoadIn & { name?: string })[]): RoadIn[] {
  type Piece = { cls: number; name: string; line: LL[]; used: boolean };
  const pieces: Piece[] = roads
    .filter((r) => r.line.length > 1)
    .map((r) => ({ cls: r.cls, name: r.name ?? "", line: r.line, used: false }));
  const key = (p: LL) => `${Math.round(p[0] * 2)}_${Math.round(p[1] * 2)}`; // half a metre
  const ends = new Map<string, Piece[]>();
  for (const p of pieces)
    for (const at of [p.line[0] as LL, p.line[p.line.length - 1] as LL])
      ends.set(key(at), [...(ends.get(key(at)) ?? []), p]);

  const extend = (line: LL[], of: Piece): LL[] => {
    for (;;) {
      const end = line[line.length - 1] as LL;
      const before = line[line.length - 2] as LL;
      let best: { p: Piece; next: LL[]; bend: number } | null = null;
      for (const p of ends.get(key(end)) ?? []) {
        if (p.used || p.cls !== of.cls || p.name !== of.name) continue;
        const next = key(p.line[0] as LL) === key(end) ? p.line : [...p.line].reverse();
        const to = next[1] as LL;
        const size = dist(end, before) * dist(to, end) || 1;
        const bend =
          ((before[0] - end[0]) * (to[0] - end[0]) + (before[1] - end[1]) * (to[1] - end[1])) /
          size;
        if (bend < (best?.bend ?? STRAIGHT_ON)) best = { p, next, bend };
      }
      if (!best) return line;
      best.p.used = true;
      line.push(...best.next.slice(1));
    }
  };
  const out: RoadIn[] = [];
  for (const p of pieces) {
    if (p.used) continue;
    p.used = true;
    const forward = extend([...p.line], p);
    out.push({ cls: p.cls, line: extend(forward.reverse(), p) });
  }
  return out;
}

/** Where lamps may stand, and how closely. All in metres from the ground's origin. */
export function surveyLamps(ground: LampGround, origin: LL) {
  const m = (p: LL): LL => [(p[0] - origin[0]) * KX, (p[1] - origin[1]) * KY];
  const shapes = new Squares<Shape>(30);
  const buildings = new Squares<Shape>(AROUND_M);
  const lines = new Squares<Seg>(30);
  const rails = new Squares<Seg>(30);
  const posts = new Squares<LL>(30);

  const addShape = (kind: Shape["kind"], ring: LL[], shop = false, big = false) => {
    const g = ring.map(m);
    const mid: LL = [
      g.reduce((n, p) => n + p[0], 0) / (g.length || 1),
      g.reduce((n, p) => n + p[1], 0) / (g.length || 1),
    ];
    const shape = { kind, g, shop, big, mid };
    shapes.add(shape, g, 2);
    if (big) buildings.add(shape, [mid], AROUND_M);
  };
  for (const p of ground.plots) {
    if (p.k === "park") addShape(isVerge(p) ? "verge" : "park", p.g);
    else addShape("building", p.g, p.k === "shop", p.k !== "small" && p.a > 30);
  }
  for (const g of ground.water) addShape("water", g);
  for (const g of ground.solid) addShape("building", g);
  for (const c of ground.posts) posts.add(m(c), [m(c)], CLEAR_M.post);
  const addLine = (to: Squares<Seg>, line: LL[], cls: number) => {
    for (let i = 1; i < line.length; i++) {
      const a = m(line[i - 1] as LL);
      const b = m(line[i] as LL);
      to.add({ a, b, cls }, [a, b], 6);
    }
  };
  for (const r of ground.roads) addLine(lines, r.line, r.cls);
  for (const l of ground.rail) addLine(rails, l, 0);

  /** Whether a lamp can stand here. `onVerge` allows the green strip beside a road. */
  const isFree = (p: LL, onVerge: boolean): boolean => {
    for (const s of shapes.at(p)) {
      if (s.kind === "building" && touches(p, s.g, CLEAR_M.building)) return false;
      if (s.kind === "water" && touches(p, s.g, CLEAR_M.water)) return false;
      if (s.kind === "park" && touches(p, s.g, CLEAR_M.park)) return false;
      if (s.kind === "verge" && !onVerge && isInside(p, s.g)) return false;
    }
    for (const s of lines.at(p)) {
      const half = ROAD_HALF_M[s.cls];
      const clear = half === undefined ? CLEAR_M.path : half + CLEAR_M.road;
      if (distToSegment(p, s.a, s.b) < clear) return false;
    }
    if (rails.at(p).some((s) => distToSegment(p, s.a, s.b) < CLEAR_M.rail)) return false;
    return !posts.at(p).some((q) => dist(p, q) < CLEAR_M.post);
  };

  const settings = new Map<string, Setting>();
  const settingAt = (p: LL): Setting => {
    const key = `${Math.round(p[0] / 10)}_${Math.round(p[1] / 10)}`;
    let s = settings.get(key);
    if (!s) {
      const near = buildings.at(p).filter((b) => dist(b.mid, p) < AROUND_M);
      const shops = near.filter((b) => b.shop).length;
      s = shops >= CENTRE_SHOPS ? "centre" : near.length >= TOWN_BUILDINGS ? "town" : "country";
      settings.set(key, s);
    }
    return s;
  };
  return { m, isFree, settingAt };
}

/** Lamps along every street, on alternate sides, clear of buildings, parks, water and roads. */
export function planLamps(ground: LampGround): LL[] {
  const origin = ground.roads[0]?.line[0] ?? [0, 0];
  const { m, isFree, settingAt } = surveyLamps(ground, origin);
  const placed = new Squares<LL>(30);
  const out: LL[] = [];
  const crowded = (p: LL, gap: number) => placed.at(p).some((q) => dist(p, q) < gap);
  const put = (p: LL) => {
    placed.add(p, [p], 80);
    out.push([origin[0] + p[0] / KX, origin[1] + p[1] / KY]);
  };
  for (const c of ground.real) {
    const p = m(c);
    if (isFree(p, false) && !crowded(p, 10)) put(p);
  }

  const streets = joinRoads(
    ground.roads.filter((r) => r.cls <= 2).map((r) => ({ ...r, line: r.line.map(m) })),
  ).sort((a, b) => a.cls - b.cls); // main roads choose first
  for (const { cls, line } of streets) {
    const side = (ROAD_HALF_M[cls] ?? 1.5) + KERB_M;
    let since: number | null = null; // metres since the last lamp
    let left = 1;
    for (let k = 1; k < line.length; k++) {
      const a = line[k - 1] as LL;
      const b = line[k] as LL;
      const len = dist(a, b);
      if (len < 0.01) continue;
      const ux = (b[0] - a[0]) / len;
      const uy = (b[1] - a[1]) / len;
      const steps = Math.max(1, Math.round(len / STEP_M));
      for (let i = 0; i < steps; i++) {
        const s = ((i + 0.5) / steps) * len;
        const at: LL = [a[0] + ux * s, a[1] + uy * s];
        const gap = LAMP_GAP_M[settingAt(at)][cls] ?? Infinity;
        since = (since ?? (gap < Infinity ? gap / 2 : 0)) + len / steps;
        if (since < gap) continue;
        // The other side will do when this one is taken, and the verge of a public road when both
        // are green. If neither works, the next step tries a little further on.
        const beside = (hand: number): LL => [at[0] - uy * side * hand, at[1] + ux * side * hand];
        const room = [left, -left].filter((hand) => !crowded(beside(hand), gap * APART));
        const hand =
          room.find((h) => isFree(beside(h), false)) ??
          (cls < 2 ? room.find((h) => isFree(beside(h), true)) : undefined);
        if (hand === undefined) continue;
        put(beside(hand));
        since = 0;
        left = -hand;
      }
    }
  }
  return out;
}
