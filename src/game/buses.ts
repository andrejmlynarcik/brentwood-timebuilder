// Real bus lines: which stops each one serves, the way it drives between them, and the buses
// running on it. Pure TypeScript: no React, no map imports.
// Lines, stops and stop order in Essex: bustimes.org timetables, December 2026. Stop positions, and
// everything about the lines of Bratislava, trams included: OpenStreetMap. Both are put together by tools/osm/network.py from tools/osm/bus_lines.txt.
import { tileIdAt, type TileId } from "./grid";
import { CITY, ofCity } from "./city";
import brentwood from "./busLines.json";
import bratislava from "./bratislava/busLines.json";
import london from "./london/busLines.json";
import { LINE_STOCK, type StockId } from "./bratislava/fleet";
import { newVehicle, type Graph, type LL, type Traffic, type Vehicle } from "./traffic";

const raw = ofCity<{ stops: object; lines: unknown[] }>({ brentwood, bratislava, london });

export interface BusStop {
  name: string;
  c: LL;
}

export interface BusRoute {
  no: string;
  ends: string; // "Romford to Brentwood"
  operator:
    | "Stagecoach London"
    | "Arriva London"
    | "Blue Triangle"
    | "First Essex"
    | "NIBSbuses"
    | "Central Connect"
    | "Brentwood Community Transport"
    | "London Buses"
    | "DPB";
  doubleDecker?: boolean;
  /** Runs on the tram tracks. */
  tram?: boolean;
  buses: number;
  /**
   * Stop codes in the order they are served, for each stretch the line runs on the map. An empty
   * code at either end means that the bus comes from, or goes on to, places beyond the map. A
   * trip that ends at the stop it began at goes round and round.
   */
  trips: string[][];
}

/** Every stop a line calls at, by its national stop code. */
export const BUS_STOPS: ReadonlyMap<string, BusStop> = new Map(
  Object.entries(raw.stops as unknown as Record<string, [string, number, number]>).map(
    ([code, [name, lon, lat]]) => [code, { name, c: [lon, lat] }],
  ),
);

/** Every public line on the map; school-day-only, summer-only and night services are left out. */
export const BUS_ROUTES = raw.lines as BusRoute[];

const stopTiles = new Map<BusRoute, TileId[]>();
/** The tile each stop of a line is on, once per stop. */
export function tilesOfStops(route: BusRoute): TileId[] {
  let tiles = stopTiles.get(route);
  if (!tiles) {
    tiles = [...new Set(route.trips.flat())].flatMap((code) => {
      const stop = BUS_STOPS.get(code);
      return (stop && tileIdAt(stop.c)) ?? [];
    });
    stopTiles.set(route, tiles);
  }
  return tiles;
}

/** The type of vehicle of each line, one after the other, where they are modelled one by one. */
const TYPES = ofCity<Record<string, StockId[]>>({ brentwood: {}, bratislava: LINE_STOCK, london: {} });
export const typesOn = (route: BusRoute): StockId[] => TYPES[route.no] ?? [];

export interface BusTrip {
  nodes: number[];
  /** Metres from the start of the trip to each node. */
  cum: number[];
  /** Halts in travel order: s metres along the stretch from nodes[i] to nodes[i + 1]. */
  halts: { i: number; s: number; stop: BusStop }[];
  /** Ends where it began, so the bus goes straight round again. */
  round?: boolean;
  /** When this is the part of a trip on open land: that trip, and how many stretches it skips. */
  part?: { of: BusTrip; from: number };
}
export interface BusPlan {
  route: BusRoute;
  trips: BusTrip[];
}

/** What a bus on the road carries: its trip, and how far along it is. */
export interface BusRun {
  route: BusRoute;
  stock?: StockId | undefined;
  trip: BusTrip;
  planned: number; // stretches already handed out as the next one to drive
  at: number; // stretch the bus is on now
  halt: number; // next halt
}

/** A trip as network.json has it: steps from node to node, and each halt's stretch and place. */
export interface RawDrive {
  nodes: number[];
  halts: number[]; // stretch, decimetres along it, stretch, ...
  round?: boolean;
}

export const packDrive = ({ nodes, halts, round }: BusTrip): RawDrive => ({
  nodes: nodes.map((x, i) => x - (nodes[i - 1] ?? 0)),
  halts: halts.flatMap((h) => [h.i, Math.round(h.s * 10)]),
  ...(round ? { round } : {}),
});

function unpackDrive(g: Graph, drive: RawDrive, codes: string[]): BusTrip | null {
  let at = 0;
  const nodes = drive.nodes.map((step) => (at += step));
  const cum = [0];
  for (let i = 1; i < nodes.length; i++) {
    const e = g.adj[nodes[i - 1] as number]?.find((x) => x.to === nodes[i]);
    if (!e) return null;
    cum.push((cum[i - 1] ?? 0) + e.len);
  }
  const halts = codes
    .flatMap((code) => BUS_STOPS.get(code) ?? [])
    .map((stop, k) => {
      return { i: drive.halts[k * 2] ?? 0, s: (drive.halts[k * 2 + 1] ?? 0) / 10, stop };
    });
  return { nodes, cum, halts, ...(drive.round ? { round: true } : {}) };
}

/** The numbers of the lines that call on a tile. */
export const linesAt = (tile: TileId): string[] =>
  BUS_ROUTES.filter((r) => tilesOfStops(r).includes(tile)).map((r) => r.no);

/** How these routes drive. Any that do not fit the roads are left out. */
export function busPlans(
  g: Graph,
  drives: Record<string, RawDrive[]>,
  routes: BusRoute[],
): BusPlan[] {
  return routes.flatMap((route) => {
    const trips = (drives[route.no] ?? []).map((d, k) => unpackDrive(g, d, route.trips[k] ?? []));
    return trips.length && trips.every((t) => t !== null) ? [{ route, trips }] : [];
  });
}

const GAP_M = 150; // a bus that leaves open land for less than this is not taken off the road

/** The parts of a trip that run over open land, each with a stretch either side to come and go on. */
export function openParts(trip: BusTrip, isOpen: (node: number) => boolean): BusTrip[] {
  const spans: [number, number][] = [];
  const lastNode = trip.nodes.length - 1;
  trip.nodes.forEach((node, i) => {
    if (!isOpen(node)) return;
    const span = spans[spans.length - 1];
    const shut = span ? (trip.cum[i - 1] ?? 0) - (trip.cum[span[1]] ?? 0) : 0;
    if (span && shut < GAP_M) span[1] = i;
    else spans.push([i, i]);
  });
  return spans.map(([a, b]) => {
    const from = Math.max(0, a - 1);
    const to = Math.min(lastNode, b + 1);
    if (from === 0 && to === lastNode) return trip;
    return {
      nodes: trip.nodes.slice(from, to + 1),
      cum: trip.cum.slice(from, to + 1),
      halts: trip.halts.flatMap((h) => (h.i >= from && h.i < to ? [{ ...h, i: h.i - from }] : [])),
      part: { of: trip, from },
    };
  });
}

/** One bus in service, on open land or waiting to come back onto it. */
export interface Bus {
  plan: BusPlan;
  stock?: StockId | undefined;
  /** The parts of its trips on open land, in the order it drives them. */
  parts: BusTrip[];
  trip: number; // which of those it is on
  away: number; // seconds until it is back
  vehicle: Vehicle | null;
  rank: number; // buses with a low rank run even at quiet hours
}

export const BUS_STOP_WAIT_S = 4;
export const BUS_AWAY_S = 20; // at most: nobody waits for a bus to cross land they cannot see
const BUS_AWAY_SPEED = 9; // m/s
const BUS_PACE = 0.85;
const ENTRY_SPEED = 7; // m/s
const HALT_REACHED_M = 0.05;

function enter(g: Graph, bus: Bus, at: number): Vehicle | null {
  const trip = bus.parts[bus.trip];
  const from = trip?.nodes[at];
  const to = trip?.nodes[at + 1];
  const e = from === undefined ? undefined : g.adj[from]?.find((x) => x.to === to);
  if (!trip || from === undefined || !e) return null;
  const halt = trip.halts.findIndex((h) => h.i >= at);
  return {
    ...newVehicle("bus", from, e),
    speed: ENTRY_SPEED,
    pace: BUS_PACE,
    tint: bus.rank,
    run: {
      route: bus.plan.route,
      stock: bus.stock,
      trip,
      planned: at + 1,
      at,
      halt: halt < 0 ? trip.halts.length : halt,
    },
  };
}

const lengthOf = (t: BusTrip) => (t.cum[t.cum.length - 1] ?? 0) - (t.cum[0] ?? 0);

/** The buses of a route, spread evenly along the parts of it on open land. */
export function startBuses(g: Graph, plan: BusPlan, isOpen: (node: number) => boolean): Bus[] {
  const parts = plan.trips.flatMap((t) => openParts(t, isOpen));
  const total = parts.reduce((m, t) => m + lengthOf(t), 0);
  const types = typesOn(plan.route);
  // Bratislava's lines set off a little apart from one another, so two lines that share a street
  // (trams 4 and 9 at Centrum) never start on the same spot. Brentwood's buses keep their old start.
  const phase = CITY.id === "bratislava" ? ((Number(plan.route.no) || 0) % 7) * 0.1 : 0;
  return Array.from({ length: plan.route.buses }, (_, k) => {
    const stock = types[k % (types.length || 1)];
    const bus: Bus = { plan, stock, parts, trip: 0, away: 0, vehicle: null, rank: 0 };
    let gone = total * (((k + 0.2) / plan.route.buses + phase) % 1);
    while (bus.trip < parts.length - 1 && gone > lengthOf(parts[bus.trip] as BusTrip))
      gone -= lengthOf(parts[bus.trip++] as BusTrip);
    const cum = parts[bus.trip]?.cum ?? [];
    const at = cum.findIndex((m) => m - (cum[0] ?? 0) > gone);
    bus.vehicle = enter(g, bus, Math.max(0, at - 1));
    return bus;
  });
}

/** Lets a bus run on land that has just been opened, without moving it if it is on the road. */
export function openRoads(g: Graph, bus: Bus, isOpen: (node: number) => boolean): void {
  const run = bus.vehicle?.run;
  const whole = (t: BusTrip) => t.part ?? { of: t, from: 0 };
  const parts = bus.plan.trips.flatMap((t) => openParts(t, isOpen));
  const old = run && whole(run.trip);
  const at = old ? old.from + run.at : 0;
  const trip = parts.findIndex((t) => {
    const p = whole(t);
    return p.of === old?.of && p.from <= at && at < p.from + t.nodes.length - 1;
  });
  bus.parts = parts;
  if (!run || !old || trip < 0) {
    bus.vehicle = null;
    bus.trip = Math.max(0, Math.min(bus.trip, parts.length - 1));
    return;
  }
  const next = parts[trip] as BusTrip;
  const shift = old.from - whole(next).from;
  const halted = run.trip.halts[run.halt];
  const halt = halted
    ? next.halts.findIndex((h) => h.i === halted.i + shift && h.s === halted.s)
    : next.halts.findIndex((h) => h.i > run.at + shift);
  bus.trip = trip;
  Object.assign(run, {
    trip: next,
    at: run.at + shift,
    planned: run.planned + shift,
    halt: halt < 0 ? next.halts.length : halt,
  });
}

/** Sends a bus that has come to the end of a part on to the next one. */
function leave(g: Graph, bus: Bus): void {
  const done = bus.parts[bus.trip];
  bus.vehicle = null;
  bus.trip = (bus.trip + 1) % (bus.parts.length || 1);
  const next = bus.parts[bus.trip];
  if (!done || !next) return;
  const a = done.part ?? { of: done, from: 0 };
  const b = next.part ?? { of: next, from: 0 };
  const ended = a.from + done.nodes.length === a.of.nodes.length;
  if (a.of === b.of && a.of.round && ended && b.from === 0) {
    // Straight round again: the last stretch of the trip is also its first.
    bus.away = 0;
    bus.vehicle = enter(g, bus, 1);
    return;
  }
  const gap = a.of === b.of ? (next.cum[0] ?? 0) - (done.cum[done.cum.length - 1] ?? 0) : -1;
  bus.away = gap < 0 ? BUS_AWAY_S : Math.min(BUS_AWAY_S, gap / BUS_AWAY_SPEED);
}

/**
 * Halts buses at their stops, tells them how far the next one is, and takes them off and onto the
 * road. Runs before the vehicles move.
 */
export function stepBuses(sim: Traffic, dt: number): void {
  for (const bus of sim.buses) {
    const v = bus.vehicle;
    if (!v?.run) {
      bus.away -= dt;
      if (bus.away > 0) continue;
      bus.vehicle = enter(sim.graph, bus, 0);
      if (bus.vehicle) sim.vehicles.push(bus.vehicle);
      continue;
    }
    const { run } = v;
    const { nodes, cum, halts } = run.trip;
    while (run.at < nodes.length - 2 && (nodes[run.at] !== v.from || nodes[run.at + 1] !== v.to))
      run.at++;
    const gone = (cum[run.at] ?? 0) + v.s;
    const next = () => {
      const h = halts[run.halt];
      return h && (cum[h.i] ?? 0) + h.s - gone;
    };
    let left = next();
    if (left !== undefined && left < HALT_REACHED_M) {
      run.halt++;
      v.wait = BUS_STOP_WAIT_S;
      left = next();
    }
    if (left === undefined) delete v.haltIn;
    else v.haltIn = left;
    if (run.at === nodes.length - 2 && v.s >= v.len && v.wait <= 0) {
      sim.vehicles.splice(sim.vehicles.indexOf(v), 1);
      leave(sim.graph, bus);
      if (bus.vehicle) sim.vehicles.push(bus.vehicle);
    }
  }
}
