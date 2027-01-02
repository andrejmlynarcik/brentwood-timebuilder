// Pedestrians on the pavements of every town. They walk along the streets of network.json, on one
// side of the road, at walking pace, and turn at junctions. They are kept on the streets around
// wherever the player is looking, so that a phone can have busy pavements in a city of any size.
// Every city, new district or expansion gets them the same way: the layer only draws them.
// Pure data: no React, no map imports.
import { roadsNear, type Edge, type Graph, type LL } from "./traffic";

export const WALK_SPEED = 1.35; // metres a second
export const WALK_OFFSET_M = 4.2; // from the middle of the road to the pavement
export const CAR_FREE_OFFSET_M = 1.6; // the same where there is no traffic and the street is theirs
/** Walkers for each kilometre of main road, street and service road: one every 6, 17 and 50 m. */
export const WALK_PER_KM = [160, 60, 20];
export const WALK_MOST = 450; // at most this many are ever stepped or drawn at once
/** How far from the middle of the view they walk: as far as can be seen, between these. */
export const WALK_NEAR_M = 120;
export const WALK_FAR_M = 350;

export interface Walker {
  from: number;
  to: number;
  len: number;
  t: number; // metres walked along the edge, from `from`
  side: 1 | -1; // which pavement
  off: number; // metres from the middle of the road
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

/** A stretch of road a person may walk along: not a bus-only one, and long enough to stand on. */
const walkable = (cls: number, busOnly: boolean | undefined, len: number) =>
  !busOnly && cls <= 2 && len > 2;

export interface Crowd {
  people: Walker[];
  streets: Map<string, [from: number, edge: Edge]>; // where they walk, each way along a street once
  rnd: () => number;
  off: number; // how far from the middle of the street they walk, about
}

export const createCrowd = (off = WALK_OFFSET_M, seed = 20261230): Crowd => ({
  people: [],
  streets: new Map(),
  rnd: random(seed),
  off,
});

const roomOn = (e: Edge) => (e.len / 1000) * WALK_PER_KM[e.cls]!;
const streetKey = (a: number, b: number) => (a < b ? `${a}-${b}` : `${b}-${a}`);

/**
 * Keeps the crowd on the streets within `reach` metres of a point, most of them on main roads. Those
 * already there walk on. The others come in on the streets that were not around before, so nobody
 * appears or vanishes in the middle of the view as the map is moved a little.
 */
export function gatherCrowd(
  g: Graph,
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
    if (streets.has(key) || !walkable(e.cls, e.busOnly, e.len)) continue;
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
    people.push({
      from,
      to: e.to,
      len: e.len,
      t: rnd() * e.len,
      side: rnd() < 0.5 ? 1 : -1,
      off: crowd.off * (0.85 + 0.3 * rnd()),
      speed: WALK_SPEED * (0.8 + 0.45 * rnd()),
      look: Math.floor(rnd() * 1e6),
      step: 0,
    });
  }
}

/** Moves every walker on by `dt` seconds; at a junction they take a walkable road on, or turn back. */
export function stepPeople(g: Graph, people: Walker[], dt: number): void {
  for (const w of people) {
    w.t += w.speed * dt;
    w.step += w.speed * dt;
    for (let hop = 0; hop < 4 && w.t >= w.len; hop++) {
      const over = w.t - w.len;
      const options = (g.adj[w.to] ?? []).filter((e) => walkable(e.cls, e.busOnly, e.len));
      const fresh = options.filter((e) => e.to !== w.from);
      const main = Math.min(...fresh.map((e) => e.cls));
      // Two in three keep to the main road where there is one, or it would empty into the side streets.
      const ahead = (w.look + w.to) % 3 ? fresh.filter((e) => e.cls === main) : fresh;
      const pool = ahead.length ? ahead : options;
      if (!pool.length) {
        // a dead end: walk back along the same edge
        [w.from, w.to] = [w.to, w.from];
        w.t = 0;
        continue;
      }
      const e = pool[Math.abs(w.look + hop * 7919) % pool.length]!;
      w.from = w.to;
      w.to = e.to;
      w.len = e.len;
      w.t = Math.min(over, e.len - 0.01);
    }
  }
}

/** Where the walkers are, on their pavement. `share` (0 to 1) leaves out part of them at night. */
export function walkerPoses(g: Graph, people: Walker[], share = 1): WalkerPose[] {
  const out: WalkerPose[] = [];
  const keep = Math.min(1, Math.max(0, share)) * 100;
  for (const w of people) {
    if (w.look % 100 >= keep) continue;
    const a = g.pos[w.from];
    const b = g.pos[w.to];
    if (!a || !b || w.len <= 0) continue;
    const ux = (b[0] - a[0]) / w.len;
    const uy = (b[1] - a[1]) / w.len;
    const d = w.side * w.off;
    const frame =
      w.step === 0 ? STRIDE_FRAMES : Math.floor(w.step / STRIDE_FRAME_M + w.look) % STRIDE_FRAMES; // not all in step
    out.push({
      m: [a[0] + ux * w.t - uy * d, a[1] + uy * w.t + ux * d],
      ux,
      uy,
      look: w.look,
      frame,
    });
  }
  return out;
}
