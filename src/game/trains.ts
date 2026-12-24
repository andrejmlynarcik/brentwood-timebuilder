// The Elizabeth line through Brentwood. Pure TypeScript: no React, no map imports.
// Trains run on the real tracks and call at the real platforms: 4 towards Shenfield and 3
// towards London (platforms 1 and 2 are on the main line, which these trains do not use).
import { KX, KY, mulberry, type LL, type StreetData } from "./traffic";

/** Reference photos the train model was made from, shown in the map attribution. */
export const TRAIN_CREDIT =
  'Elizabeth line train model based on <a href="https://commons.wikimedia.org/wiki/File:Elizabeth_Line_Class_345_at_Reading_(cropped).jpg" target="_blank" rel="noreferrer">a 2026 photo by David Maj</a>, CC BY 4.0, and <a href="https://commons.wikimedia.org/wiki/File:Unit_345007_at_Shenfield_7th_July_2017_01.jpg" target="_blank" rel="noreferrer">a 2017 photo by Sunil060902</a>, CC BY-SA 4.0';

/** Class 345, nose to tail: metres over the body ends of each of the nine cars. */
export const CAR_LENGTHS = [23.615, 22.5, 22.5, 22.5, 22.5, 22.5, 22.5, 22.5, 23.615];
export const TRAIN_LEN = CAR_LENGTHS.reduce((a, b) => a + b, 0);
/** From the middle of a car to the middle of each bogie. */
const PIVOT_M = 7.9;

export const TOP_SPEED = 27; // m/s, about 60 mph
const ACCEL = 0.9; // m/s², speeding up and braking
export const DWELL_S = 20;
/** Real seconds between trains each way. Eight an hour in real life, thinned for short game days. */
const HEADWAY_S = 75;

// Timetable: the last train is about 01:30 and the first about 04:45.
const LAST_TRAIN_H = 1.5;
const FIRST_TRAIN_H = 4.75;
export const inService = (hour: number) => hour < LAST_TRAIN_H || hour >= FIRST_TRAIN_H;

export interface Line {
  platform: string;
  dir: 1 | -1; // 1 runs east to Shenfield, -1 west to London; tracks are drawn west to east
  pts: LL[]; // metres from the origin
  origin: LL; // lon, lat
  cum: number[];
  total: number;
  stopAt: number; // metres along the track, level with the middle of the platform
  next: number; // seconds until the next train may enter
}

export interface Train {
  line: number;
  s: number; // position of the nose, metres along the track
  v: number;
  wait: number; // seconds left standing at the platform
  called: boolean; // has already stopped at the station
}

export interface Railway {
  lines: Line[];
  trains: Train[];
  fleet: number; // most trains out at once
  rand: () => number;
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
const PLATFORM_CLEAR_M = 1.42; // track centre to platform edge; a car is 1.39 m either side
const STATION_REACH_M = 160; // platforms lie within this of their middle
const TRACKS_CLEAR_M = 3.5; // between track centres

/** Evenly spaced points along a line, about RAIL_STEP_M apart. */
function resample(pts: LL[]): LL[] {
  const cum = distances(pts);
  const total = cum[cum.length - 1] ?? 0;
  const n = Math.max(1, Math.round(total / RAIL_STEP_M));
  return Array.from({ length: n + 1 }, (_, i) => pointAt({ pts, cum }, (total * i) / n));
}

/**
 * The map's tracks are drawn by hand and in places run up to a metre too close to a platform or
 * to each other for a full-width train. This smooths the bends and eases them apart.
 */
function easeApart(tracks: { pts: LL[]; platform: LL[]; halt: LL }[]): void {
  const push = (p: LL, away: LL, d: number, by: number) => {
    if (by <= 0 || d === 0) return;
    p[0] += ((p[0] - away[0]) / d) * by;
    p[1] += ((p[1] - away[1]) / d) * by;
  };
  for (let round = 0; round < 25; round++)
    for (const t of tracks) {
      const old = t.pts.map((p): LL => [p[0], p[1]]);
      for (let i = 1; i < t.pts.length - 1; i++) {
        const p = t.pts[i] as LL;
        const a = old[i - 1] as LL;
        const b = old[i + 1] as LL;
        p[0] = p[0] / 2 + (a[0] + b[0]) / 4;
        p[1] = p[1] / 2 + (a[1] + b[1]) / 4;
        for (const other of tracks) {
          if (other === t) continue;
          const o = nearestOn(p, other.pts, i - 12, i + 12);
          push(p, o.q, o.d, (TRACKS_CLEAR_M - o.d) / 2);
        }
        if (Math.abs(p[0] - t.halt[0]) > STATION_REACH_M) continue;
        const e = nearestOn(p, t.platform);
        push(p, e.q, e.d, PLATFORM_CLEAR_M - e.d);
      }
    }
}

/** Where the nose stands when the middle of the train is level with the middle of the platform. */
const noseAtStop = (l: Line) => l.stopAt + (l.dir * TRAIN_LEN) / 2;

export function createRailway(
  street: StreetData,
  hour: number,
  seed = 1840,
  fleet = Infinity,
): Railway {
  const origin: LL = street.tracks[0]?.[0] ?? [0, 0];
  const toM = (p: LL): LL => [(p[0] - origin[0]) * KX, (p[1] - origin[1]) * KY];
  const all = street.tracks.filter((t) => t.length > 1).map((t) => t.map(toM));
  const found = (
    [
      ["4", 1],
      ["3", -1],
    ] as const
  ).flatMap(([ref, dir]) => {
    const platform = street.platforms.find((p) => p.ref === ref)?.g.map(toM);
    if (!platform || !all.length) return [];
    const mid = (k: 0 | 1) => {
      const v = platform.map((p) => p[k]);
      return (Math.min(...v) + Math.max(...v)) / 2;
    };
    const halt: LL = [mid(0), mid(1)];
    const track = all.reduce((a, b) => (nearestOn(halt, b).d < nearestOn(halt, a).d ? b : a));
    return [{ ref, dir, halt, platform, pts: resample(track) }];
  });
  easeApart(found);
  const lines = found.map(({ ref, dir, halt, pts }): Line => {
    const cum = distances(pts);
    const { i, f } = nearestOn(halt, pts);
    const before = cum[i - 1] ?? 0;
    const stopAt = before + ((cum[i] ?? 0) - before) * f;
    return {
      platform: ref,
      dir,
      pts,
      origin,
      cum,
      total: cum[cum.length - 1] ?? 0,
      stopAt,
      next: 0,
    };
  });
  const rail: Railway = { lines, trains: [], fleet, rand: mulberry(seed) };
  // Start with the Shenfield train about to pull in and the London one further off.
  if (inService(hour))
    lines.slice(0, fleet).forEach((l, line) => {
      const away = l.dir === 1 ? 600 : 1500;
      const s = Math.min(l.total, Math.max(0, noseAtStop(l) - l.dir * away));
      rail.trains.push({ line, s, v: TOP_SPEED, wait: 0, called: false });
      l.next = HEADWAY_S;
    });
  return rail;
}

/** Puts one train at each platform, for people who ask for reduced motion. */
export function parkTrains(rail: Railway): void {
  rail.trains = rail.lines.slice(0, rail.fleet).map((l, line) => ({
    line,
    s: noseAtStop(l),
    v: 0,
    wait: 0,
    called: true,
  }));
}

export function stepRailway(rail: Railway, dt: number, hour: number): void {
  for (const tr of rail.trains) {
    const l = rail.lines[tr.line] as Line;
    if (tr.wait > 0) {
      tr.wait -= dt;
      continue;
    }
    tr.v = Math.min(TOP_SPEED, tr.v + ACCEL * dt);
    if (!tr.called) {
      const left = (noseAtStop(l) - tr.s) * l.dir;
      // Never faster than the brakes can handle; the last centimetres are at a crawl.
      tr.v = Math.min(tr.v, Math.max(0.3, Math.sqrt(2 * ACCEL * Math.max(0, left))));
      if (left <= tr.v * dt) {
        tr.s = noseAtStop(l);
        tr.v = 0;
        tr.called = true;
        tr.wait = DWELL_S;
        continue;
      }
    }
    tr.s += tr.v * dt * l.dir;
  }
  rail.trains = rail.trains.filter((tr) => {
    const l = rail.lines[tr.line] as Line;
    return l.dir === 1 ? tr.s - TRAIN_LEN < l.total : tr.s + TRAIN_LEN > 0;
  });
  for (const l of rail.lines) l.next -= dt;
  // The line that has waited longest goes first, so a small fleet serves both ways.
  const order = [...rail.lines].sort((a, b) => a.next - b.next);
  order.forEach((l) => {
    const line = rail.lines.indexOf(l);
    // A new train waits until the one before it has left the platform.
    const blocked = rail.trains.some((tr) => tr.line === line && (!tr.called || tr.wait > 0));
    if (l.next > 0 || blocked || !inService(hour) || rail.trains.length >= rail.fleet) return;
    rail.trains.push({ line, s: l.dir === 1 ? 0 : l.total, v: TOP_SPEED, wait: 0, called: false });
    l.next = HEADWAY_S * (0.85 + rail.rand() * 0.3);
  });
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
 * a real one does; cars beyond the ends of the track are left out.
 */
export function carPoses(rail: Railway, tr: Train): CarPose[] {
  const l = rail.lines[tr.line];
  if (!l) return [];
  const out: CarPose[] = [];
  let back = 0;
  CAR_LENGTHS.forEach((len, i) => {
    const mid = tr.s - l.dir * (back + len / 2);
    back += len;
    if (mid - PIVOT_M < 0 || mid + PIVOT_M > l.total) return;
    const a = pointAt(l, mid + l.dir * PIVOT_M);
    const b = pointAt(l, mid - l.dir * PIVOT_M);
    const d = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1;
    out.push({
      kind: i === 0 ? "front" : i === CAR_LENGTHS.length - 1 ? "rear" : i === 1 ? "panto" : "mid",
      c: [l.origin[0] + (a[0] + b[0]) / 2 / KX, l.origin[1] + (a[1] + b[1]) / 2 / KY],
      ux: (a[0] - b[0]) / d,
      uy: (a[1] - b[1]) / d,
    });
  });
  return out;
}
