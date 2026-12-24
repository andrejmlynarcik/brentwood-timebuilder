// Street life: traffic lights, cars, buses and trains. Pure TypeScript: no React, no map imports.
import { planBuses, startBuses, stepBuses, type Bus, type BusRun } from "./buses";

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
export const TRAIN_STOP_WAIT_S = 8;
const CAR_SPEED = [11, 9, 6]; // m/s by road class
const CLASS_PULL = [6, 3, 1]; // how strongly a turn prefers bigger roads
const LANE_OFFSET = [2.6, 1.8, 1]; // metres left of the centre line (UK: drive on the left)
const SIGNAL_SNAP_M = 20;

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
  index: Map<string, number>; // node at "lon,lat"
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
  return { pos, origin, adj, signal, index };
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
  run?: BusRun; // buses only: the route being driven
}

interface Track {
  pts: LL[]; // metres
  cum: number[];
  total: number;
  stopAt: number; // metres along the track, level with the station
}

export interface Train {
  track: number;
  dir: 1 | -1;
  s: number; // position of the front, metres along the track
  wait: number;
  called: boolean; // has already stopped at the station on this run
}

export const TRAIN_CARS = 5;
export const TRAIN_CAR_M = 22;
const TRAIN_LEN = TRAIN_CARS * TRAIN_CAR_M;
const TRAIN_SPEED = 24;

export interface Traffic {
  graph: Graph;
  vehicles: Vehicle[];
  buses: Bus[]; // every bus in service, including those off the map
  tracks: Track[];
  trains: Train[];
  t: number;
  rand: () => number;
}

function mulberry(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let x = Math.imul(a ^ (a >>> 15), 1 | a);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Picks the next stretch of road at a junction. Buses follow their route, and get null where it
 * leaves the map; everyone else goes mostly straight on, mostly along bigger roads.
 */
function nextEdge(
  g: Graph,
  from: number,
  at: number,
  run: BusRun | undefined,
  rand: () => number,
): Edge | null {
  const all = g.adj[at] ?? [];
  if (run) {
    const to = run.trip.nodes[run.planned + 1];
    const e = all.find((x) => x.to === to);
    if (!e) return null;
    run.planned++;
    return e;
  }
  let options = all.filter((e) => e.to !== from);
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

function makeTrack(line: LL[], origin: LL, station: LL | null): Track {
  const pts = line.map((p): LL => [(p[0] - origin[0]) * KX, (p[1] - origin[1]) * KY]);
  const cum = [0];
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1] as LL;
    const b = pts[i] as LL;
    cum.push((cum[i - 1] ?? 0) + Math.hypot(b[0] - a[0], b[1] - a[1]));
  }
  const total = cum[cum.length - 1] ?? 0;
  let stopAt = total / 2;
  if (station) {
    const sm: LL = [(station[0] - origin[0]) * KX, (station[1] - origin[1]) * KY];
    let bestD = Infinity;
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1] as LL;
      const b = pts[i] as LL;
      const dx = b[0] - a[0];
      const dy = b[1] - a[1];
      const l2 = dx * dx + dy * dy || 1;
      const f = Math.min(1, Math.max(0, ((sm[0] - a[0]) * dx + (sm[1] - a[1]) * dy) / l2));
      const d = Math.hypot(a[0] + dx * f - sm[0], a[1] + dy * f - sm[1]);
      if (d < bestD) {
        bestD = d;
        stopAt = (cum[i - 1] ?? 0) + Math.sqrt(l2) * f;
      }
    }
  }
  return { pts, cum, total, stopAt };
}

export function createTraffic(
  roads: RoadIn[],
  street: StreetData,
  opts: { cars: number; buses: boolean; seed?: number },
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
  const spawn = (pool: number[]) => {
    const from = pool[Math.floor(rand() * pool.length)];
    if (from === undefined) return;
    const edges = graph.adj[from] ?? [];
    const e = edges[Math.floor(rand() * edges.length)];
    if (!e) return;
    vehicles.push({
      kind: "car",
      from,
      to: e.to,
      s: rand() * e.len * 0.5,
      len: e.len,
      cls: e.cls,
      pace: 0.85 + rand() * 0.3,
      wait: 0,
      tint: Math.floor(rand() * 1000),
    });
  };
  // Most cars start on the bigger roads, where real traffic is.
  for (let i = 0; i < opts.cars; i++)
    spawn(i % 4 === 0 || !mainNodes.length ? anyNodes : mainNodes);
  const buses = opts.buses ? startBuses(graph, planBuses(graph, roads)) : [];
  for (const b of buses) if (b.vehicle) vehicles.push(b.vehicle);

  // Trains stop level with the middle of the platforms; the station point itself marks the entrance.
  const platformPts = street.platforms.flatMap((p) => p.g);
  const halt: LL | null = platformPts.length
    ? [
        platformPts.reduce((x, p) => x + p[0], 0) / platformPts.length,
        platformPts.reduce((x, p) => x + p[1], 0) / platformPts.length,
      ]
    : (street.station?.c ?? null);
  const tracks = street.tracks.map((t) => makeTrack(t, graph.origin, halt));
  const trains: Train[] = [];
  const first = tracks[0];
  const last = tracks[tracks.length - 1];
  if (first) trains.push({ track: 0, dir: 1, s: Math.max(0, first.stopAt - 500), wait: 0, called: false });
  if (last && tracks.length > 1)
    trains.push({
      track: tracks.length - 1,
      dir: -1,
      s: Math.min(last.total, last.stopAt + 1100),
      wait: 0,
      called: false,
    });
  return { graph, vehicles, buses, tracks, trains, t: 0, rand };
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
    const e = nextEdge(g, v.from, v.to, v.run, sim.rand);
    if (!e) continue;
    v.from = v.to;
    v.to = e.to;
    v.len = e.len;
    v.cls = e.cls;
    v.s = 0;
  }
  stepBuses(sim, dt);
  for (const tr of sim.trains) {
    const track = sim.tracks[tr.track];
    if (!track) continue;
    if (tr.wait > 0) {
      tr.wait -= dt;
      continue;
    }
    // The train stops with its middle level with the station.
    const target = track.stopAt + (tr.dir * TRAIN_LEN) / 2;
    const ahead = (target - tr.s) * tr.dir;
    const speed = Math.min(TRAIN_SPEED, 2 + Math.abs(ahead) * 0.22);
    const move = speed * dt;
    if (!tr.called && ahead <= move) {
      tr.s = target;
      tr.called = true;
      tr.wait = TRAIN_STOP_WAIT_S;
      continue;
    }
    tr.s += move * tr.dir;
    const gone = tr.dir === 1 ? tr.s - TRAIN_LEN > track.total : tr.s + TRAIN_LEN < 0;
    if (gone) {
      tr.s = tr.dir === 1 ? 0 : track.total;
      tr.called = false;
      tr.wait = 12 + sim.rand() * 20;
    }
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

/** Where each carriage of a train is; carriages beyond the ends of the track are left out. */
export function trainPoses(sim: Traffic, tr: Train): Pose[] {
  const track = sim.tracks[tr.track];
  if (!track || tr.wait > 0 && !tr.called) return [];
  const out: Pose[] = [];
  for (let i = 0; i < TRAIN_CARS; i++) {
    const s = tr.s - tr.dir * (i + 0.5) * TRAIN_CAR_M;
    if (s < 0 || s > track.total) continue;
    let k = 1;
    while (k < track.cum.length - 1 && (track.cum[k] ?? 0) < s) k++;
    const a = track.pts[k - 1] as LL;
    const b = track.pts[k] as LL;
    const seg = (track.cum[k] ?? 0) - (track.cum[k - 1] ?? 0) || 1;
    const f = (s - (track.cum[k - 1] ?? 0)) / seg;
    const ux = ((b[0] - a[0]) / seg) * tr.dir;
    const uy = ((b[1] - a[1]) / seg) * tr.dir;
    out.push({
      c: [
        sim.graph.origin[0] + (a[0] + (b[0] - a[0]) * f) / KX,
        sim.graph.origin[1] + (a[1] + (b[1] - a[1]) * f) / KY,
      ],
      ux,
      uy,
    });
  }
  return out;
}

/** The vehicles out on the road when only this share of them is driving (0 to 1). */
export function activeVehicles(sim: Traffic, share: number): Vehicle[] {
  const k = Math.min(1, Math.max(0, share));
  const cars = Math.ceil(sim.vehicles.filter((v) => v.kind === "car").length * k);
  const buses = Math.ceil(sim.buses.length * k);
  let seen = 0;
  // Buses go by rank, not order, so none vanishes mid-road when another leaves the map.
  return sim.vehicles.filter((v) => (v.kind === "bus" ? v.tint < buses : seen++ < cars));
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
