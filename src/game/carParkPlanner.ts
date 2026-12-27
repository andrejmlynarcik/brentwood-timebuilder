// Marks out bays in the car parks: rows along the lanes the map records, or in lines of its own
// where it records none. tools/osm/carparks.ts runs it once and the game reads the answer from
// carparks.json. Pure TypeScript: no React, no map imports.
import { BAY_M, HALF_CAR, KERB_BAY_M, stepOf } from "./carParks";
import { Squares, distToSegment, isInside, touches, type LampGround } from "./lampPlanner";
import { KX, KY, type LL } from "./traffic";

// How far a parked car keeps from the middle of each class of road: past the cars that drive there.
export const ROAD_CLEAR_M = [3, 2.5, 2.05];
const WALL_M = 0.4;
const CAR_REACH_M = 3.5; // from the middle of a car to the farthest wall that can be too close
const RAIL_M = 3;
const POST_M = 0.7;
const OVER_M = 0.45; // cars are drawn larger than life, so they may reach this far over the edge
const LANE_M = 6; // between rows that face each other
const REACH_M = [4.9, 7.2] as const; // from the middle of a lane to the middle of a car beside it
const KERB_M = [3.2, 4.2] as const; // the same for cars standing along the lane
const FEWEST = 2; // a row shorter than this is no row
const BIG_M2 = 1500;
const CORNER = 12; // bays that make an empty corner worth filling
const APART_M = 2 * HALF_CAR[0] + 4; // from those bays to the ones beside the map's lanes
const SPARSE_M2 = 60; // with more ground than this to a bay, the map's lanes don't tell it all

export interface Row {
  c: LL; // the middle of the first bay
  heading: number;
  count: number;
  parallel: boolean;
}
interface Spot {
  p: LL;
  ux: number;
  uy: number;
}
interface Wall {
  g: LL[];
  mid: LL;
  reach: number; // from its middle to its farthest corner
}
interface Seg {
  a: LL;
  b: LL;
  cls: number;
}

const turn = (d: LL): number => (Math.atan2(d[0], d[1]) * 180) / Math.PI;
const mean = (l: number[]) => l.reduce((a, b) => a + b, 0) / (l.length || 1);
const area = (g: LL[]) =>
  Math.abs(
    g.reduce((n, a, i) => {
      const b = g[(i + 1) % g.length] as LL;
      return n + a[0] * b[1] - b[0] * a[1];
    }, 0),
  ) / 2;

/** Points all round the edge of a car, close enough together that no lamp slips between. */
const rim: LL[] = [-1, -0.6, -0.2, 0.2, 0.6, 1].flatMap((f) =>
  [-1, 1].map((s): LL => [f * HALF_CAR[0], s * HALF_CAR[1]]),
);
const around = ({ p, ux, uy }: Spot, by = 0): LL[] =>
  rim.map(([f, s]) => {
    const a = f - Math.sign(f) * by;
    const b = s - Math.sign(s) * by;
    return [p[0] + ux * a - uy * b, p[1] + uy * a + ux * b];
  });
/** How far a point is outside a car, or 0 within it. */
const outside = (q: LL, { p, ux, uy }: Spot) => {
  const [x, y] = [q[0] - p[0], q[1] - p[1]];
  return Math.hypot(
    Math.max(0, Math.abs(x * ux + y * uy) - HALF_CAR[0]),
    Math.max(0, Math.abs(y * ux - x * uy) - HALF_CAR[1]),
  );
};
const meets = (a: Spot, b: Spot) => {
  const d = Math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1]);
  if (d > 6.1) return false;
  if (d < 2.2) return true;
  return around(a).some((q) => outside(q, b) < 0.15) || around(b).some((q) => outside(q, a) < 0.15);
};

/**
 * `keepOut` are places with the room each needs, and `posts` the lamps. Both are besides what is on
 * the ground. Green space doesn't count: a car park in a park is still a car park.
 */
export function planCarParks(
  outlines: LL[][],
  ground: LampGround,
  posts: LL[],
  keepOut: { c: LL; m: number }[],
): Row[][] {
  const origin = outlines[0]?.[0] ?? [0, 0];
  const m = (p: LL): LL => [(p[0] - origin[0]) * KX, (p[1] - origin[1]) * KY];
  const CELL = 40;
  const walls = new Squares<Wall>(10);
  const roads = new Squares<Seg>(CELL);
  const rails = new Squares<Seg>(CELL);
  const poles = new Squares<LL>(CELL);
  const kept = new Squares<{ p: LL; m: number }>(CELL);
  const taken = new Squares<Spot>(CELL);
  // Most of the map is nowhere near a car park.
  const nearby = new Squares<true>(CELL);
  for (const g of outlines) nearby.add(true, g.map(m), 2 * CELL);
  for (const g of [
    ...ground.plots.filter((p) => p.k !== "park").map((p) => p.g),
    ...ground.water,
    ...ground.solid,
  ]) {
    const ring = g.map(m);
    const mid: LL = [mean(ring.map((p) => p[0])), mean(ring.map((p) => p[1]))];
    const reach = ring.reduce((n, p) => Math.max(n, Math.hypot(p[0] - mid[0], p[1] - mid[1])), 0);
    if (nearby.at(mid).length || reach > CELL)
      walls.add({ g: ring, mid, reach }, ring, CAR_REACH_M);
  }
  const lay = (to: Squares<Seg>, line: LL[], cls: number) => {
    for (let i = 1; i < line.length; i++) {
      const [a, b] = [m(line[i - 1] as LL), m(line[i] as LL)];
      to.add({ a, b, cls }, [a, b], 8);
    }
  };
  for (const r of ground.roads) if (r.cls <= 2) lay(roads, r.line, r.cls);
  for (const l of ground.rail) lay(rails, l, 0);
  for (const c of [...posts, ...ground.posts]) poles.add(m(c), [m(c)], 5);
  for (const { c, m: room } of keepOut) kept.add({ p: m(c), m: room }, [m(c)], room);

  const isClear = (s: Spot): boolean => {
    if (kept.at(s.p).some((k) => Math.hypot(k.p[0] - s.p[0], k.p[1] - s.p[1]) < k.m)) return false;
    if (poles.at(s.p).some((q) => outside(q, s) < POST_M)) return false;
    const edge = around(s);
    if (
      roads
        .at(s.p)
        .some(
          (r) =>
            distToSegment(s.p, r.a, r.b) < 7 &&
            edge.some((q) => distToSegment(q, r.a, r.b) < (ROAD_CLEAR_M[r.cls] ?? 2)),
        )
    )
      return false;
    if (rails.at(s.p).some((r) => edge.some((q) => distToSegment(q, r.a, r.b) < RAIL_M)))
      return false;
    return !walls
      .at(s.p)
      .some(
        ({ g, mid, reach }) =>
          Math.hypot(mid[0] - s.p[0], mid[1] - s.p[1]) < reach + CAR_REACH_M &&
          (edge.some((q) => touches(q, g, WALL_M)) || g.some((q) => outside(q, s) < WALL_M)),
      );
  };

  return outlines.map((outline) => {
    const g = outline.map(m);
    const size = area(g);
    const xs = g.map((p) => p[0]);
    const ys = g.map((p) => p[1]);
    const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    const known = new Map<string, boolean>();
    /** Whether a car fits here, whatever else is parked. */
    const fits = (s: Spot): boolean => {
      if (s.p[0] < x0 || s.p[0] > x1 || s.p[1] < y0 || s.p[1] > y1) return false;
      if (!isInside(s.p, g)) return false;
      const key = `${Math.round(s.p[0] * 10)}_${Math.round(s.p[1] * 10)}_${Math.round(turn([s.ux, s.uy]))}`;
      let ok = known.get(key);
      if (ok === undefined) {
        ok = around(s, OVER_M).every((q) => isInside(q, g)) && isClear(s);
        known.set(key, ok);
      }
      return ok;
    };
    const inWay = (s: Spot, mine: Spot[]) =>
      mine.some((t) => meets(s, t)) || taken.at(s.p).some((t) => meets(s, t));

    /** Unbroken runs of cars that fit on a line from `a`, going `len` metres along `u`. */
    const runs = (
      a: LL,
      u: LL,
      len: number,
      parallel: boolean,
      isBlocked: (s: Spot) => boolean,
    ): Spot[][] => {
      const pitch = parallel ? KERB_BAY_M : BAY_M;
      const [ux, uy] = parallel ? u : [-u[1], u[0]];
      let best: Spot[][] = [];
      let most = 0;
      for (let slide = 0; slide < pitch; slide += pitch / 4) {
        const all: Spot[][] = [];
        let run: Spot[] = [];
        for (let d = slide; d <= len; d += pitch) {
          const s = { p: [a[0] + u[0] * d, a[1] + u[1] * d] as LL, ux, uy };
          if (fits(s) && !isBlocked(s)) run.push(s);
          else if (run.length) {
            all.push(run);
            run = [];
          }
        }
        if (run.length) all.push(run);
        const good = all.filter((r) => r.length >= (parallel ? 1 : FEWEST));
        const n = good.reduce((k, r) => k + r.length, 0);
        if (n > most) [best, most] = [good, n];
      }
      return best;
    };

    // Rows on both sides of every lane in or beside the car park, longest lane first.
    const lanes = new Set<Seg>();
    for (let x = x0 - 8; x <= x1 + 8 + CELL; x += CELL / 2)
      for (let y = y0 - 8; y <= y1 + 8 + CELL; y += CELL / 2)
        for (const r of roads.at([x, y])) lanes.add(r);
    const lined: Spot[][] = [];
    const mine: Spot[] = [];
    const len = (r: Seg) => Math.hypot(r.b[0] - r.a[0], r.b[1] - r.a[1]);
    for (const r of [...lanes].sort((a, b) => len(b) - len(a))) {
      const l = len(r);
      if (l < 3) continue;
      const u: LL = [(r.b[0] - r.a[0]) / l, (r.b[1] - r.a[1]) / l];
      for (const side of [1, -1]) {
        let best: Spot[][] = [];
        let most = 0;
        for (const parallel of [false, true])
          for (
            let d = (parallel ? KERB_M : REACH_M)[0];
            d <= (parallel ? KERB_M : REACH_M)[1];
            d += 0.25
          ) {
            const a: LL = [r.a[0] - u[1] * side * d, r.a[1] + u[0] * side * d];
            const found = runs(a, u, l, parallel, (s) => inWay(s, mine));
            const n = found.reduce((k, x) => k + x.length, 0);
            if (n > most) [best, most] = [found, n];
          }
        for (const run of best) {
          lined.push(run);
          mine.push(...run);
        }
      }
    }

    // Rows of its own, on lines that follow the longest walls of the car park.
    const layOut = (inUse: Spot[]): Spot[][] => {
      let laid: Spot[][] = [];
      const used = new Squares<Spot>(10);
      for (const s of inUse) used.add(s, [s.p], APART_M);
      const isBlocked = (s: Spot) =>
        used.at(s.p).some((t) => Math.hypot(t.p[0] - s.p[0], t.p[1] - s.p[1]) < APART_M) ||
        inWay(s, []);
      const sides = g
        .map((a, i): LL => {
          const b = g[(i + 1) % g.length] as LL;
          return [b[0] - a[0], b[1] - a[1]];
        })
        .sort((a, b) => Math.hypot(...b) - Math.hypot(...a));
      const ways: LL[] = [];
      for (const d of sides) {
        const l = Math.hypot(...d) || 1;
        const u: LL = [d[0] / l, d[1] / l];
        if (ways.length < 4 && !ways.some((w) => Math.abs(w[0] * u[0] + w[1] * u[1]) > 0.98))
          ways.push(u, [-u[1], u[0]]);
      }
      const DEEP = 2 * HALF_CAR[0] + 0.2;
      let most = 0;
      for (const u of ways) {
        const v: LL = [-u[1], u[0]];
        const as = g.map((p) => p[0] * u[0] + p[1] * u[1]);
        const bs = g.map((p) => p[0] * v[0] + p[1] * v[1]);
        const [a0, a1, b0, b1] = [
          Math.min(...as),
          Math.max(...as),
          Math.min(...bs),
          Math.max(...bs),
        ];
        for (const parallel of [false, true]) {
          // Two rows back to back, then a lane. A strip along a kerb only has room for one row.
          const deep = parallel ? 2 * HALF_CAR[1] + 0.3 : DEEP;
          if (parallel && b1 - b0 > DEEP) continue;
          const unit = 2 * deep + LANE_M;
          const step = size > 4000 ? 1 : 0.5;
          for (let slide = -unit; slide < 0; slide += step) {
            const rows: Spot[][] = [];
            for (let b = b0 + slide; b < b1; b += unit)
              for (const off of [0, deep]) {
                const at = b + off + deep / 2;
                if (at < b0 || at > b1) continue;
                const a: LL = [u[0] * a0 + v[0] * at, u[1] * a0 + v[1] * at];
                rows.push(...runs(a, u, a1 - a0, parallel, isBlocked));
              }
            const n = rows.reduce((k, x) => k + x.length, 0);
            if (n > most) [laid, most] = [rows, n];
          }
        }
      }
      return laid;
    };
    const total = (rows: Spot[][]) => rows.reduce((n, r) => n + r.length, 0);
    let rows = lined;
    if (!mine.length || size / mine.length > SPARSE_M2) {
      const laid = layOut([]);
      if (total(laid) > mine.length) rows = laid;
    }
    if (rows === lined && size > BIG_M2) {
      // A corner that no lane on the map reaches, with room for another way in beside those rows.
      const corner = layOut(mine).filter((run) => run.length >= CORNER / 4);
      if (total(corner) >= CORNER) rows = [...lined, ...corner];
    }
    for (const s of rows.flat()) taken.add(s, [s.p], 7);
    return rows.map((run) => {
      const [s, next] = run as [Spot, Spot?];
      let heading = (Math.round(turn([s.ux, s.uy]) * 100) / 100 + 360) % 360;
      const parallel =
        !!next && Math.abs((next.p[0] - s.p[0]) * s.ux + (next.p[1] - s.p[1]) * s.uy) > 1;
      const step = stepOf(heading, parallel);
      // A row is counted to the right of its first car, so turn those that go the other way.
      if (next && step[0] * (next.p[0] - s.p[0]) + step[1] * (next.p[1] - s.p[1]) < 0)
        heading = (Math.round((heading + 180) * 100) / 100) % 360;
      return {
        c: [origin[0] + s.p[0] / KX, origin[1] + s.p[1] / KY] as LL,
        heading,
        count: run.length,
        parallel,
      };
    });
  });
}
