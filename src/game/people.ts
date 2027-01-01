// Pedestrians on the pavements of every town. They walk along the streets of network.json, on one
// side of the road, at walking pace, and turn at junctions. Both cities and every new district or
// expansion get them the same way: the layer only draws them, these are the rules.
// Pure data: no React, no map imports.
import type { Graph, LL } from "./traffic";

export const WALK_SPEED = 1.35; // metres a second
export const WALK_OFFSET_M = 4.2; // from the middle of the road to the pavement
export const WALK_PER_KM = 18; // walkers for each kilometre of walkable street, about one every 55 m
export const WALK_MOST = 1600; // at most this many are ever stepped or drawn at once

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

/** One frame of the stride for each 0.17 m walked: two steps make the eight frames. */
export const STRIDE_FRAME_M = 0.17;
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

/** Spreads walkers over the walkable streets of the graph, more of them where the roads are longer. */
export function createPeople(g: Graph, seed = 20261230, most = WALK_MOST): Walker[] {
  const rnd = random(seed);
  const edges: { from: number; to: number; len: number }[] = [];
  const ends: number[] = []; // metres of street up to the end of each edge
  let total = 0;
  g.adj.forEach((list, from) =>
    list.forEach((e) => {
      if (!walkable(e.cls, e.busOnly, e.len)) return;
      edges.push({ from, to: e.to, len: e.len });
      total += e.len;
      ends.push(total);
    }),
  );
  if (!edges.length || total <= 0) return [];
  const want = Math.min(most, Math.max(1, Math.round((total / 1000) * WALK_PER_KM)));
  const out: Walker[] = [];
  for (let i = 0; i < want; i++) {
    const pick = rnd() * total;
    let [lo, hi] = [0, edges.length - 1];
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (ends[mid]! < pick) lo = mid + 1;
      else hi = mid;
    }
    const edge = edges[lo]!;
    out.push({
      ...edge,
      t: rnd() * edge.len,
      side: rnd() < 0.5 ? 1 : -1,
      off: WALK_OFFSET_M * (0.85 + 0.3 * rnd()),
      speed: WALK_SPEED * (0.8 + 0.45 * rnd()),
      look: Math.floor(rnd() * 1e6),
      step: 0,
    });
  }
  return out;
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
      const pool = fresh.length ? fresh : options;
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
