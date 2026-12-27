// The taxi rank outside Brentwood station: the cabs that wait there and drive people about, and
// the business the player can make of it. Pure TypeScript: no React, no map imports.
// The council lists a hackney carriage stand at Brentwood Station (brentwood.gov.uk/taxi-ranks,
// 2023) but not its exact place, so the forecourt road beside the platform is a guess.
import { CITY } from "./city";
import { tileIdAt, type TileId } from "./grid";
import {
  KX,
  KY,
  newVehicle,
  roadsNear,
  type Edge,
  type Graph,
  type LL,
  type Traffic,
  type Vehicle,
} from "./traffic";

export const TAXI = {
  rank: 25_000, // price of the rank and its licence
  spaces: 8, // cars it has room for
  cars: {
    black: { price: 12_000, fare: 24, running: 150 }, // running: pounds a day while it is out
    regular: { price: 5000, fare: 13, running: 100 },
  },
  ridesPerCab: 150, // customers one driver can carry in a day
  wage: 150, // pounds a day for each driver, busy or not
  customers: { passersBy: 300, perPerson: 0.25, perTrain: 400 }, // a day
};
export type CabKind = keyof typeof TAXI.cars;

/** What the player owns of the rank. */
export interface Taxis {
  rank: boolean;
  black: number;
  regular: number;
  drivers: number;
}
export const noTaxis = (): Taxis => ({ rank: false, black: 0, regular: 0, drivers: 0 });
export const carsOf = (t: Taxis) => t.black + t.regular;
export const taxisInvested = (t: Taxis) =>
  (t.rank ? TAXI.rank : 0) + t.black * TAXI.cars.black.price + t.regular * TAXI.cars.regular.price;

export interface TaxiReport {
  customers: number; // a day who want a cab
  room: number; // customers the drivers could carry
  rides: number;
  fares: number;
  wages: number;
  running: number;
  profit: number;
}

/** A day at the rank. Drivers take the black cabs first, because those earn more. */
export function runTaxis(t: Taxis, people: number, trains: number): TaxiReport {
  const c = TAXI.customers;
  const customers = c.passersBy + people * c.perPerson + trains * c.perTrain;
  const black = Math.min(t.black, t.drivers);
  const regular = Math.min(t.regular, t.drivers - black);
  const room = (black + regular) * TAXI.ridesPerCab;
  const rides = Math.min(customers, room);
  const each = black + regular > 0 ? rides / (black + regular) : 0;
  const fares = each * (black * TAXI.cars.black.fare + regular * TAXI.cars.regular.fare);
  const wages = t.drivers * TAXI.wage;
  const running = black * TAXI.cars.black.running + regular * TAXI.cars.regular.running;
  return { customers, room, rides, fares, wages, running, profit: fares - wages - running };
}

export const RANK_AT: LL = CITY.rank; // the middle of the rank
export const RANK_TILE = tileIdAt(RANK_AT) as TileId;
/** Cabs that work the rank until the player buys it. */
export const OTHERS: Taxis = { rank: false, black: 2, regular: 2, drivers: 4 };

const SPACE_M = 6.6;
const HEAD_M = 53; // where the first cab stands, along its stretch of road
const BAY_M = -4.6 * CITY.hand; // from the lane to the bay, which is on the right of a one-way road
const LANE_M = 1.25 * CITY.hand; // the lane itself is this far left of the centre line
const PULL_OUT_M = 9; // a cab moves between lane and bay over this distance
const CLEAR_M = 12;
const SHUFFLE_SPEED = 2; // m/s, moving up the queue
const STEER_SPEED = 3.5; // m/s, sideways
const DROP_WAIT_S = 5;
const NEAREST_M = 250; // how far customers want to go
const FURTHEST_M = 1400;
const NEXT_S = [6, 20] as const; // seconds between customers

/** A cab's way out to a customer's address and back to the rank. */
export interface CabRun {
  trip: { nodes: number[]; cum: number[] };
  planned: number; // see BusRun
  at: number;
  drop: number | null; // the node on the way where the customer gets out, until they have
}

export interface Cab {
  black: boolean;
  crewed: boolean;
  vehicle: Vehicle; // drawn at the rank too, but part of the traffic only while out
  out: boolean;
}

/** What each node is reached from, and how far it is. */
type Reach = Map<number, { d: number; via: number }>;

export interface Rank {
  from: number;
  edge: Edge;
  cabs: Cab[]; // those waiting stand in this order
  next: number; // seconds until the next customer
  reach: { isOpen: Traffic["isOpen"]; there: Reach; back: Reach; ends: number[] } | null;
}

const spaceAt = (k: number) => HEAD_M - k * SPACE_M;

/** The painted lines of the rank: along its road, to the left of the centre, and half sizes. */
export function bayLines() {
  const half = SPACE_M / 2;
  const middle = BAY_M + LANE_M;
  const lines = [
    {
      at: (spaceAt(0) + spaceAt(TAXI.spaces - 1)) / 2,
      side: middle + 1.45 * CITY.hand,
      along: (SPACE_M * TAXI.spaces) / 2,
      across: 0.07,
    },
  ];
  for (let k = 0; k <= TAXI.spaces; k++)
    lines.push({ at: spaceAt(k) + half, side: middle, along: 0.07, across: 1.45 });
  return lines;
}

/** The stretch of road the rank is on, if this network has it. */
export function findRank(g: Graph): Rank | null {
  const m: LL = [(RANK_AT[0] - g.origin[0]) * KX, (RANK_AT[1] - g.origin[1]) * KY];
  let best: [number, Edge] | null = null;
  let bestD = 5;
  for (const [from, e] of roadsNear(g, m, 5)) {
    if (e.wrongWay || e.busOnly || e.len < HEAD_M) continue;
    const a = g.pos[from] as LL;
    const b = g.pos[e.to] as LL;
    const d = Math.abs((b[0] - a[0]) * (m[1] - a[1]) - (b[1] - a[1]) * (m[0] - a[0])) / e.len;
    if (d >= bestD) continue;
    bestD = d;
    best = [from, e];
  }
  return best && { from: best[0], edge: best[1], cabs: [], next: 4, reach: null };
}

/** The shortest ways over open land from a node, or to it when `back` is set. */
function reachFrom(g: Graph, start: number, isOpen: (n: number) => boolean, back: boolean): Reach {
  const done: Reach = new Map();
  const edge = new Map([[start, { d: 0, via: -1 }]]);
  while (edge.size) {
    let node = -1;
    let here = { d: Infinity, via: -1 };
    for (const [n, x] of edge) if (x.d < here.d) [node, here] = [n, x];
    edge.delete(node);
    done.set(node, here);
    for (const e of g.adj[node] ?? []) {
      const d = here.d + e.len;
      if (e.busOnly || done.has(e.to) || d > FURTHEST_M || !isOpen(e.to)) continue;
      const legal = back ? g.adj[e.to]?.some((x) => x.to === node && !x.wrongWay) : !e.wrongWay;
      if (legal && d < (edge.get(e.to)?.d ?? Infinity)) edge.set(e.to, { d, via: node });
    }
  }
  return done;
}

const chain = (reach: Reach, node: number): number[] => {
  const out: number[] = [];
  for (let n = node; n >= 0; n = reach.get(n)?.via ?? -1) out.push(n);
  return out;
};

function planTrip(sim: Traffic, rank: Rank): CabRun | null {
  const { graph: g, isOpen } = sim;
  if (rank.reach?.isOpen !== isOpen) {
    const there = reachFrom(g, rank.edge.to, isOpen, false);
    const back = reachFrom(g, rank.from, isOpen, true);
    const ends = [...there].flatMap(([n, { d }]) => (d >= NEAREST_M && back.has(n) ? [n] : []));
    rank.reach = { isOpen, there, back, ends };
  }
  const { there, back, ends } = rank.reach;
  const end = ends[Math.floor(sim.rand() * ends.length)];
  if (end === undefined) return null;
  const out = [rank.from, ...chain(there, end).reverse()];
  const nodes = [...out, ...chain(back, end).slice(1), rank.edge.to];
  const cum = [0];
  for (let i = 1; i < nodes.length; i++) {
    const e = g.adj[nodes[i - 1] as number]?.find((x) => x.to === nodes[i]);
    if (!e) return null;
    cum.push((cum[i - 1] ?? 0) + e.len);
  }
  return { trip: { nodes, cum }, planned: 1, at: 0, drop: out.length - 1 };
}

function park(rank: Rank, v: Vehicle, s: number): void {
  Object.assign(v, newVehicle("cab", rank.from, rank.edge), { s, side: BAY_M, tint: v.tint });
  delete v.cab;
  delete v.haltIn;
}

/**
 * Puts these cars at the rank, those with a driver to work. Cabs already out finish their trip.
 * Nothing stands there while its land is closed.
 */
export function setCabs(sim: Traffic, fleet: Taxis): void {
  const { rank } = sim;
  if (!rank) return;
  const open = sim.isOpen(rank.from);
  const keep: Cab[] = [];
  for (const [black, wanted] of [
    [true, fleet.black],
    [false, fleet.regular],
  ] as const) {
    const have = rank.cabs.filter((c) => c.black === black);
    for (let i = 0; i < (open ? wanted : 0); i++) {
      const cab = have[i] ?? {
        black,
        crewed: false,
        vehicle: { ...newVehicle("cab", rank.from, rank.edge), side: BAY_M, tint: i },
        out: false,
      };
      if (!have[i]) cab.vehicle.s = NaN; // it gets a space below
      cab.crewed = keep.length < fleet.drivers;
      keep.push(cab);
    }
  }
  const gone = new Set(rank.cabs.filter((c) => !keep.includes(c)).map((c) => c.vehicle));
  if (gone.size) sim.vehicles = sim.vehicles.filter((v) => !gone.has(v));
  // Those already in the queue keep their turn.
  rank.cabs = [
    ...rank.cabs.filter((c) => keep.includes(c)),
    ...keep.filter((c) => !rank.cabs.includes(c)),
  ];
  for (const [cab, k] of queue(rank)) if (Number.isNaN(cab.vehicle.s)) cab.vehicle.s = spaceAt(k);
}

/** The cabs at the rank with their spaces: drivers from the front, parked cars from the back. */
function queue(rank: Rank): [Cab, number][] {
  const waiting = rank.cabs.filter((c) => !c.out);
  const parked = waiting.filter((c) => !c.crewed);
  return [
    ...waiting.filter((c) => c.crewed).map((c, k): [Cab, number] => [c, k]),
    ...parked.map((c, k): [Cab, number] => [c, TAXI.spaces - 1 - k]),
  ];
}

/** Sends cabs out with customers, tells them where to stop, and lines them up again. */
export function stepCabs(sim: Traffic, dt: number): void {
  const { rank } = sim;
  if (!rank?.cabs.length) return;
  const line = queue(rank);
  for (const [{ vehicle: v }, k] of line) {
    const to = spaceAt(k);
    const step = SHUFFLE_SPEED * dt;
    v.s += Math.max(-step, Math.min(step, to - v.s));
  }
  rank.next -= dt;
  const head = line[0];
  if (rank.next <= 0 && head && head[0].crewed) {
    const { vehicle: v } = head[0];
    const clear = !sim.vehicles.some(
      (o) => o.from === v.from && o.to === v.to && Math.abs(o.s - v.s) < CLEAR_M,
    );
    const run = clear ? planTrip(sim, rank) : null;
    if (run) {
      v.cab = run;
      head[0].out = true;
      sim.vehicles.push(v);
      // It joins the back of the queue when it returns.
      rank.cabs = [...rank.cabs.filter((c) => c !== head[0]), head[0]];
      rank.next = NEXT_S[0] + sim.rand() * (NEXT_S[1] - NEXT_S[0]);
    }
  }
  const crewed = rank.cabs.filter((c) => c.crewed && !c.out).length;
  for (const cab of rank.cabs) {
    const v = cab.vehicle;
    const run = v.cab;
    if (!cab.out || !run) continue;
    const { nodes, cum } = run.trip;
    while (run.at < nodes.length - 2 && (nodes[run.at] !== v.from || nodes[run.at + 1] !== v.to))
      run.at++;
    const gone = (cum[run.at] ?? 0) + v.s;
    const space = spaceAt(cab.crewed ? crewed : TAXI.spaces - 1);
    const home = (cum[nodes.length - 2] ?? 0) + space - gone;
    if (run.drop !== null) {
      v.haltIn = Math.max(0, (cum[run.drop] ?? 0) - 3 - gone);
      if (v.haltIn < 0.1) {
        run.drop = null;
        v.wait = DROP_WAIT_S;
      }
    }
    if (run.drop === null) v.haltIn = Math.max(0, home);
    const out = (gone - HEAD_M) / PULL_OUT_M; // every trip starts at the head of the queue
    const left = Math.max(0, 1 - Math.max(0, out), 1 - Math.max(0, home) / PULL_OUT_M);
    // Steered at a steady rate, because its space moves when others come and go ahead of it.
    const steer = BAY_M * left * left * (3 - 2 * left) - (v.side ?? 0);
    v.side = (v.side ?? 0) + Math.max(-STEER_SPEED * dt, Math.min(STEER_SPEED * dt, steer));
    if (home < 0.1 && v.wait <= 0 && v.side - BAY_M < 0.05) {
      cab.out = false;
      sim.vehicles.splice(sim.vehicles.indexOf(v), 1);
      park(rank, v, v.s);
    }
  }
}
