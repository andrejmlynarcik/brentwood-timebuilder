// Traffic lights: which directions each real signal controls, and when it changes.
// Pure TypeScript: no React, no map imports. Vehicles obey them in traffic.ts and
// streetLayer.ts draws them.
import type { Graph, LL } from "./traffic";

/** The four things a UK signal shows, in order: red, red with amber, green, amber. */
export type Aspect = "red" | "ready" | "green" | "amber";

// Amber and red-with-amber last as long as UK rules say; the rest is tuned for the game.
export const AMBER_S = 3;
export const READY_S = 2;
const ALL_RED_S = 1;
const JUNCTION_GREEN_S = 14;
const CROSSING_GREEN_S = 22;
const CROSSING_WALK_S = 8;

/** Half the drawn road width in metres, by road class. */
export const ROAD_HALF_M = [3.5, 2.5, 1.5];
const KERB_GAP_M = 0.6;
/** Two signals this close along one road are the two sides of a pedestrian crossing. */
const PAIR_M = 22;
const JUNCTION_M = 45;
/** Where the stop line is when the map marks only the middle of the junction or crossing. */
const JUNCTION_SETBACK_M = 9;
const CROSSING_SETBACK_M = 3;

/** One approach to a set of lights. */
export interface SignalHead {
  site: number;
  stage: number;
  node: number;
  /** Metres from the stop line to the node. */
  setback: number;
  cls: number;
  /** The stop line on the road's centre line, in graph metres, and the way traffic faces it. */
  line: LL;
  ux: number;
  uy: number;
  /** Where the posts stand: nearside first, then the far side when there is room. */
  posts: LL[];
}

export interface SignalSite {
  kind: "junction" | "crossing";
  /** Sets of approaches that get a green in turn. */
  stages: number;
  /** Seconds this site runs ahead of the others, so the town is not in step. */
  offset: number;
  centre: LL;
  /** Which way the road runs through a crossing. */
  ux: number;
  uy: number;
  cls: number;
}

export interface Signals {
  sites: SignalSite[];
  heads: SignalHead[];
  /** Head that controls driving from one node to the next, keyed by legKey. */
  byLeg: Map<string, number>;
}

export const legKey = (from: number, to: number) => `${from}>${to}`;

export function cycleOf(site: SignalSite): number {
  return site.kind === "crossing"
    ? CROSSING_GREEN_S + AMBER_S + CROSSING_WALK_S + READY_S
    : site.stages * (READY_S + JUNCTION_GREEN_S + AMBER_S + ALL_RED_S);
}

/** What the lights at a site show to one of its stages, t seconds into the game. */
export function aspectAt(site: SignalSite, stage: number, t: number): Aspect {
  const cycle = cycleOf(site);
  const green = site.kind === "crossing" ? CROSSING_GREEN_S : JUNCTION_GREEN_S;
  const start = (stage * cycle) / site.stages;
  const x = (((t + site.offset - start) % cycle) + cycle) % cycle;
  if (x < READY_S) return "ready";
  if (x < READY_S + green) return "green";
  if (x < READY_S + green + AMBER_S) return "amber";
  return "red";
}

export function headAspect(signals: Signals, head: number, t: number): Aspect {
  const h = signals.heads[head];
  const site = h && signals.sites[h.site];
  return h && site ? aspectAt(site, h.stage, t) : "green";
}

type Net = Pick<Graph, "pos" | "adj">;

/** Whether b can be reached from a within max metres without passing a side road. */
function sameStretch(g: Net, a: number, b: number, max: number): boolean {
  return (g.adj[a] ?? []).some((first) => {
    let prev = a;
    let at = first.to;
    let gone = first.len;
    while (gone <= max) {
      if (at === b) return true;
      const on = (g.adj[at] ?? []).filter((e) => e.to !== prev);
      const next = on[0];
      if (on.length !== 1 || !next) return false;
      prev = at;
      at = next.to;
      gone += next.len;
    }
    return false;
  });
}

function group(items: number[], near: (a: number, b: number) => boolean): number[][] {
  const left = new Set(items);
  const out: number[][] = [];
  for (const first of items) {
    if (!left.delete(first)) continue;
    const set = [first];
    for (const a of set) for (const b of [...left]) if (near(a, b) && left.delete(b)) set.push(b);
    out.push(set);
  }
  return out;
}

/** Walks back from a node, starting towards `via`, to where the stop line is. */
function stopLine(g: Net, node: number, via: number, back: number) {
  let at = node;
  let to = via;
  let left = back;
  for (;;) {
    const p = g.pos[at] as LL;
    const q = g.pos[to] as LL;
    const len = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1;
    const ux = (p[0] - q[0]) / len;
    const uy = (p[1] - q[1]) / len;
    const onward = (g.adj[to] ?? []).filter((e) => e.to !== at);
    const next = onward[0];
    if (left <= len || onward.length !== 1 || !next)
      return { line: [p[0] - ux * left, p[1] - uy * left] as LL, ux, uy };
    left -= len;
    at = to;
    to = next.to;
  }
}

function clearOfRoads(g: Net, p: LL): boolean {
  return g.adj.every((edges, i) =>
    edges.every((e) => {
      if (e.to < i) return true; // each stretch is listed from both ends
      const a = g.pos[i] as LL;
      const b = g.pos[e.to] as LL;
      const dx = b[0] - a[0];
      const dy = b[1] - a[1];
      const f = Math.min(
        1,
        Math.max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (e.len * e.len)),
      );
      const d = Math.hypot(a[0] + dx * f - p[0], a[1] + dy * f - p[1]);
      return d > (ROAD_HALF_M[e.cls] ?? 1.5) + 0.2;
    }),
  );
}

/**
 * Turns signal positions from the map into working lights. The map marks a signal at each
 * stop line, so a signal only holds traffic heading into its junction, never traffic
 * leaving it. Where one point marks a whole junction, every road into it gets a light.
 */
export function buildSignals(g: Net, nodes: number[]): Signals {
  const sites: SignalSite[] = [];
  const heads: SignalHead[] = [];
  const byLeg = new Map<string, number>();
  const pos = (n: number) => g.pos[n] as LL;
  const dist = (a: number, b: number) => Math.hypot(pos(a)[0] - pos(b)[0], pos(a)[1] - pos(b)[1]);

  const known = [...new Set(nodes)];
  const pairs = group(known, (a, b) => sameStretch(g, a, b, PAIR_M)).filter((s) => s.length > 1);
  const paired = new Set(pairs.flat());
  const rest = known.filter((n) => !paired.has(n));
  const clusters = [...pairs, ...group(rest, (a, b) => dist(a, b) < JUNCTION_M)];

  clusters.forEach((set, index) => {
    const only = set.length === 1 ? (set[0] as number) : -1;
    const kind =
      paired.has(set[0] as number) || (only >= 0 && (g.adj[only] ?? []).length <= 2)
        ? "crossing"
        : "junction";
    const centre: LL = [
      set.reduce((x, n) => x + pos(n)[0], 0) / set.length,
      set.reduce((x, n) => x + pos(n)[1], 0) / set.length,
    ];
    const site: SignalSite = { kind, stages: 1, offset: index * 11, centre, ux: 1, uy: 0, cls: 0 };
    const axes: number[] = []; // the compass line each stage runs along
    for (const node of set) {
      for (const e of g.adj[node] ?? []) {
        const setback =
          only < 0 ? 0 : kind === "junction" ? JUNCTION_SETBACK_M : CROSSING_SETBACK_M;
        const at = stopLine(g, node, e.to, setback);
        const c = pos(node);
        const inward = (centre[0] - c[0]) * at.ux + (centre[1] - c[1]) * at.uy;
        if (only < 0 && inward <= 0) continue;
        const axis = Math.atan2(at.uy, at.ux);
        // Roads facing each other share a stage; roads that cross them wait their turn.
        let stage =
          kind === "crossing" ? 0 : axes.findIndex((a) => Math.abs(Math.cos(a - axis)) > 0.7);
        if (stage < 0 || !axes.length) stage = axes.push(axis) - 1;
        const kerb = (ROAD_HALF_M[e.cls] ?? 1.5) + KERB_GAP_M;
        const beside = (m: number): LL => [at.line[0] - at.uy * m, at.line[1] + at.ux * m];
        const posts: LL[] = [];
        for (const side of [1, -1]) {
          const spot = [0, 0.8, 1.6, 2.4].map((x) => beside(side * (kerb + x)));
          const free = spot.find((p) => clearOfRoads(g, p));
          if (free) posts.push(free);
          else if (side === 1) posts.push(spot[0] as LL);
        }
        byLeg.set(legKey(e.to, node), heads.length);
        heads.push({ site: sites.length, stage, node, setback, cls: e.cls, ...at, posts });
        site.ux = at.ux;
        site.uy = at.uy;
        site.cls = e.cls;
      }
    }
    site.stages = Math.max(1, axes.length);
    // With no road to take turns with, the lights are only there for people crossing.
    if (site.stages === 1) site.kind = "crossing";
    sites.push(site);
  });
  return { sites, heads, byLeg };
}
