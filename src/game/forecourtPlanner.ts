// Works out where the cars for sale stand outside each dealership, in rows that follow its
// building, clear of everything else. tools/osm/forecourts.ts runs it once and the game reads the
// answer from forecourts.json. Pure TypeScript: no React, no map imports.
import type { Forecourt } from "./forecourts";
import { isInside, surveyLamps, touches, type LampGround } from "./lampPlanner";
import type { Plot } from "./rules";
import { KX, KY, type LL } from "./traffic";

type Site = Pick<Plot, "id" | "a" | "c"> & { g: LL[] };

const REACH_M = 38; // how far from the building its cars may stand
const HALF: LL = [2.9, 1.1]; // half a car as drawn, along and across
const BAY_M = 3.1; // from one car to the next in a row
const ROW_M = 8.6; // from one row to the next, with room to walk and turn
const WALL_M = 1.2;
const LAMP_M = 3.6;
const ROAD_M = 1; // from the edge of a car to where lamps may stand beside a road
const HOUSE_M = 16; // a hidden house needs this much room
const FLAG_M = 1.9; // from the middle of a row's last car to its flag
const FEWEST = 4;
const MOST = 22;

const wantedBy = (p: Site) => Math.min(MOST, Math.max(FEWEST, Math.round(6 + p.a / 70)));
const round = (n: number) => Math.round(n * 10) / 10;

/** The direction of the longest wall, as a unit vector. */
function along(g: LL[]): LL {
  let best: LL = [1, 0];
  let most = 0;
  g.forEach((a, i) => {
    const b = g[(i + 1) % g.length] as LL;
    const d: LL = [b[0] - a[0], b[1] - a[1]];
    const w = Math.hypot(...d);
    if (w <= most) return;
    most = w;
    best = [d[0] / w, d[1] / w];
  });
  return best;
}

/** `lamps` and `houses` are places to stay clear of, besides what is on the ground. */
export function planForecourts(
  sites: Site[],
  ground: LampGround,
  lamps: LL[],
  houses: LL[],
): Forecourt[] {
  const taken: LL[] = []; // cars placed for any dealer, so that neighbours don't overlap
  return sites.flatMap((site) => {
    const within = (c: LL | undefined, m: number) =>
      !!c && Math.abs(c[0] - site.c[0]) * KX < m && Math.abs(c[1] - site.c[1]) * KY < m;
    const M = 140;
    const near = (l: LL[]) => l.some((c) => within(c, M));
    const local: LampGround = {
      ...ground,
      roads: ground.roads.filter((r) => r.line.some((c) => within(c, 400))),
      plots: ground.plots.filter((p) => within(p.g[0], M + 200)),
      water: ground.water.filter(near),
      rail: ground.rail.filter((l) => l.some((c) => within(c, 600))),
      solid: ground.solid.filter(near),
      posts: ground.posts.filter((c) => within(c, M)),
      real: [],
    };
    const { m, isFree } = surveyLamps(local, site.c);
    const own = site.g.map(m);
    const others = local.plots
      .filter((p) => p.k !== "park" && p.g !== site.g)
      .map((p) => p.g.map(m));
    const posts = lamps.filter((c) => within(c, M)).map(m);
    const kept = houses.filter((c) => within(c, M)).map(m);
    const cars = taken.filter((c) => within(c, M)).map(m);
    const u = along(own);
    const v: LL = [-u[1], u[0]];
    const place = (a: number, b: number): LL => [u[0] * a + v[0] * b, u[1] * a + v[1] * b];

    /** Cars stand across the rows: `far` runs along the car and `side` across it. */
    const edge = (p: LL, grow: number): LL[] =>
      [-1, -0.5, 0, 0.5, 1].flatMap((f) =>
        [-1, 1].map((s): LL => {
          const d = place(s * (HALF[1] + grow), f * (HALF[0] + grow));
          return [p[0] + d[0], p[1] + d[1]];
        }),
      );
    const fits = (p: LL): boolean =>
      !posts.some((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < LAMP_M) &&
      !kept.some((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < HOUSE_M) &&
      !cars.some((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < 6) &&
      edge(p, ROAD_M).every((q) => isFree(q, true));
    /** Nearer to this building than to any other, or the row would be in somebody's garden. */
    const isOwn = (p: LL): boolean => {
      for (let r = WALL_M; r <= REACH_M; r += 2) {
        const mine = touches(p, own, r);
        if (others.some((g) => touches(p, g, mine ? r - 2 : r))) return false;
        if (mine) return true;
      }
      return false;
    };

    // Rows on a grid laid against the walls. Every way of sliding it is tried for the most cars.
    const as = own.map((p) => p[0] * u[0] + p[1] * u[1]);
    const bs = own.map((p) => p[0] * v[0] + p[1] * v[1]);
    const [a0, a1] = [Math.min(...as), Math.max(...as)];
    const [b0, b1] = [Math.min(...bs), Math.max(...bs)];
    const wanted = wantedBy(site);
    let best: { score: number; spots: LL[] } = { score: 0, spots: [] };
    for (let slide = 0; slide < BAY_M; slide += 1)
      for (let gap = 0; gap < 6; gap += 1.5) {
        const rows: LL[][] = [];
        for (const side of [1, -1])
          for (let k = 0; k * ROW_M < REACH_M; k++) {
            const b = (side > 0 ? b1 : b0) + side * (WALL_M + HALF[0] + 0.6 + gap + k * ROW_M);
            rows.push(run(b));
          }
        // Beside the building, where it has yards at its ends.
        for (let b = b0 + HALF[0] + gap; b <= b1 - HALF[0]; b += ROW_M) rows.push(run(b));
        function run(b: number): LL[] {
          const row: LL[] = [];
          for (let a = a0 - REACH_M + slide; a <= a1 + REACH_M; a += BAY_M) {
            const p = place(a, b);
            if (!isInside(p, own) && fits(p) && isOwn(p)) row.push([a, b]);
          }
          return row;
        }
        // Full rows first, because a forecourt has lines of cars and not one here and there.
        const spots = rows
          .filter((r) => r.length > 1)
          .sort((x, y) => y.length - x.length)
          .flat()
          .slice(0, wanted);
        const lines = new Set(spots.map((s) => s[1])).size;
        const score = spots.length - lines * 0.4;
        if (score > best.score) best = { score, spots };
      }
    if (!best.spots.length) return [];
    const heading = (Math.atan2(v[0], v[1]) * 180) / Math.PI;
    const at = best.spots.map(([a, b]) => place(a, b));
    // A flag at both ends of each row, level with the cars' noses.
    const flags = [...new Set(best.spots.map((s) => s[1]))].flatMap((b) => {
      const row = best.spots.filter((s) => s[1] === b).map((s) => s[0]);
      return [Math.min(...row) - FLAG_M, Math.max(...row) + FLAG_M]
        .map((a) => place(a, b + HALF[0]))
        .filter((p) => isFree(p, true));
    });
    for (const p of at) taken.push([site.c[0] + p[0] / KX, site.c[1] + p[1] / KY]);
    return [
      {
        plot: site.id,
        c: site.c,
        heading: Math.round((heading + 360) % 360),
        flags: flags.map((p): LL => [round(p[0]), round(p[1])]),
        cars: at.map((p): LL => [round(p[0]), round(p[1])]),
      },
    ];
  });
}
