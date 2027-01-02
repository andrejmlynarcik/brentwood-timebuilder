// Street life: traffic lights, cars and buses (trains: trains.ts). Pure TypeScript: no React, no map imports.
import { STOCK } from "./bratislava/fleet";
import { CAR_KINDS, CAR_SCALE, carFor } from "./carFleet";
import { CITY } from "./city";
import { PARKED } from "./parked";
import {
  BUS_ROUTES,
  openRoads,
  busPlans,
  startBuses,
  stepBuses,
  type Bus,
  type BusRun,
  type RawDrive,
} from "./buses";
import { tileIdAt, type TileId } from "./grid";
import { buildSignals, headAspect, legKey, type Signals } from "./signals";
import { findRank, stepCabs, type CabRun, type Rank } from "./taxis";

export type LL = [number, number];

export interface StreetData {
  signals: LL[];
  stops: { c: LL; name: string }[];
  platforms: { ref: string; roof: boolean; g: LL[] }[];
  station: { c: LL; name: string; line: string } | null;
  tracks: LL[][];
}

export const EMPTY_STREET: StreetData = {
  signals: [],
  stops: [],
  platforms: [],
  station: null,
  tracks: [],
};

// Metres per degree at the city's latitude.
export const KX = CITY.kx;
export const KY = 110540;

/** Gap left between a stopped vehicle's nose and the stop line. */
export const STOP_GAP_M = 1;
const CAR_SPEED = [11, 9, 6, 10]; // m/s by road class; the last is for trams
/** The class of tram tracks. */
export const TRAM = 3;
const CLASS_PULL = [16, 4, 1]; // how strongly a turn prefers bigger roads
const LANE_OFFSET = [1.75, 1.25, 0.8, 0].map((m) => m * CITY.hand); // metres left of the centre line
/** The place on the middle line of the road beside a vehicle in its lane. */
export const midRoad = ({ c, ux, uy }: Pose, cls: number): LL => {
  const off = LANE_OFFSET[cls] ?? 0;
  return [c[0] + (uy * off) / KX, c[1] - (ux * off) / KY];
};
const SIGNAL_SNAP_M = 20;
const ACCEL = 2.2; // m/s²
const BRAKE = 3; // comfortable braking, m/s²
const HARD_BRAKE = 4.5; // drivers who would need more than this carry on through amber
const FOLLOW_GAP_M = 1.8; // bumper to bumper in a queue
const PARKED_ON_M = 3.5; // a car whose middle is this close to a road leaves no room to pass
const PLAN_M = 60; // how far ahead each driver has decided the way
const TRAIL_M = 22; // how much road behind is remembered, for the rear axle
const TURN_SPEED = 4.5; // m/s round a sharp corner
export const VEHICLE_LEN_M = { car: 5.6, cab: 5.8, bus: 11.2 };
/** The lengths of the parts a vehicle bends between, front first. */
export const partsOf = (v: Vehicle): number[] =>
  v.run?.stock ? STOCK[v.run.stock].parts : [v.size ?? VEHICLE_LEN_M[v.kind]];
export const lengthOf = (v: Vehicle) => partsOf(v).reduce((m, l) => m + l, 0);

export interface Edge {
  to: number;
  len: number;
  cls: number;
  wrongWay?: boolean; // against a one-way road
  busOnly?: boolean; // or closed to cars because parked ones stand on it
  site?: number; // on pavements only: a zebra, and the lights that stop the cars for it
}

export interface Graph {
  pos: LL[]; // metres from the first node
  origin: LL;
  adj: Edge[][];
  signals: Signals;
  exits: number[]; // nodes where roads run on beyond the map
  near: Map<number, [from: number, edge: Edge][]>; // roads by square: see roadsNear
  tracks: Graph["near"]; // the same for tram tracks
}

export interface RoadIn {
  cls: number;
  oneWay?: boolean; // traffic follows the order of the line
  busOnly?: boolean;
  tram?: boolean; // a tram track, which joins no road
  line: LL[];
}

/** The roads traffic runs on, joined at their ends wherever they meet. */
export interface Network {
  roads: RoadIn[];
  signals?: LL[];
  exits?: LL[]; // where roads run on beyond the map
  drives?: Record<string, RawDrive[]>; // how each bus line drives, by its number
}

/** network.json: whole millionths of a degree, as a first point and then steps. */
export interface RawNetwork {
  roads: number[][]; // class * 2 + one-way, plus 6 for buses only or 12 for trams, then the line
  signals: LL[];
  exits: LL[];
  drives: Record<string, RawDrive[]>;
  walks?: number[][]; // streets without traffic, for people: see tools/osm/walks.ts
}

export const networkFrom = (raw: RawNetwork): Network => ({
  ...raw,
  roads: raw.roads.map(([kind = 0, ...steps]) => {
    let x = 0;
    let y = 0;
    const line: LL[] = [];
    for (let i = 0; i < steps.length; i += 2) {
      x += steps[i] ?? 0;
      y += steps[i + 1] ?? 0;
      line.push([x / 1e6, y / 1e6]);
    }
    return {
      cls: kind >= 12 ? TRAM : (kind % 6) >> 1,
      line,
      ...(kind % 2 ? { oneWay: true } : {}),
      ...(kind >= 6 ? { busOnly: true } : {}),
      ...(kind >= 12 ? { tram: true } : {}),
    };
  }),
});

const SQUARE_M = 40;
const squareAt = (x: number, y: number) =>
  (Math.floor(x / SQUARE_M) + 5000) * 10000 + Math.floor(y / SQUARE_M) + 5000;

/** The stretches of road that may lie within r metres of a point, each from both its ends. */
export function* roadsNear(g: Pick<Graph, "near">, p: LL, r: number): Generator<[number, Edge]> {
  const reach = r + SQUARE_M / 2; // roads are filed at points half a square apart
  for (let x = p[0] - reach; x < p[0] + reach + SQUARE_M; x += SQUARE_M)
    for (let y = p[1] - reach; y < p[1] + reach + SQUARE_M; y += SQUARE_M)
      yield* g.near.get(squareAt(x, y)) ?? [];
}

/** Files a stretch of road by the squares it runs through, for roadsNear to find. */
export function fileRoad(by: Graph["near"], a: LL, b: LL, road: [from: number, edge: Edge]): void {
  const steps = Math.ceil(road[1].len / (SQUARE_M / 2));
  let last = -1;
  for (let k = 0; k <= steps; k++) {
    const f = k / (steps || 1);
    const square = squareAt(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f);
    if (square === last) continue;
    last = square;
    const there = by.get(square);
    if (there) there.push(road);
    else by.set(square, [road]);
  }
}

export function buildGraph(net: Network): Graph {
  const origin: LL = net.roads[0]?.line[0] ?? [0, 0];
  const toM = (p: LL): LL => [(p[0] - origin[0]) * KX, (p[1] - origin[1]) * KY];
  const index = new Map<string, number>(); // node at "lon,lat"
  const pos: LL[] = [];
  const adj: Edge[][] = [];
  // Tracks and roads cross without sharing a node, so that nothing turns from one onto the other.
  const node = (p: LL, tram = false) => {
    const key = `${tram ? "t" : ""}${p[0]},${p[1]}`;
    let i = index.get(key);
    if (i === undefined) {
      i = pos.length;
      index.set(key, i);
      pos.push(toM(p));
      adj.push([]);
    }
    return i;
  };
  const near: Graph["near"] = new Map();
  const tracks: Graph["near"] = new Map();
  const file = (from: number, e: Edge) =>
    fileRoad(e.cls === TRAM ? tracks : near, pos[from] as LL, pos[e.to] as LL, [from, e]);
  const parked = PARKED.map((p) => toM(p.c));
  /** Whether a parked car stands on the stretch between two points. */
  const taken = (a: LL, b: LL, len: number) =>
    parked.some((p) => {
      const dx = b[0] - a[0];
      const dy = b[1] - a[1];
      const along = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / len ** 2;
      const f = Math.min(1, Math.max(0, along));
      return Math.hypot(a[0] + dx * f - p[0], a[1] + dy * f - p[1]) < PARKED_ON_M;
    });
  for (const r of net.roads) {
    if (r.cls > 2 && !r.tram) continue; // footpaths carry no traffic
    for (let k = 1; k < r.line.length; k++) {
      const a = node(r.line[k - 1] as LL, r.tram);
      const b = node(r.line[k] as LL, r.tram);
      if (a === b) continue;
      const pa = pos[a] as LL;
      const pb = pos[b] as LL;
      // Not Math.hypot, which differs a hair from one browser to the next and could tip a bus route.
      const len = Math.sqrt((pb[0] - pa[0]) ** 2 + (pb[1] - pa[1]) ** 2);
      if (len < 0.01) continue;
      const shut = r.busOnly || taken(pa, pb, len);
      const common = { len, cls: r.cls, ...(shut ? { busOnly: true } : {}) };
      const out: Edge = { to: b, ...common };
      const back: Edge = { to: a, ...common, ...(r.oneWay ? { wrongWay: true } : {}) };
      (adj[a] as Edge[]).push(out);
      (adj[b] as Edge[]).push(back);
      file(a, out);
      file(b, back);
    }
  }
  const nearest = (p: LL): number[] => {
    const m = toM(p);
    let best = -1;
    let bestD = SIGNAL_SNAP_M;
    for (const [i] of roadsNear({ near }, m, SIGNAL_SNAP_M)) {
      const q = pos[i] as LL;
      const d = Math.hypot(q[0] - m[0], q[1] - m[1]);
      if (d > bestD) continue;
      bestD = d;
      best = i;
    }
    return best < 0 ? [] : [best];
  };
  const signals = buildSignals({ pos, adj, near }, (net.signals ?? []).flatMap(nearest));
  const exits = (net.exits ?? []).flatMap((p) =>
    ["", "t"].flatMap((of) => index.get(`${of}${p[0]},${p[1]}`) ?? []),
  );
  return { pos, origin, adj, signals, exits, near, tracks };
}

/** One stretch of road between two nodes, in the direction it is driven. */
export interface Leg extends Edge {
  from: number;
}

export interface Vehicle {
  kind: "car" | "cab" | "bus";
  from: number;
  to: number;
  s: number; // metres travelled along the current stretch
  len: number;
  cls: number;
  pace: number; // personal speed factor
  speed: number; // m/s
  ahead: Leg[]; // the road already chosen after this stretch
  trail: Leg[]; // the road just driven, latest first
  wait: number; // seconds left standing at a bus stop
  haltIn?: number; // metres to the next place it has to pull up, if it has one
  tint: number;
  size?: number; // metres from end to end, where it is not the usual for its kind
  run?: BusRun; // buses only: the route being driven
  cab?: CabRun; // cabs only, while they are out: the way to a customer's address and back
  side?: number; // metres to the left of its lane, for a cab pulling in or out
}

export function newVehicle(kind: Vehicle["kind"], from: number, e: Edge): Vehicle {
  return {
    kind,
    from,
    to: e.to,
    s: 0,
    len: e.len,
    cls: e.cls,
    pace: 1,
    speed: 0,
    ahead: [],
    trail: [],
    wait: 0,
    tint: 0,
  };
}

export interface Traffic {
  graph: Graph;
  drives: Record<string, RawDrive[]>;
  vehicles: Vehicle[];
  buses: Bus[]; // every bus in service, including those away from open land
  depot: Map<string, Bus[]>; // every bus of the routes that have been worked out so far
  /** Whether buses may be seen at a node. Beyond open land they are taken off the road. */
  isOpen: (node: number) => boolean;
  tileOf: (node: number) => TileId | null;
  rank: Rank | null; // the taxi rank, on networks that have it
  ridden?: Bus | null; // the one the player rides along on, which runs at any hour
  cars: CarArea | null; // null: cars drive the whole network
  t: number;
  rand: () => number;
}

/** The land cars are kept on, so that all of them are where the player can see them. */
interface CarArea {
  tiles: ReadonlySet<TileId>;
  short: number; // cars still to be sent in
  ways: [from: number, edge: Edge][]; // roads that lead onto it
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

/**
 * Picks the next stretch of road at a junction. Buses and cabs follow their route, and get null
 * where it ends; everyone else goes mostly straight on, mostly along bigger roads.
 */
function nextEdge(
  g: Graph,
  from: number,
  at: number,
  run: BusRun | CabRun | undefined,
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
  const open = all.filter((e) => !e.busOnly);
  let options = open.filter((e) => e.to !== from);
  const allowed = options.filter((e) => !e.wrongWay);
  if (allowed.length) options = allowed;
  if (options.length === 0) options = open.length ? open : all; // dead end: turn round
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
  net: Network,
  opts: { cars: number; buses: boolean; seed?: number },
): Traffic {
  const graph = buildGraph(net);
  const rand = mulberry(opts.seed ?? 1840);
  const { origin } = graph;
  const tiles = graph.pos.map((m) => tileIdAt([origin[0] + m[0] / KX, origin[1] + m[1] / KY]));
  const sim: Traffic = {
    graph,
    drives: net.drives ?? {},
    vehicles: [],
    buses: [],
    depot: new Map(),
    isOpen: () => true,
    tileOf: (node) => tiles[node] ?? null,
    rank: findRank(graph),
    cars: null,
    t: 0,
    rand,
  };
  addCars(
    sim,
    graph.pos.map((_, i) => i),
    opts.cars,
  );
  if (opts.buses) setBusFleet(sim, Object.fromEntries(BUS_ROUTES.map((r) => [r.no, r.buses])));
  return sim;
}

function sendCar(sim: Traffic, from: number, e: Edge, s: number): void {
  const pace = 0.85 + sim.rand() * 0.3;
  const tint = Math.floor(sim.rand() * 1000);
  const size = (CAR_KINDS[carFor(tint).kind]?.length ?? 0) * CAR_SCALE;
  sim.vehicles.push({ ...newVehicle("car", from, e), s, pace, tint, size });
}

/** Scatters cars over some nodes. Most start on the bigger roads, where real traffic is. */
function addCars(sim: Traffic, nodes: number[], count: number): void {
  const { graph: g, rand } = sim;
  const any = nodes.filter((i) => g.adj[i]?.some((e) => !e.busOnly));
  const main = any.filter((i) => g.adj[i]?.some((e) => e.cls <= 1 && !e.busOnly));
  for (let i = 0; i < count; i++) {
    const pool = i % 4 === 0 || !main.length ? any : main;
    const from = pool[Math.floor(rand() * pool.length)];
    if (from === undefined) return;
    const mine = (g.adj[from] ?? []).filter((e) => !e.busOnly);
    const edges = mine.filter((e) => !e.wrongWay);
    const e = edges[Math.floor(rand() * edges.length)] ?? mine[0];
    if (e) sendCar(sim, from, e, rand() * e.len * 0.5);
  }
}

const CARS_PER_KM = [5, 1.7, 0.4]; // by road class

/**
 * Keeps the cars on these tiles, as many as their roads call for but never more than max. Cars
 * already there drive on; tiles that are new to them are filled at once.
 */
export function setCarArea(sim: Traffic, tiles: ReadonlySet<TileId>, max: number): void {
  const { graph: g, tileOf } = sim;
  const inside = (i: number) => {
    const t = tileOf(i);
    return t !== null && tiles.has(t);
  };
  const before = sim.cars?.tiles ?? new Set<TileId>();
  const fresh: number[] = [];
  const ways: CarArea["ways"] = [];
  let wanted = 0;
  let wantedFresh = 0;
  g.adj.forEach((edges, i) => {
    if (!inside(i)) {
      for (const e of edges)
        if (!e.wrongWay && !e.busOnly && e.cls < 2 && inside(e.to)) ways.push([i, e]);
      return;
    }
    let here = 0;
    for (const e of edges) if (!e.busOnly) here += (e.len / 2000) * (CARS_PER_KM[e.cls] ?? 0);
    wanted += here;
    if (before.has(tileOf(i) as TileId)) return;
    fresh.push(i);
    wantedFresh += here;
  });
  const thin = Math.min(1, max / (wanted || 1));
  const target = Math.round(wanted * thin);
  const others = sim.vehicles.filter((v) => v.kind !== "car");
  const cars = sim.vehicles.filter((v) => v.kind === "car" && (inside(v.from) || inside(v.to)));
  sim.vehicles = cars.slice(0, Math.max(0, target));
  addCars(sim, fresh, Math.min(target - sim.vehicles.length, Math.round(wantedFresh * thin)));
  sim.cars = { tiles, ways, short: target - sim.vehicles.length };
  sim.vehicles.push(...others);
}

/** Takes away cars that have left their land, and sends as many in along the roads onto it. */
function recycleCars(sim: Traffic): void {
  const area = sim.cars;
  if (!area) return;
  const inside = (i: number) => {
    const t = sim.tileOf(i);
    return t !== null && area.tiles.has(t);
  };
  const all = sim.vehicles.length;
  sim.vehicles = sim.vehicles.filter((v) => v.kind !== "car" || inside(v.from) || inside(v.to));
  area.short += all - sim.vehicles.length;
  if (area.short <= 0 || !area.ways.length) return;
  // Bigger roads bring more of them; a road with a car still at its start is busy.
  const pick = () => area.ways[Math.floor(sim.rand() * area.ways.length)] as [number, Edge];
  let way = pick();
  for (let i = 0; i < 3 && way[1].cls > 0; i++) way = pick();
  const [from, e] = way;
  if (sim.vehicles.some((v) => v.from === from && v.to === e.to && v.s < 12)) return;
  sendCar(sim, from, e, 0);
  area.short--;
}

function setBuses(sim: Traffic, buses: Bus[]): void {
  // Ranks run from 0 without gaps, because activeVehicles() takes the lowest share of them.
  buses.forEach((b, i) => {
    b.rank = i;
    if (b.vehicle) b.vehicle.tint = i;
  });
  sim.buses = buses;
  const onRoad = buses.flatMap((b) => (b.vehicle ? [b.vehicle] : []));
  sim.vehicles = [...sim.vehicles.filter((v) => v.kind !== "bus"), ...onRoad];
}

/** Puts only this many buses of each route into service; the others leave the road. */
export function setBusFleet(sim: Traffic, fleet: Record<string, number>): void {
  const wanted = BUS_ROUTES.filter((r) => (fleet[r.no] ?? 0) > 0);
  for (const plan of busPlans(
    sim.graph,
    sim.drives,
    wanted.filter((r) => !sim.depot.has(r.no)),
  ))
    sim.depot.set(plan.route.no, startBuses(sim.graph, plan, sim.isOpen));
  const all = wanted.map((r) => (sim.depot.get(r.no) ?? []).slice(0, fleet[r.no]));
  // The first bus of every route comes before the second of any, so quiet hours thin them evenly.
  const most = Math.max(0, ...all.map((b) => b.length));
  setBuses(sim, Array.from({ length: most }, (_, k) => all.flatMap((b) => b[k] ?? [])).flat());
}

/** Shows buses on this land only. Those already on it drive on undisturbed. */
export function setBusLand(sim: Traffic, isOpen: (tile: TileId) => boolean): void {
  const known = new Map<TileId, boolean>();
  sim.isOpen = (node) => {
    const t = sim.tileOf(node);
    if (t === null) return false;
    if (!known.has(t)) known.set(t, isOpen(t));
    return known.get(t) === true;
  };
  for (const buses of sim.depot.values())
    for (const bus of buses) openRoads(sim.graph, bus, sim.isOpen);
  setBuses(sim, sim.buses);
}

/** Chooses the road ahead, one junction at a time, until enough of it is known. */
function planAhead(sim: Traffic, v: Vehicle): void {
  let known = v.len - v.s + v.ahead.reduce((m, l) => m + l.len, 0);
  while (known < PLAN_M) {
    const last = v.ahead[v.ahead.length - 1] ?? v;
    const e = nextEdge(sim.graph, last.from, last.to, v.run ?? v.cab, sim.rand);
    if (!e) return;
    v.ahead.push({ ...e, from: last.to });
    known += e.len;
  }
}

/** The fastest speed from which a vehicle can slow to `end` within d metres. */
const brakeTo = (d: number, end = 0) => Math.sqrt(end * end + 2 * BRAKE * Math.max(0, d));

/** Metres from a vehicle to a stretch of road it has chosen to drive, if it has. */
function wayTo(v: Vehicle, key: string): number | undefined {
  let d = -v.s;
  for (const leg of [v, ...v.ahead]) {
    if (legKey(leg.from, leg.to) === key) return d;
    d += leg.len;
  }
  return undefined;
}

/** The room a tram has behind another that comes first to where their tracks join. */
function roomToJoin(v: Vehicle, trams: Vehicle[]): number {
  let room = Infinity;
  for (const o of trams) {
    if (o === v) continue;
    let mine = -v.s;
    for (const leg of [v, ...v.ahead]) {
      const theirs = wayTo(o, legKey(leg.from, leg.to));
      if (theirs !== undefined) {
        const lead = mine - theirs || v.tint - o.tint;
        if (lead > 0)
          room = Math.min(room, mine - theirs - (lengthOf(v) + lengthOf(o)) / 2 - FOLLOW_GAP_M);
        break;
      }
      mine += leg.len;
    }
  }
  return room;
}

/** How fast a driver may go now, and how far they may move, given the road ahead. */
function limits(sim: Traffic, v: Vehicle, onLeg: Map<string, Vehicle[]>, trams: Vehicle[]) {
  const g = sim.graph;
  const half = lengthOf(v) / 2;
  let speed = (CAR_SPEED[v.cls] ?? 6) * v.pace;
  let room = Infinity;
  let start = -v.s; // where the leg being looked at begins, relative to the vehicle
  let led = false;
  if (v.haltIn !== undefined) {
    speed = Math.min(speed, brakeTo(v.haltIn, 0.3));
    room = Math.max(0, v.haltIn);
  }
  if (v.cls === TRAM) {
    const join = Math.max(0, roomToJoin(v, trams));
    speed = Math.min(speed, brakeTo(join));
    room = Math.min(room, join);
  }
  const legs: Leg[] = [v, ...v.ahead];
  for (let i = 0; i < legs.length && start < PLAN_M; i++) {
    const leg = legs[i] as Leg;
    const key = legKey(leg.from, leg.to);
    if (!led) {
      let lead: Vehicle | null = null;
      for (const o of onLeg.get(key) ?? [])
        if (o !== v && (i > 0 || o.s > v.s) && (!lead || o.s < lead.s)) lead = o;
      if (lead) {
        led = true;
        const gap = start + lead.s - half - lengthOf(lead) / 2 - FOLLOW_GAP_M;
        speed = Math.min(speed, gap > 0 ? brakeTo(gap, lead.speed) : 0);
        room = Math.min(room, Math.max(0, gap + lead.speed * 0.1));
      }
    }
    const end = start + leg.len;
    const h = g.signals.byLeg.get(key);
    if (h !== undefined) {
      const d = end - (g.signals.heads[h]?.setback ?? 0) - half - STOP_GAP_M;
      const show = headAspect(g.signals, h, sim.t);
      const held =
        d > -STOP_GAP_M && // past the line already: clear the junction
        show !== "green" &&
        !(show === "amber" && v.speed * v.speed > 2 * HARD_BRAKE * Math.max(0, d));
      if (held) {
        speed = Math.min(speed, brakeTo(d));
        room = Math.min(room, Math.max(0, d));
      }
    }
    if (i === legs.length - 1) speed = Math.min(speed, brakeTo(end)); // the way ends here
    const next = legs[i + 1];
    if (next) {
      const a = g.pos[leg.from] as LL;
      const b = g.pos[leg.to] as LL;
      const c = g.pos[next.to] as LL;
      const cos =
        ((b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])) / (leg.len * next.len);
      if (cos < 0.75 && leg.cls !== TRAM) speed = Math.min(speed, brakeTo(end, TURN_SPEED));
      speed = Math.min(speed, brakeTo(end, (CAR_SPEED[next.cls] ?? 6) * v.pace));
    }
    start = end;
  }
  return { speed, room };
}

function drive(sim: Traffic, v: Vehicle, ds: number): void {
  v.s += ds;
  while (v.s >= v.len) {
    const next = v.ahead.shift();
    if (!next) {
      v.s = v.len;
      return;
    }
    v.trail.unshift({ from: v.from, to: v.to, len: v.len, cls: v.cls });
    let kept = 0;
    v.trail = v.trail.filter((l) => (kept += l.len) - l.len < TRAIL_M);
    v.s -= v.len;
    v.from = next.from;
    v.to = next.to;
    v.len = next.len;
    v.cls = next.cls;
  }
}

/** Moves everything on by dt seconds. Only the share of vehicles that is out takes part. */
export function stepTraffic(sim: Traffic, dt: number, share = 1): void {
  sim.t += dt;
  recycleCars(sim);
  stepBuses(sim, dt);
  stepCabs(sim, dt);
  const out = activeVehicles(sim, share);
  const onLeg = new Map<string, Vehicle[]>();
  for (const v of out) {
    const key = legKey(v.from, v.to);
    const there = onLeg.get(key);
    if (there) there.push(v);
    else onLeg.set(key, [v]);
    planAhead(sim, v);
  }
  const trams = out.filter((v) => v.cls === TRAM);
  // Everyone looks before anyone moves, so the order of the list does not matter.
  const moves = out.map((v) => {
    if (v.wait > 0) {
      v.wait -= dt;
      v.speed = 0;
      return 0;
    }
    const { speed, room } = limits(sim, v, onLeg, trams);
    v.speed = Math.min(speed, v.speed + ACCEL * dt);
    return Math.min(v.speed * dt, room);
  });
  out.forEach((v, i) => drive(sim, v, moves[i] ?? 0));
}

export interface Pose {
  c: LL; // lon, lat
  ux: number; // unit heading, east
  uy: number; // unit heading, north
}

const BEND_M = 5; // corners are rounded over this distance either side of a node

/** A point in the vehicle's lane, d metres ahead of its middle (behind when negative). */
function lanePoint(g: Graph, v: Vehicle, d: number): LL {
  let leg: Leg = v;
  let s = v.s + d;
  let i = 0; // 0 is the current leg, above it the plan, below it the trail
  const at = (k: number): Leg | undefined =>
    k === 0 ? v : k > 0 ? v.ahead[k - 1] : v.trail[-k - 1];
  for (let next = at(1); s > leg.len && next; next = at(i + 1)) {
    s -= leg.len;
    leg = next;
    i++;
  }
  for (let prev = at(-1); s < 0 && prev && i <= 0; prev = at(i - 1)) {
    leg = prev;
    s += leg.len;
    i--;
  }
  const left = (l: Leg): LL => {
    const a = g.pos[l.from] as LL;
    const b = g.pos[l.to] as LL;
    const off = (LANE_OFFSET[l.cls] ?? 1) / l.len;
    return [-(b[1] - a[1]) * off, (b[0] - a[0]) * off];
  };
  // Near a node the lane slides towards the middle of the bend, so nothing jumps sideways.
  const own = left(leg);
  const reach = Math.min(BEND_M, leg.len / 2);
  const other = s < leg.len / 2 ? at(i - 1) : at(i + 1);
  const away = s < leg.len / 2 ? s : leg.len - s;
  const w = other ? 0.5 * (1 - Math.min(1, Math.max(0, away / reach))) : 0;
  const o = other ? left(other) : own;
  const a = g.pos[leg.from] as LL;
  const b = g.pos[leg.to] as LL;
  return [
    a[0] + ((b[0] - a[0]) * s) / leg.len + own[0] * (1 - w) + o[0] * w,
    a[1] + ((b[1] - a[1]) * s) / leg.len + own[1] * (1 - w) + o[1] * w,
  ];
}

/** The middles of the parts of a vehicle, front first, each on the road or track it has reached. */
export function partPoses(sim: Traffic, v: Vehicle): Pose[] {
  const g = sim.graph;
  const parts = partsOf(v);
  if (parts.length === 1) return [vehiclePose(sim, v)];
  let at = lengthOf(v) / 2;
  return parts.map((part) => {
    const front = lanePoint(g, v, at);
    const rear = lanePoint(g, v, (at -= part));
    const len = Math.hypot(front[0] - rear[0], front[1] - rear[1]) || 1;
    return {
      c: [g.origin[0] + (front[0] + rear[0]) / 2 / KX, g.origin[1] + (front[1] + rear[1]) / 2 / KY],
      ux: (front[0] - rear[0]) / len,
      uy: (front[1] - rear[1]) / len,
    };
  });
}

export function vehiclePose(sim: Traffic, v: Vehicle): Pose {
  const g = sim.graph;
  const axle = lengthOf(v) * 0.3;
  const front = lanePoint(g, v, axle);
  const rear = lanePoint(g, v, -axle);
  const a = g.pos[v.from] as LL;
  const b = g.pos[v.to] as LL;
  let ux = (b[0] - a[0]) / v.len;
  let uy = (b[1] - a[1]) / v.len;
  const span = Math.hypot(front[0] - rear[0], front[1] - rear[1]);
  if (span > axle * 0.5) {
    ux = (front[0] - rear[0]) / span;
    uy = (front[1] - rear[1]) / span;
  }
  const side = v.side ?? 0;
  const c: LL = [(front[0] + rear[0]) / 2 - uy * side, (front[1] + rear[1]) / 2 + ux * side];
  return { c: [g.origin[0] + c[0] / KX, g.origin[1] + c[1] / KY], ux, uy };
}

/** The vehicles out on the road when only this share of them is driving (0 to 1). */
export function activeVehicles(sim: Traffic, share: number): Vehicle[] {
  const k = Math.min(1, Math.max(0, share));
  const cars = Math.ceil(sim.vehicles.filter((v) => v.kind === "car").length * k);
  const buses = Math.ceil(sim.buses.length * k);
  let seen = 0;
  // Buses go by rank, not order, so none vanishes mid-road when another leaves the map. Cabs work
  // day and night.
  return sim.vehicles.filter((v) =>
    v.run ? v.tint < buses || v === sim.ridden?.vehicle : v.kind !== "car" || seen++ < cars,
  );
}
