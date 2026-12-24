// Street life: traffic lights, cars and buses (trains: trains.ts). Pure TypeScript: no React, no map imports.
export type LL = [number, number];

export interface StreetData {
  signals: LL[];
  lamps: LL[];
  stops: { c: LL; name: string }[];
  platforms: { ref: string; roof: boolean; g: LL[] }[];
  station: { c: LL; name: string; line: string } | null;
  tracks: LL[][];
}

export const EMPTY_STREET: StreetData = {
  signals: [],
  lamps: [],
  stops: [],
  platforms: [],
  station: null,
  tracks: [],
};

// Metres per degree at Brentwood's latitude.
export const KX = 69200;
export const KY = 110540;

/** 0 green, 1 amber, 2 red. */
export type Phase = 0 | 1 | 2;
export const SIGNAL_CYCLE_S = 24;
const GREEN_S = 10;
const AMBER_S = 2;
/** Each light runs the same cycle, shifted so neighbouring lights are out of step. */
export function signalPhase(index: number, t: number): Phase {
  const x = (((t + index * 7) % SIGNAL_CYCLE_S) + SIGNAL_CYCLE_S) % SIGNAL_CYCLE_S;
  return x < GREEN_S ? 0 : x < GREEN_S + AMBER_S ? 1 : 2;
}

/** Vehicles wait this far before a light that is not green. */
export const STOP_GAP_M = 5;
export const BUS_STOP_WAIT_S = 4;
const CAR_SPEED = [11, 9, 6]; // m/s by road class
const CLASS_PULL = [6, 3, 1]; // how strongly a turn prefers bigger roads
const LANE_OFFSET = [2.6, 1.8, 1]; // metres left of the centre line (UK: drive on the left)
const SIGNAL_SNAP_M = 20;
const STOP_SNAP_M = 30;

interface Edge {
  to: number;
  len: number;
  cls: number;
}

export interface Graph {
  pos: LL[]; // metres from the first node
  origin: LL;
  adj: Edge[][];
  signal: number[]; // signal index at this node, or -1
  stop: boolean[]; // a bus stop is beside this node
}

export interface RoadIn {
  cls: number;
  line: LL[];
}

export function buildGraph(roads: RoadIn[], street: StreetData): Graph {
  const origin: LL = roads[0]?.line[0] ?? [0, 0];
  const toM = (p: LL): LL => [(p[0] - origin[0]) * KX, (p[1] - origin[1]) * KY];
  const index = new Map<string, number>();
  const pos: LL[] = [];
  const adj: Edge[][] = [];
  const node = (p: LL) => {
    const key = `${p[0]},${p[1]}`;
    let i = index.get(key);
    if (i === undefined) {
      i = pos.length;
      index.set(key, i);
      pos.push(toM(p));
      adj.push([]);
    }
    return i;
  };
  for (const r of roads) {
    if (r.cls > 2) continue; // footpaths carry no traffic
    for (let k = 1; k < r.line.length; k++) {
      const a = node(r.line[k - 1] as LL);
      const b = node(r.line[k] as LL);
      if (a === b) continue;
      const pa = pos[a] as LL;
      const pb = pos[b] as LL;
      const len = Math.hypot(pb[0] - pa[0], pb[1] - pa[1]);
      if (len < 0.01) continue;
      (adj[a] as Edge[]).push({ to: b, len, cls: r.cls });
      (adj[b] as Edge[]).push({ to: a, len, cls: r.cls });
    }
  }
  const nearest = (p: LL, max: number) => {
    const m = toM(p);
    let best = -1;
    let bestD = max;
    for (let i = 0; i < pos.length; i++) {
      const q = pos[i] as LL;
      const d = Math.hypot(q[0] - m[0], q[1] - m[1]);
      if (d <= bestD) {
        bestD = d;
        best = i;
      }
    }
    return best;
  };
  const signal = pos.map(() => -1);
  street.signals.forEach((s, i) => {
    const n = nearest(s, SIGNAL_SNAP_M);
    if (n >= 0) signal[n] = i;
  });
  const stop = pos.map(() => false);
  for (const s of street.stops) {
    const n = nearest(s.c, STOP_SNAP_M);
    if (n >= 0) stop[n] = true;
  }
  return { pos, origin, adj, signal, stop };
}

export interface Vehicle {
  kind: "car" | "bus";
  from: number;
  to: number;
  s: number; // metres travelled along the current stretch
  len: number;
  cls: number;
  pace: number; // personal speed factor
  wait: number; // seconds left standing at a bus stop
  tint: number;
}

export interface Traffic {
  graph: Graph;
  vehicles: Vehicle[];
  t: number;
  rand: () => number;
}

export function mulberry(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let x = Math.imul(a ^ (a >>> 15), 1 | a);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}

/** Picks the next stretch of road at a junction: mostly straight on, mostly along bigger roads. */
function nextEdge(g: Graph, from: number, at: number, bus: boolean, rand: () => number): Edge | null {
  const all = g.adj[at] ?? [];
  let options = all.filter((e) => e.to !== from);
  if (bus) {
    const main = options.filter((e) => e.cls <= 1);
    if (main.length) options = main;
  }
  if (options.length === 0) options = all; // dead end: turn round
  if (options.length === 0) return null;
  const a = g.pos[from] as LL;
  const b = g.pos[at] as LL;
  const inLen = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  const weights = options.map((e) => {
    const c = g.pos[e.to] as LL;
    const cos = ((b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])) / (inLen * e.len);
    return (CLASS_PULL[e.cls] ?? 1) * (0.25 + Math.max(0, cos));
  });
  let r = rand() * weights.reduce((x, y) => x + y, 0);
  for (let i = 0; i < options.length; i++) {
    r -= weights[i] ?? 0;
    if (r <= 0) return options[i] ?? null;
  }
  return options[options.length - 1] ?? null;
}

export function createTraffic(
  roads: RoadIn[],
  street: StreetData,
  opts: { cars: number; buses: number; seed?: number },
): Traffic {
  const graph = buildGraph(roads, street);
  const rand = mulberry(opts.seed ?? 1840);
  const mainNodes: number[] = [];
  const anyNodes: number[] = [];
  graph.adj.forEach((edges, i) => {
    if (edges.length) anyNodes.push(i);
    if (edges.some((e) => e.cls <= 1)) mainNodes.push(i);
  });
  const vehicles: Vehicle[] = [];
  const spawn = (kind: Vehicle["kind"], pool: number[]) => {
    const from = pool[Math.floor(rand() * pool.length)];
    if (from === undefined) return;
    const edges = (graph.adj[from] ?? []).filter((e) => kind === "car" || e.cls <= 1);
    const e = edges[Math.floor(rand() * edges.length)] ?? graph.adj[from]?.[0];
    if (!e) return;
    vehicles.push({
      kind,
      from,
      to: e.to,
      s: rand() * e.len * 0.5,
      len: e.len,
      cls: e.cls,
      pace: (kind === "bus" ? 0.75 : 0.85) + rand() * 0.3,
      wait: 0,
      tint: Math.floor(rand() * 1000),
    });
  };
  // Most cars start on the bigger roads, where real traffic is.
  for (let i = 0; i < opts.cars; i++) spawn("car", i % 4 === 0 || !mainNodes.length ? anyNodes : mainNodes);
  for (let i = 0; i < opts.buses; i++) spawn("bus", mainNodes.length ? mainNodes : anyNodes);
  return { graph, vehicles, t: 0, rand };
}

export function stepTraffic(sim: Traffic, dt: number): void {
  sim.t += dt;
  const g = sim.graph;
  for (const v of sim.vehicles) {
    if (v.wait > 0) {
      v.wait -= dt;
      continue;
    }
    let ds = (CAR_SPEED[v.cls] ?? 6) * v.pace * dt;
    const sig = g.signal[v.to] ?? -1;
    if (sig >= 0 && signalPhase(sig, sim.t) !== 0) {
      const line = Math.max(0, v.len - STOP_GAP_M);
      if (v.s <= line) ds = Math.min(ds, line - v.s);
    }
    v.s += ds;
    if (v.s < v.len) continue;
    if (v.kind === "bus" && g.stop[v.to]) v.wait = BUS_STOP_WAIT_S;
    const e = nextEdge(g, v.from, v.to, v.kind === "bus", sim.rand);
    if (!e) continue;
    v.from = v.to;
    v.to = e.to;
    v.len = e.len;
    v.cls = e.cls;
    v.s = 0;
  }
}

export interface Pose {
  c: LL; // lon, lat
  ux: number; // unit heading, east
  uy: number; // unit heading, north
}

export function vehiclePose(sim: Traffic, v: Vehicle): Pose {
  const g = sim.graph;
  const a = g.pos[v.from] as LL;
  const b = g.pos[v.to] as LL;
  const ux = (b[0] - a[0]) / v.len;
  const uy = (b[1] - a[1]) / v.len;
  const off = LANE_OFFSET[v.cls] ?? 1;
  const s = Math.min(v.s, v.len);
  const x = a[0] + ux * s - uy * off;
  const y = a[1] + uy * s + ux * off;
  return { c: [g.origin[0] + x / KX, g.origin[1] + y / KY], ux, uy };
}

/** The vehicles out on the road when only this share of them is driving (0 to 1). */
export function activeVehicles(sim: Traffic, share: number): Vehicle[] {
  const total = { car: 0, bus: 0 };
  for (const v of sim.vehicles) total[v.kind]++;
  const seen = { car: 0, bus: 0 };
  const k = Math.min(1, Math.max(0, share));
  return sim.vehicles.filter((v) => seen[v.kind]++ < Math.ceil(total[v.kind] * k));
}

const LAMP_GAP_M = [38, 48, 75]; // by road class
const LAMP_SIDE_M = [7.5, 5.5, 3.5]; // distance from the centre line
const LAMP_CLEAR_M = 18;

/**
 * Street lamps scattered along the roads at uneven gaps, on either side. The map data only
 * records a handful of real lamps, so these fill the rest of the town; the same seed always
 * gives the same lamps.
 */
export function scatterLamps(roads: RoadIn[], real: LL[], seed = 1840): LL[] {
  const rand = mulberry(seed);
  const out: LL[] = [];
  for (const r of roads) {
    if (r.cls > 2) continue;
    const gap = LAMP_GAP_M[r.cls] ?? 60;
    const side = LAMP_SIDE_M[r.cls] ?? 4;
    let next = gap * (0.3 + rand() * 0.7);
    for (let k = 1; k < r.line.length; k++) {
      const a = r.line[k - 1] as LL;
      const b = r.line[k] as LL;
      const dx = (b[0] - a[0]) * KX;
      const dy = (b[1] - a[1]) * KY;
      const len = Math.hypot(dx, dy);
      if (len < 0.01) continue;
      while (next <= len) {
        const f = next / len;
        const flip = rand() < 0.5 ? 1 : -1;
        const p: LL = [
          a[0] + (b[0] - a[0]) * f + ((-dy / len) * side * flip) / KX,
          a[1] + (b[1] - a[1]) * f + ((dx / len) * side * flip) / KY,
        ];
        if (!real.some((q) => Math.hypot((q[0] - p[0]) * KX, (q[1] - p[1]) * KY) < LAMP_CLEAR_M)) out.push(p);
        next += gap * (0.7 + rand() * 0.6);
      }
      next -= len;
    }
  }
  return out;
}
