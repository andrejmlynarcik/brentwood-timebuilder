// Pedestrians on the pavements of every town (pavements.ts). They walk at walking pace, turn at
// corners, never step on a road except over a zebra when its lights stop the cars, and some stand
// waiting at stops and stations. They are kept on the streets around wherever the player is
// looking, so that a phone can have busy pavements in a city of any size.
// Every city, new district or expansion gets them the same way: the layer only draws them.
// Pure data: no React, no map imports.
import { pavementAt, type Pavements } from "./pavements";
import { roadsNear, type Edge, type Graph, type LL } from "./traffic";

type Ways = Pick<Graph, "pos" | "adj" | "near">;

export const WALK_SPEED = 1.35; // metres a second
/** How far they keep to the right of the middle of the pavement, to pass those coming the other way. */
export const PASS_M = 0.12;
const QUEUE_M = 0.5; // between those who wait for the lights of a zebra
/** Walkers for each kilometre of pavement beside main roads, streets and service roads. */
export const WALK_PER_KM = [80, 30, 10];
export const WALK_MOST = 450; // at most this many are ever stepped or drawn at once
/** How far from the middle of the view they walk: as far as can be seen, between these. */
export const WALK_NEAR_M = 120;
export const WALK_FAR_M = 350;

export interface Walker {
  from: number;
  to: number;
  len: number;
  t: number; // metres walked along the edge, from `from`
  speed: number;
  look: number; // settles which of the characters this is
  step: number; // metres walked since set off, for the stride frame
}

export interface WalkerPose {
  m: LL; // metres from the first node of the graph
  ux: number;
  uy: number;
  look: number;
  /** The frame of the stride, from 0; STRIDE_FRAMES when standing still. */
  frame: number;
}

/** One frame of the stride for each 0.2 m walked: two steps make the eight frames. */
export const STRIDE_FRAME_M = 0.2;
export const STRIDE_FRAMES = 8;

/** A small deterministic random number generator, so every device shows the same walkers. */
function random(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export interface Crowd {
  people: Walker[];
  streets: Map<string, [from: number, edge: Edge]>; // where they walk, each way along a street once
  rnd: () => number;
}

export const createCrowd = (seed = 20261230): Crowd => ({
  people: [],
  streets: new Map(),
  rnd: random(seed),
});

/** Nobody starts on a zebra. */
const roomOn = (e: Edge) => (e.site === undefined ? (e.len / 1000) * WALK_PER_KM[e.cls]! : 0);
const streetKey = (a: number, b: number) => (a < b ? `${a}-${b}` : `${b}-${a}`);

/**
 * Keeps the crowd on the streets within `reach` metres of a point, most of them on main roads. Those
 * already there walk on. The others come in on the streets that were not around before, so nobody
 * appears or vanishes in the middle of the view as the map is moved a little.
 */
export function gatherCrowd(
  g: Ways,
  crowd: Crowd,
  at: LL,
  reach: number,
  isOpen: (m: LL) => boolean,
  most = WALK_MOST,
): void {
  const before = crowd.streets;
  const streets: Crowd["streets"] = new Map();
  let room = 0;
  for (const [from, e] of roadsNear(g, at, reach)) {
    const key = streetKey(from, e.to);
    if (streets.has(key)) continue;
    const [a, b] = [g.pos[from]!, g.pos[e.to]!];
    const middle: LL = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    if (!isOpen(middle)) continue;
    streets.set(key, [from, e]);
    room += roomOn(e);
  }
  crowd.streets = streets;
  const want = Math.min(most, Math.round(room));
  const people = crowd.people.filter((w) => streets.has(streetKey(w.from, w.to))).slice(0, want);
  crowd.people = people;
  if (people.length === want) return;

  const fresh = [...streets].filter(([key]) => !before.has(key));
  const edge = [...streets].filter(([, [from]]) => {
    const p = g.pos[from]!;
    return Math.hypot(p[0] - at[0], p[1] - at[1]) > reach * 0.7;
  });
  const places = [fresh, edge, [...streets]].find((l) => l.length)!.map(([, place]) => place);
  const ends: number[] = []; // room for walkers up to the end of each place
  let total = 0;
  for (const [, e] of places) ends.push((total += roomOn(e)));
  const { rnd } = crowd;
  while (people.length < want) {
    const pick = rnd() * total;
    let [lo, hi] = [0, places.length - 1];
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (ends[mid]! < pick) lo = mid + 1;
      else hi = mid;
    }
    const [from, e] = places[lo]!;
    const back = rnd() < 0.5;
    people.push({
      from: back ? e.to : from,
      to: back ? from : e.to,
      len: e.len,
      t: rnd() * e.len,
      speed: WALK_SPEED * (0.8 + 0.45 * rnd()),
      look: Math.floor(rnd() * 1e6),
      step: 0,
    });
  }
}

/** Keeps everyone where they are when the pavements around the view have been made again. */
export function moveCrowd(before: Pavements, now: Pavements, crowd: Crowd): void {
  const index = new Map(now.keys.map((key, i) => [key, i]));
  const moved = (from: number, to: number): [number, Edge] | null => {
    const [a, b] = [index.get(before.keys[from]!), index.get(before.keys[to]!)];
    const e = a === undefined ? undefined : now.adj[a]!.find((x) => x.to === b);
    return e ? [a!, e] : null;
  };
  crowd.people = crowd.people.filter((w) => {
    const place = moved(w.from, w.to);
    if (!place) return false;
    w.from = place[0];
    w.to = place[1].to;
    w.len = place[1].len;
    w.t = Math.min(w.t, w.len);
    return true;
  });
  crowd.streets = new Map(
    [...crowd.streets.values()].flatMap(([from, e]) => {
      const place = moved(from, e.to);
      return place ? [[streetKey(place[0], place[1].to), place] as const] : [];
    }),
  );
}

/** The way a walker takes at the end of the stretch they are on. Only a dead end turns them back. */
function onward(g: Ways, w: Walker): Edge | undefined {
  const all = g.adj[w.to] ?? [];
  const fresh = all.filter((e) => e.to !== w.from);
  const main = Math.min(...fresh.map((e) => e.cls));
  // Two in three keep to the main road where there is one, or it would empty into the side streets.
  const ahead = (w.look + w.to) % 3 ? fresh.filter((e) => e.cls === main) : fresh;
  const pool = ahead.length ? ahead : all;
  return pool[(w.look + w.to) % pool.length];
}

/**
 * Moves every walker on by `dt` seconds. They wait at a zebra until `mayCross` says that its lights
 * will stop the cars for the seconds it takes them.
 */
export function stepPeople(
  g: Ways,
  people: Walker[],
  dt: number,
  mayCross: (site: number, seconds: number) => boolean,
): void {
  for (const w of people) {
    let left = w.speed * dt;
    w.step += left;
    for (let hop = 0; hop < 20 && left > 0; hop++) {
      const next = onward(g, w);
      if (next?.site !== undefined && !mayCross(next.site, next.len / w.speed)) {
        const stop = Math.max(w.t, w.len - Math.min(w.len / 2, (w.look % 4) * QUEUE_M));
        if (w.t + left >= stop) {
          w.t = stop;
          w.step = 0;
          break;
        }
      }
      if (w.t + left < w.len || !next) {
        w.t = Math.min(w.len, w.t + left);
        break;
      }
      left -= w.len - w.t;
      w.from = w.to;
      w.to = next.to;
      w.len = next.len;
      w.t = 0;
    }
  }
}

/** Where the walkers are, on their pavement. `share` (0 to 1) leaves out part of them at night. */
export function walkerPoses(g: Ways, people: Walker[], share = 1): WalkerPose[] {
  const out: WalkerPose[] = [];
  const keep = Math.min(1, Math.max(0, share)) * 100;
  for (const w of people) {
    if (w.look % 100 >= keep) continue;
    const a = g.pos[w.from];
    const b = g.pos[w.to];
    if (!a || !b || w.len <= 0) continue;
    const ux = (b[0] - a[0]) / w.len;
    const uy = (b[1] - a[1]) / w.len;
    const frame =
      w.step === 0 ? STRIDE_FRAMES : Math.floor(w.step / STRIDE_FRAME_M + w.look) % STRIDE_FRAMES; // not all in step
    out.push({
      m: [a[0] + ux * w.t + uy * PASS_M, a[1] + uy * w.t - ux * PASS_M],
      ux,
      uy,
      look: w.look,
      frame,
    });
  }
  return out;
}

/** A fixed number from 0 to 1 for a place. */
const chance = (p: LL, k: number) => random(Math.round(p[0] * 31 + p[1] * 1009) * 97 + k)();

/** The most people who wait at one stop, and on one platform. */
export const WAIT_MOST = [4, 14];
const APART_M = 0.8;
const STOP_REACH_M = 9; // from the sign of a stop to the pavement

/** Someone standing at a place, always the same one. */
const standing = (m: LL, ux: number, uy: number, k: number): WalkerPose => ({
  m,
  ux,
  uy,
  look: Math.floor(chance(m, k) * 1e6),
  frame: STRIDE_FRAMES,
});

/** One to four people waiting for a bus or tram on the pavement beside the stop, if it has one. */
export function waitingAt(g: Pavements, stop: LL): WalkerPose[] {
  const at = pavementAt(g, stop, STOP_REACH_M);
  if (!at) return [];
  const count = 1 + Math.floor(chance(stop, 0) * WAIT_MOST[0]!);
  const out: WalkerPose[] = [];
  for (let k = 0; k < count; k++) {
    const along = (k - (count - 1) / 2) * APART_M + 0.3 * (chance(stop, k + 1) - 0.5);
    const place = pavementAt(g, [at.m[0] - at.uy * along, at.m[1] + at.ux * along], 2) ?? at;
    const { m } = place;
    if (out.every((o) => Math.hypot(o.m[0] - m[0], o.m[1] - m[1]) > APART_M / 2))
      out.push(standing(m, place.ux, place.uy, k));
  }
  return out;
}

/** People on a station platform, spread over its outline and looking across it. */
export function onPlatform(outline: LL[]): WalkerPose[] {
  const [xs, ys] = [outline.map((p) => p[0]), outline.map((p) => p[1])];
  const [w, s, e, n] = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  const [a, b] = [outline[0]!, outline[1]!];
  const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  const inside = ([x, y]: LL) => {
    let hit = false;
    outline.forEach(([xi, yi], i) => {
      const [xj, yj] = outline[(i || outline.length) - 1]!;
      if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) hit = !hit;
    });
    return hit;
  };
  const out: WalkerPose[] = [];
  for (let k = 0; k < 150 && out.length < WAIT_MOST[1]!; k++) {
    const p: LL = [w + (e - w) * chance([w, s], k), s + (n - s) * chance([n, e], k)];
    if (!inside(p)) continue;
    const way = k % 2 ? 1 : -1;
    out.push(standing(p, (way * (b[1] - a[1])) / len, (-way * (b[0] - a[0])) / len, k));
  }
  return out;
}
