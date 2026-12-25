// Works out what a builder would know about each plot from its outline alone: which houses are
// joined into semis and terraces, which side faces the street, and how the roof divides up.
// Pure TypeScript: no three.js and no map imports.
import type { DrawnPlot } from "@/game/rules";
import type { P2 } from "./mesh";

type LL = [number, number];
export interface Road {
  line: LL[];
  /** Named roads are streets; the others are often drives and back lanes. */
  named: boolean;
}

export interface Edge {
  a: P2;
  b: P2;
  w: number;
  /** Unit normal, pointing out. */
  n: P2;
  /** True where another building is built against this wall. */
  party: boolean;
}

export interface Site {
  plot: DrawnPlot;
  ring: P2[]; // anticlockwise, not closed, in metres from the tile's centre
  edges: Edge[];
  /** Unit direction to the street. */
  street: P2;
  /** The lowest plot id among the houses joined to this one, and how many there are. */
  group: number;
  joined: number;
}

export const area = (r: P2[]) =>
  r.reduce((s, p, i) => {
    const q = r[(i + 1) % r.length] as P2;
    return s + p[0] * q[1] - q[0] * p[1];
  }, 0) / 2;

/** Turns lon, lat into metres from an origin. */
export const metresFrom = (o: LL) => {
  const kx = 111320 * Math.cos((o[1] * Math.PI) / 180);
  return (p: LL): P2 => [(p[0] - o[0]) * kx, (p[1] - o[1]) * 110540];
};

/** An outline without its closing point, its tiny steps and the points along straight walls. */
export function tidy(points: P2[]): P2[] {
  let r = points.filter((p, i) => {
    const q = points[i - 1];
    return !q || Math.hypot(p[0] - q[0], p[1] - q[1]) > 0.25;
  });
  const first = r[0];
  const last = r[r.length - 1];
  if (r.length > 1 && first && last && Math.hypot(first[0] - last[0], first[1] - last[1]) < 0.25)
    r = r.slice(0, -1);
  for (let again = true; again && r.length > 3;) {
    const i = r.findIndex((p, j) => {
      const a = r[(j + r.length - 1) % r.length] as P2;
      const b = r[(j + 1) % r.length] as P2;
      const w = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      return Math.abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / w < 0.12;
    });
    again = i >= 0;
    if (again) r.splice(i, 1);
  }
  return area(r) < 0 ? r.reverse() : r;
}

const CELL = 8;

/** Marks the walls two buildings share, and finds which buildings are joined through them. */
function join(sites: Site[]): void {
  const cells = new Map<number, [site: number, edge: Edge][]>();
  const root = sites.map((_, i) => i);
  const find = (i: number): number => {
    while (root[i] !== i) i = root[i] = root[root[i] as number] as number;
    return i;
  };
  sites.forEach((s, i) => {
    if (s.plot.k === "small") return;
    for (const e of s.edges) {
      if (e.w < 2) continue;
      const seen = new Set<Edge>();
      const steps = Math.ceil(e.w / (CELL / 2));
      const keys = new Set<number>();
      for (let k = 0; k <= steps; k++) {
        const x = e.a[0] + ((e.b[0] - e.a[0]) * k) / steps + e.n[0] * 0.3;
        const y = e.a[1] + ((e.b[1] - e.a[1]) * k) / steps + e.n[1] * 0.3;
        keys.add(Math.floor(x / CELL) * 100003 + Math.floor(y / CELL));
      }
      const [ux, uy] = [(e.b[0] - e.a[0]) / e.w, (e.b[1] - e.a[1]) / e.w];
      for (const key of keys)
        for (let near = -1; near <= 1; near++)
          for (let side = -1; side <= 1; side++)
            for (const [j, f] of cells.get(key + near * 100003 + side) ?? []) {
              if (j === i || seen.has(f)) continue;
              seen.add(f);
              if (e.n[0] * f.n[0] + e.n[1] * f.n[1] > -0.99) continue;
              const off = (p: P2) => (p[0] - e.a[0]) * e.n[0] + (p[1] - e.a[1]) * e.n[1];
              if (Math.abs(off(f.a)) > 0.6 || Math.abs(off(f.b)) > 0.6) continue;
              const at = (p: P2) => (p[0] - e.a[0]) * ux + (p[1] - e.a[1]) * uy;
              const lap = Math.min(e.w, at(f.a)) - Math.max(0, at(f.b));
              if (lap < 2) continue;
              if (lap > e.w * 0.5) e.party = true;
              if (lap > f.w * 0.5) f.party = true;
              const [p, q] = [find(i), find(j)];
              root[Math.max(p, q)] = Math.min(p, q);
            }
      for (const key of keys) {
        const held = cells.get(key);
        if (held) held.push([i, e]);
        else cells.set(key, [[i, e]]);
      }
    }
  });
  const count = new Map<number, { n: number; id: number }>();
  sites.forEach((s, i) => {
    const c = count.get(find(i)) ?? { n: 0, id: s.plot.id };
    count.set(find(i), { n: c.n + 1, id: Math.min(c.id, s.plot.id) });
  });
  sites.forEach((s, i) => {
    const c = count.get(find(i));
    s.group = c?.id ?? s.plot.id;
    s.joined = c?.n ?? 1;
  });
}

function streetFrom(c: P2, segments: [P2, P2, number][]): P2 {
  let best = 90;
  let to: P2 = [0, -1];
  for (const [a, b, far] of segments) {
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const t = ((c[0] - a[0]) * dx + (c[1] - a[1]) * dy) / (dx * dx + dy * dy || 1);
    const k = Math.min(1, Math.max(0, t));
    const x = a[0] + dx * k - c[0];
    const y = a[1] + dy * k - c[1];
    const d = Math.hypot(x, y);
    if (d * far < best && d > 0.5) {
      best = d * far;
      to = [x / d, y / d];
    }
  }
  return to;
}

export function survey(plots: DrawnPlot[], roads: Road[], origin: LL): Site[] {
  const toM = metresFrom(origin);
  const segments = roads.flatMap(({ line, named }) => {
    const m = line.map(toM);
    return m.slice(1).map((b, i): [P2, P2, number] => [m[i] as P2, b, named ? 1 : 1.8]);
  });
  const sites = plots.flatMap((plot): Site[] => {
    const ring = tidy(plot.g.map(toM));
    if (ring.length < 3 || area(ring) < 1) return [];
    const edges = ring.map((a, i): Edge => {
      const b = ring[(i + 1) % ring.length] as P2;
      const w = Math.hypot(b[0] - a[0], b[1] - a[1]) || 0.01;
      return { a, b, w, n: [(b[1] - a[1]) / w, (a[0] - b[0]) / w], party: false };
    });
    const street = streetFrom(toM(plot.c), segments);
    return [{ plot, ring, edges, street, group: plot.id, joined: 1 }];
  });
  join(sites);
  return sites;
}

/** The wall most squarely facing the street, or null when all of those are shared. */
export function frontOf(s: Site): Edge | null {
  let best: Edge | null = null;
  let top = 0;
  for (const e of s.edges) {
    if (e.party || e.w < 2) continue;
    const facing = e.n[0] * s.street[0] + e.n[1] * s.street[1];
    const score = facing * Math.min(e.w, 9);
    if (facing > 0.45 && score > top) {
      top = score;
      best = e;
    }
  }
  return (
    best ?? s.edges.reduce<Edge | null>((m, e) => (e.party || (m && m.w >= e.w) ? m : e), null)
  );
}

/** A rectangle with its corners anticlockwise; its ridge runs the way of the first side. */
export type Rect = [P2, P2, P2, P2];

/**
 * Splits an outline of square corners into the overlapping rectangles its roofs stand on, the main
 * one first. Returns null for shapes with slanting walls.
 */
export function rectangles(ring: P2[], along: P2): Rect[] | null {
  const [cx, cy] = ring[0] as P2;
  const uv = ring.map(([x, y]): P2 => [
    (x - cx) * along[0] + (y - cy) * along[1],
    -(x - cx) * along[1] + (y - cy) * along[0],
  ]);
  const n = uv.length;
  for (let i = 0; i < n; i++) {
    const p = uv[i] as P2;
    const q = uv[(i + 1) % n] as P2;
    if (Math.min(Math.abs(p[0] - q[0]), Math.abs(p[1] - q[1])) > 0.9) return null;
  }
  const marks = (vals: number[]) => {
    const out: number[] = [];
    for (const v of [...vals].sort((a, b) => a - b))
      if (!out.length || v - (out[out.length - 1] as number) > 0.9) out.push(v);
    return out;
  };
  const us = marks(uv.map((p) => p[0]));
  const vs = marks(uv.map((p) => p[1]));
  const [nu, nv] = [us.length - 1, vs.length - 1];
  if (nu < 1 || nv < 1 || nu * nv > 80) return null;
  const inside = (x: number, y: number) => {
    let hit = false;
    for (let i = 0, j = n - 1; i < n; j = i++) {
      const [xi, yi] = uv[i] as P2;
      const [xj, yj] = uv[j] as P2;
      if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) hit = !hit;
    }
    return hit;
  };
  const u = (i: number) => us[i] as number;
  const v = (j: number) => vs[j] as number;
  const cell: boolean[][] = Array.from({ length: nu }, (_, i) =>
    Array.from({ length: nv }, (_, j) => inside((u(i) + u(i + 1)) / 2, (v(j) + v(j + 1)) / 2)),
  );
  const bare = cell.map((c) => [...c]);
  const picked: [number, number, number, number][] = [];
  for (let round = 0; round < 5; round++) {
    let best: [number, number, number, number] | null = null;
    let top = 0;
    for (let i = 0; i < nu; i++)
      for (let j = 0; j < nv; j++) {
        if (!cell[i]?.[j]) continue;
        let reach = nv;
        for (let k = i; k < nu && cell[k]?.[j]; k++) {
          let e = j;
          while (e < reach && cell[k]?.[e]) e++;
          reach = e;
          for (let l = j; l < reach; l++) {
            const [w, h] = [u(k + 1) - u(i), v(l + 1) - v(j)];
            let gain = 0;
            for (let x = i; x <= k; x++)
              for (let y = j; y <= l; y++)
                if (bare[x]?.[y]) gain += (u(x + 1) - u(x)) * (v(y + 1) - v(y));
            const score = gain * Math.min(1, Math.min(w, h) / 5) + w * h * 0.001;
            if (gain > 1 && Math.min(w, h) > 1.4 && score > top) {
              top = score;
              best = [i, k + 1, j, l + 1];
            }
          }
        }
      }
    if (!best) break;
    picked.push(best);
    for (let x = best[0]; x < best[1]; x++)
      for (let y = best[2]; y < best[3]; y++) (bare[x] as boolean[])[y] = false;
  }
  const main = picked[0];
  if (!main) return null;
  const back = (p: number, q: number): P2 => [
    cx + p * along[0] - q * along[1],
    cy + p * along[1] + q * along[0],
  ];
  return picked.map(([i0, i1, j0, j1], k): Rect => {
    let [a, b, c, d] = [u(i0), u(i1), v(j0), v(j1)];
    if (k > 0) {
      // A wing starts under the main ridge instead of running out through the far wall.
      const [mu, mv] = [(u(main[0]) + u(main[1])) / 2, (v(main[2]) + v(main[3])) / 2];
      if (d - c > b - a && c < mv && d > mv) {
        if (i0 >= main[0] && i1 <= main[1]) {
          if (j0 === main[2] && j1 > main[3]) c = mv;
          else if (j1 === main[3] && j0 < main[2]) d = mv;
        }
      } else if (b - a >= d - c && a < mu && b > mu && j0 >= main[2] && j1 <= main[3]) {
        if (i0 === main[0] && i1 > main[1]) a = mu;
        else if (i1 === main[1] && i0 < main[0]) b = mu;
      }
    }
    return [back(a, c), back(b, c), back(b, d), back(a, d)];
  });
}

/** The same rectangle with its ridge running the other way. */
export const turned = ([a, b, c, d]: Rect): Rect => [b, c, d, a];

export const sides = ([a, b, c]: Rect): [along: number, across: number] => [
  Math.hypot(b[0] - a[0], b[1] - a[1]),
  Math.hypot(c[0] - b[0], c[1] - b[1]),
];

/** An outline pulled in by d metres (or pushed out when negative), corner by corner. */
export function inset(ring: P2[], d: number): P2[] {
  const n = ring.length;
  return ring.map((p, i) => {
    const a = ring[(i + n - 1) % n] as P2;
    const b = ring[(i + 1) % n] as P2;
    const e = Math.hypot(p[0] - a[0], p[1] - a[1]) || 1;
    const f = Math.hypot(b[0] - p[0], b[1] - p[1]) || 1;
    const n1: P2 = [(p[1] - a[1]) / e, (a[0] - p[0]) / e];
    const n2: P2 = [(b[1] - p[1]) / f, (p[0] - b[0]) / f];
    const k = d / Math.max(0.35, 1 + n1[0] * n2[0] + n1[1] * n2[1]);
    return [p[0] - (n1[0] + n2[0]) * k, p[1] - (n1[1] + n2[1]) * k];
  });
}
