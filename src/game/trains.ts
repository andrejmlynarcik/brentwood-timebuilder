// The Elizabeth line from Harold Wood to Shenfield, and the London Underground where it runs in the
// open air. Pure TypeScript: no React, no map imports.
// Trains run on the real tracks and call at the real platforms: at Harold Wood and Brentwood 4
// towards Shenfield and 3 towards London, and at Shenfield 5, where they turn round. (The main
// line beside it, and the branch to Billericay, belong to other trains.)
import { KX, KY, type LL } from "./traffic";

/** Reference photos the train model was made from, shown in the map attribution. */
export const TRAIN_CREDIT =
  'Elizabeth line train model based on <a href="https://commons.wikimedia.org/wiki/File:Elizabeth_Line_Class_345_at_Reading_(cropped).jpg" target="_blank" rel="noreferrer">a 2026 photo by David Maj</a>, CC BY 4.0, and <a href="https://commons.wikimedia.org/wiki/File:Unit_345007_at_Shenfield_7th_July_2017_01.jpg" target="_blank" rel="noreferrer">a 2017 photo by Sunil060902</a>, CC BY-SA 4.0';

/** The model every Underground train is made from. */
export const S7_CREDIT =
  'London Underground trains: <a href="https://sketchfab.com/3d-models/bombardier-s7-stock-london-underground-a719cfbf1ded43f8bb163acd1e60034d" target="_blank" rel="noreferrer">Bombardier S7 Stock London Underground</a> by GrimPhoenix, <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0</a>, simplified for the game';

/** A kind of train. */
export interface Stock {
  /** Nose to tail: metres over the body ends of each car. */
  cars: number[];
  len: number;
  /** From the middle of a car to the middle of each bogie. */
  pivot: number;
  /** From the middle of the track to the edge of a platform. */
  clear: number;
}
const stock = (cars: number[], pivot: number, clear: number): Stock => ({
  cars,
  len: cars.reduce((a, b) => a + b, 0),
  pivot,
  clear,
});
/** The Elizabeth line: nine cars, 1.39 m either side of the track. */
export const CLASS_345 = stock(
  [23.615, 22.5, 22.5, 22.5, 22.5, 22.5, 22.5, 22.5, 23.615],
  7.9,
  1.42,
);
/** Every Underground line: seven cars, 1.48 m either side. */
export const S7 = stock([17.745, 16.04, 16.04, 16.04, 16.04, 16.04, 17.745], 5.3, 1.51);

export const TOP_SPEED = 27; // m/s, about 60 mph
const ACCEL = 0.9; // m/s², speeding up and braking
export const DWELL_S = 20;
const AWAY_S = 25; // at most: nobody waits for a train to cross land they cannot see
const APART_M = 40; // left between a train and the one in front, or the points it waits at
const ENTRY_CLEAR_M = 400;

// Timetable: the last train is about 01:30 and the first about 04:45.
const LAST_TRAIN_H = 1.5;
const FIRST_TRAIN_H = 4.75;
export const inService = (hour: number) => hour < LAST_TRAIN_H || hour >= FIRST_TRAIN_H;

/**
 * network.json and underground.json: both tracks side by side in the direction `down` is driven,
 * and the platform each way at each station.
 */
export interface RailwayData {
  down: LL[]; // to Shenfield
  up: LL[]; // to London
  stations: { name: string; down: LL[]; up: LL[] }[];
  /** Whether trains come back from the last platform. If not, both ends lead off the map. */
  turns?: boolean;
  /** Where each track is below ground, from one mouth to the other. */
  tunnels?: { down: [LL, LL][]; up: [LL, LL][] };
}

/** One of the two tracks, in the direction it is driven. */
export interface Line {
  pts: LL[]; // metres from the origin
  origin: LL; // lon, lat
  cum: number[];
  total: number;
  /** Metres along the track, level with the middle of each platform, in the order of calling. */
  stops: { name: string; at: number }[];
  /** Where it shares the platform track at Shenfield with the other line. */
  shared: [from: number, to: number];
  /** The stretches below ground. */
  tunnels: [from: number, to: number][];
}

export interface Train {
  line: number;
  span: number; // the stretch of open land it is on, or will be next
  out: boolean; // on the tracks, not away beyond open land
  away: number; // seconds until it may come back
  s: number; // position of the nose, metres along the track
  v: number;
  wait: number; // seconds left standing at the platform
  next: number; // next stop
}

export interface Railway {
  stock: Stock;
  turns: boolean;
  lines: Line[]; // to Shenfield, then to London
  trains: Train[];
  /** Where a nose may be for part of the train to be on open land, in the order driven. */
  spans: { line: number; from: number; to: number }[];
}

/** Nearest point to p on the stretch of a line between two of its points. */
function nearestOn(p: LL, line: LL[], from = 1, to = line.length - 1) {
  let best = { d: Infinity, q: p, i: 1, f: 0 };
  for (let i = Math.max(1, from); i <= Math.min(line.length - 1, to); i++) {
    const a = line[i - 1] as LL;
    const b = line[i] as LL;
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const f = Math.min(
      1,
      Math.max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1)),
    );
    const q: LL = [a[0] + dx * f, a[1] + dy * f];
    const d = Math.hypot(q[0] - p[0], q[1] - p[1]);
    if (d < best.d) best = { d, q, i, f };
  }
  return best;
}

const distances = (pts: LL[]) => {
  const cum = [0];
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1] as LL;
    const b = pts[i] as LL;
    cum.push((cum[i - 1] ?? 0) + Math.hypot(b[0] - a[0], b[1] - a[1]));
  }
  return cum;
};

const RAIL_STEP_M = 8;
const STATION_REACH_M = 160; // platforms lie within this of their middle
const TRACKS_CLEAR_M = 3.5; // between track centres
const SAME_TRACK_M = 2.2; // closer than this they are one track, or meeting at points

/** Evenly spaced points along a line, about RAIL_STEP_M apart. */
function resample(pts: LL[]): LL[] {
  const cum = distances(pts);
  const total = cum[cum.length - 1] ?? 0;
  const n = Math.max(1, Math.round(total / RAIL_STEP_M));
  return Array.from({ length: n + 1 }, (_, i) => pointAt({ pts, cum }, (total * i) / n));
}

interface Track {
  pts: LL[];
  platforms: { g: LL[]; mid: LL }[];
}

/** For each point of one track, the nearest point of another that runs beside it. */
function alongside(a: LL[], b: LL[]): number[] {
  let k = nearestOn(a[0] as LL, b).i;
  return a.map((p) => (k = nearestOn(p, b, k - 12, k + 12).i));
}

/**
 * The map's tracks are drawn by hand and in places run up to a metre too close to a platform or
 * to each other for a full-width train. This smooths the bends and eases them apart, except
 * near points, where they belong together.
 */
function easeApart(tracks: [Track, Track], clear: number): void {
  const push = (p: LL, away: LL, d: number, by: number) => {
    if (by <= 0 || d === 0) return;
    p[0] += ((p[0] - away[0]) / d) * by;
    p[1] += ((p[1] - away[1]) / d) * by;
  };
  const beside = tracks.map((t, k) => {
    const other = (tracks[1 - k] as Track).pts;
    const near = alongside(t.pts, other);
    const joined = t.pts.map(
      (p, i) => nearestOn(p, other, (near[i] ?? 0) - 12, (near[i] ?? 0) + 12).d < SAME_TRACK_M,
    );
    // Well clear of the points too, so that the track does not jump where they start.
    return near.map((j, i) => (joined.slice(Math.max(0, i - 15), i + 16).includes(true) ? -1 : j));
  });
  const platforms = tracks.map((t) =>
    t.pts.map((p) =>
      t.platforms.filter(({ mid }) => Math.hypot(p[0] - mid[0], p[1] - mid[1]) < STATION_REACH_M),
    ),
  );
  for (let round = 0; round < 25; round++)
    tracks.forEach((t, k) => {
      const other = (tracks[1 - k] as Track).pts;
      const old = t.pts.map((p): LL => [p[0], p[1]]);
      for (let i = 1; i < t.pts.length - 1; i++) {
        const p = t.pts[i] as LL;
        const a = old[i - 1] as LL;
        const b = old[i + 1] as LL;
        p[0] = p[0] / 2 + (a[0] + b[0]) / 4;
        p[1] = p[1] / 2 + (a[1] + b[1]) / 4;
        const j = beside[k]?.[i] ?? -1;
        if (j >= 0) {
          const o = nearestOn(p, other, j - 12, j + 12);
          push(p, o.q, o.d, (TRACKS_CLEAR_M - o.d) / 2);
        }
        for (const { g } of platforms[k]?.[i] ?? []) {
          const e = nearestOn(p, g);
          push(p, e.q, e.d, clear - e.d);
        }
      }
    });
}

/** Where the nose stands when the middle of the train is level with the middle of the platform. */
const noseAt = (rail: Railway, stop: Line["stops"][number]) => stop.at + rail.stock.len / 2;

export function createRailway(data: RailwayData, stock = CLASS_345): Railway {
  const turns = data.turns ?? true;
  const origin: LL = data.down[0] ?? [0, 0];
  const toM = (p: LL): LL => [(p[0] - origin[0]) * KX, (p[1] - origin[1]) * KY];
  const track = (way: "down" | "up"): Track => ({
    pts: resample(data[way].map(toM)),
    platforms: data.stations.map((s) => {
      const g = s[way].map(toM);
      const mid = (k: 0 | 1) => {
        const v = g.map((p) => p[k]);
        return (Math.min(...v) + Math.max(...v)) / 2;
      };
      return { g, mid: [mid(0), mid(1)] };
    }),
  });
  const tracks: [Track, Track] = [track("down"), track("up")];
  easeApart(tracks, stock.clear);
  tracks[1].pts.reverse();
  tracks[1].platforms.reverse();
  const names = data.stations.map((s) => s.name);
  const lines = tracks.map(({ pts, platforms }, k): Line => {
    const cum = distances(pts);
    const other = tracks[1 - k] as Track;
    const terminus = platforms[k ? 0 : platforms.length - 1]?.mid ?? [0, 0];
    // The two lines share the rails from the points before the terminus to its buffers.
    const together = pts.flatMap((p, i) =>
      turns &&
      Math.hypot(p[0] - terminus[0], p[1] - terminus[1]) < 600 &&
      nearestOn(p, other.pts).d < SAME_TRACK_M
        ? [cum[i] ?? 0]
        : [],
    );
    const along = (p: LL) => {
      const { i, f } = nearestOn(p, pts);
      const before = cum[i - 1] ?? 0;
      return before + ((cum[i] ?? 0) - before) * f;
    };
    return {
      pts,
      origin,
      cum,
      total: cum[cum.length - 1] ?? 0,
      stops: platforms.map(({ mid }, n) => {
        const name = names[k ? names.length - 1 - n : n] ?? "";
        return { name, at: along(mid) };
      }),
      shared: [Math.min(...together), Math.max(...together)],
      tunnels: (data.tunnels?.[k ? "up" : "down"] ?? []).map(([a, b]) => {
        const [x, y] = [along(toM(a)), along(toM(b))];
        return [Math.min(x, y), Math.max(x, y)];
      }),
    };
  });
  const rail: Railway = { stock, turns, lines, trains: [], spans: [] };
  setTrainLand(rail, () => true);
  return rail;
}

const MERGE_M = 600; // a gap in open land shorter than this is simply driven across

/** Runs the trains on this land only: they skip whatever lies between. */
export function setTrainLand(rail: Railway, isOpen: (c: LL) => boolean): void {
  const spans: Railway["spans"] = [];
  rail.lines.forEach((l, line) => {
    let last: Railway["spans"][number] | undefined;
    l.pts.forEach((p, i) => {
      if (!isOpen([l.origin[0] + p[0] / KX, l.origin[1] + p[1] / KY])) return;
      const at = l.cum[i] ?? 0;
      if (!last || at - last.to > MERGE_M) spans.push((last = { line, from: at, to: at }));
      last.to = at + rail.stock.len;
    });
  });
  rail.spans = spans;
  for (const tr of rail.trains) {
    const here = spanAt(rail, tr.line, tr.s);
    if (tr.out && here < 0) tr.out = false;
    tr.span = tr.out ? here : Math.min(tr.span, Math.max(0, spans.length - 1));
  }
}

const spanAt = (rail: Railway, line: number, s: number) =>
  rail.spans.findIndex((x) => x.line === line && x.from <= s && s <= x.to);

/** The first stop a train with its nose here can still call at. */
const stopAfter = (rail: Railway, l: Line, s: number) => {
  const next = l.stops.findIndex((x) => noseAt(rail, x) > s);
  return next < 0 ? l.stops.length : next;
};

const isClear = (rail: Railway, line: number, s: number, but?: Train) =>
  !rail.trains.some(
    (o) =>
      o !== but &&
      o.out &&
      o.line === line &&
      o.s > s - rail.stock.len &&
      o.s - rail.stock.len < s + ENTRY_CLEAR_M,
  );

/**
 * Changes how many trains there are. A new one is about to pull in at Brentwood if it can be; those
 * of the Underground start spread out along their line.
 */
export function setTrains(rail: Railway, count: number, hour: number): void {
  rail.trains.length = Math.min(rail.trains.length, count);
  while (rail.trains.length < count) {
    const k = rail.trains.length;
    const line = k % 2;
    const l = rail.lines[line] as Line;
    const home = l.stops.findIndex((s) => s.name === "Brentwood");
    const share = ((k >> 1) + 0.5) / Math.ceil(count / 2);
    // Not at a platform where trains turn round: one that has just come in may be standing there.
    const clear = line && rail.turns ? 1 : 0;
    const next = home < 0 ? Math.max(clear, Math.floor(l.stops.length * share)) : home;
    const stop = l.stops[next];
    const s = stop ? noseAt(rail, stop) - (home < 0 ? 150 : line ? 1500 : 600) : -1;
    const span = Math.max(
      spanAt(rail, line, s),
      rail.spans.findIndex((x) => x.line === line),
      0,
    );
    const out =
      (k < 2 || home < 0) &&
      inService(hour) &&
      spanAt(rail, line, s) >= 0 &&
      isClear(rail, line, s);
    const away = out ? 0 : 5 + 60 * (k >> 1);
    rail.trains.push({ line, span, out, away, s, v: TOP_SPEED, wait: 0, next: Math.max(0, next) });
  }
}

const TRACK_PER_TRAIN_M = 1800;
/** How many trains an Underground line has before the player buys any: the same number each way. */
export const undergroundTrains = (rail: Railway): number =>
  2 * Math.max(1, Math.round((rail.lines[0]?.total ?? 0) / TRACK_PER_TRAIN_M));

/** Puts the trains at platforms, for people who ask for reduced motion. */
export function parkTrains(rail: Railway): void {
  const at = rail.lines.flatMap((l, line) =>
    l.stops.flatMap((stop, next) => {
      const s = noseAt(rail, stop);
      // One train at Shenfield, not one on top of the other.
      return spanAt(rail, line, s) < 0 || (rail.turns && line === 1 && next === 0)
        ? []
        : [{ line, s, next }];
    }),
  );
  const first = ({ line, next }: { line: number; next: number }) =>
    rail.lines[line]?.stops[next]?.name === "Brentwood" ? 0 : 1;
  at.sort((a, b) => first(a) - first(b));
  rail.trains.forEach((tr, k) => {
    const place = at[k];
    Object.assign(tr, { out: !!place, v: 0, wait: 0 }, place);
  });
}

/** Brings a train that is away onto the next stretch of open land, once that is clear. */
function enter(rail: Railway, tr: Train, hour: number): void {
  const span = rail.spans[tr.span];
  const l = span && rail.lines[span.line];
  if (!span || !l || !inService(hour) || !isClear(rail, span.line, span.from, tr)) return;
  // Where trains turn round, the one in the platform has to leave first.
  const points = rail.lines[0]?.shared[0] ?? Infinity;
  if (
    span.line === 1 &&
    span.from < l.shared[1] &&
    rail.trains.some((o) => o.out && o.line === 0 && o.s > points - APART_M)
  )
    return;
  const next = stopAfter(rail, l, span.from);
  const stop = l.stops[next];
  const room = stop ? noseAt(rail, stop) - span.from : Infinity;
  const v = Math.min(TOP_SPEED, Math.sqrt(2 * ACCEL * room));
  Object.assign(tr, { line: span.line, out: true, s: span.from, v, wait: 0, next });
}

function leave(rail: Railway, tr: Train): void {
  const done = rail.spans[tr.span];
  tr.out = false;
  tr.span = (tr.span + 1) % (rail.spans.length || 1);
  const next = rail.spans[tr.span];
  const gap = next && done && next.line === done.line ? next.from - tr.s : -1;
  tr.away = gap > 0 ? Math.min(AWAY_S, gap / TOP_SPEED) : AWAY_S;
}

/** The fastest speed from which a train can stop within d metres. */
const brakeTo = (d: number) => Math.sqrt(2 * ACCEL * Math.max(0, d));

/** How far a train may go before it has to be able to stop for another one. */
function roomAhead(rail: Railway, tr: Train): number {
  const l = rail.lines[tr.line] as Line;
  let room = Infinity;
  for (const o of rail.trains) {
    if (o === tr || !o.out) continue;
    if (o.line === tr.line && o.s > tr.s)
      room = Math.min(room, o.s - rail.stock.len - APART_M - tr.s);
    // One train at a time beyond the points where trains turn round.
    const points = l.shared[0] - APART_M;
    if (
      tr.line === 0 &&
      tr.s <= points &&
      (o.line === 1
        ? o.s - rail.stock.len < (rail.lines[1]?.shared[1] ?? 0)
        : o.s > Math.max(tr.s, l.shared[0]))
    )
      room = Math.min(room, points - tr.s);
  }
  return room;
}

export function stepRailway(rail: Railway, dt: number, hour: number): void {
  for (const tr of rail.trains) {
    if (!tr.out) {
      tr.away -= dt;
      if (tr.away <= 0) enter(rail, tr, hour);
      continue;
    }
    const l = rail.lines[tr.line] as Line;
    if (tr.wait > 0) {
      tr.wait -= dt;
      if (tr.wait > 0 || tr.line === 1 || tr.next < l.stops.length || !rail.turns) continue;
      // The end of the line: the driver walks through, and the tail becomes the nose.
      const back = rail.lines[1] as Line;
      const from = back.stops[0];
      if (!from) continue;
      Object.assign(tr, { line: 1, s: noseAt(rail, from), v: 0, wait: DWELL_S / 2, next: 1 });
      tr.span = Math.max(0, spanAt(rail, 1, tr.s));
      continue;
    }
    const room = roomAhead(rail, tr);
    tr.v = Math.min(TOP_SPEED, tr.v + ACCEL * dt, brakeTo(room));
    const stop = l.stops[tr.next];
    if (stop) {
      const left = noseAt(rail, stop) - tr.s;
      // Never faster than the brakes can handle; the last centimetres are at a crawl.
      if (room > left) tr.v = Math.min(tr.v, Math.max(0.3, brakeTo(left)));
      if (left <= tr.v * dt) {
        tr.s = noseAt(rail, stop);
        tr.v = 0;
        tr.next++;
        tr.wait = DWELL_S;
        continue;
      }
    }
    tr.s += Math.min(tr.v * dt, Math.max(0, room));
    if (tr.s >= Math.min(rail.spans[tr.span]?.to ?? 0, l.total + rail.stock.len)) leave(rail, tr);
  }
}

export interface CarPose {
  kind: "front" | "rear" | "mid" | "panto";
  c: LL; // lon, lat of the middle of the car
  ux: number; // unit heading, east
  uy: number; // unit heading, north
}

function pointAt(l: Pick<Line, "pts" | "cum">, s: number): LL {
  let k = 1;
  while (k < l.cum.length - 1 && (l.cum[k] ?? 0) < s) k++;
  const a = l.pts[k - 1] as LL;
  const b = l.pts[k] as LL;
  const from = l.cum[k - 1] ?? 0;
  const f = (s - from) / ((l.cum[k] ?? 0) - from || 1);
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
}

/**
 * Where each car of a train is. A car sits on its two bogies, so it cuts across curves the way
 * a real one does; cars beyond the ends of the track or in a tunnel are left out.
 */
export function carPoses(rail: Railway, tr: Train): CarPose[] {
  const l = rail.lines[tr.line];
  if (!l || !tr.out) return [];
  const out: CarPose[] = [];
  let back = 0;
  const { cars, pivot } = rail.stock;
  cars.forEach((len, i) => {
    const mid = tr.s - (back + len / 2);
    back += len;
    if (mid - pivot < 0 || mid + pivot > l.total) return;
    if (l.tunnels.some(([from, to]) => from < mid && mid < to)) return;
    const a = pointAt(l, mid + pivot);
    const b = pointAt(l, mid - pivot);
    const d = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1;
    out.push({
      kind: i === 0 ? "front" : i === cars.length - 1 ? "rear" : i === 1 ? "panto" : "mid",
      c: [l.origin[0] + (a[0] + b[0]) / 2 / KX, l.origin[1] + (a[1] + b[1]) / 2 / KY],
      ux: (a[0] - b[0]) / d,
      uy: (a[1] - b[1]) / d,
    });
  });
  return out;
}
