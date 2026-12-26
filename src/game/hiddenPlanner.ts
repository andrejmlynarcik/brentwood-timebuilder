// Works out where a hidden house could stand: beside a road, on ground with nothing on it. It
// takes a while for the whole map, so tools/osm/hidden.ts runs it once and the game picks from
// hiddenSpots.json. Pure TypeScript: no React, no map imports.
import { HOUSE_RADIUS_M, type Spot } from "./hidden";
import { Squares, distToSegment, isVerge, touches, type LampGround } from "./lampPlanner";
import { ROAD_HALF_M } from "./signals";
import { KX, KY, type LL } from "./traffic";

export const SPOT_GAP_M = 220; // from one possible place to the next
const STEP_M = 12;
const GAP_M = 1; // left free round a house
const RAIL_M = 6;
const POST_M = 0.6;

/** `lamps` are the street lamps as they already stand. */
export function planSpots(ground: LampGround, lamps: LL[], onMap: (c: LL) => boolean): Spot[] {
  const origin = ground.roads[0]?.line[0] ?? [0, 0];
  const m = (c: LL): LL => [(c[0] - origin[0]) * KX, (c[1] - origin[1]) * KY];
  const R = HOUSE_RADIUS_M;
  const reach = R + RAIL_M + 2;

  const solid = new Squares<LL[]>(30);
  const lines = new Squares<{ a: LL; b: LL; keep: number }>(30);
  const posts = new Squares<LL>(30);
  const addSolid = (g: LL[]) => {
    const shape = g.map(m);
    solid.add(shape, shape, reach);
  };
  // Fields and verges are fine to stand on. Parks with a name are left as they are.
  for (const p of ground.plots) if (p.k !== "park" || !isVerge(p)) addSolid(p.g);
  for (const g of [...ground.water, ...ground.solid]) addSolid(g);
  const addLine = (line: LL[], keep: number) => {
    for (let i = 1; i < line.length; i++) {
      const a = m(line[i - 1] as LL);
      const b = m(line[i] as LL);
      lines.add({ a, b, keep }, [a, b], reach);
    }
  };
  for (const r of ground.roads) addLine(r.line, R + GAP_M + (ROAD_HALF_M[r.cls] ?? 0.6));
  for (const l of ground.rail) addLine(l, R + RAIL_M);
  for (const c of [...ground.posts, ...lamps]) posts.add(m(c), [m(c)], reach);

  const isFree = (p: LL) =>
    !lines.at(p).some((s) => distToSegment(p, s.a, s.b) < s.keep) &&
    !posts.at(p).some((q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < R + POST_M) &&
    !solid.at(p).some((g) => touches(p, g, R + GAP_M));

  const placed = new Squares<LL>(SPOT_GAP_M);
  const out: Spot[] = [];
  for (const r of ground.roads) {
    const half = ROAD_HALF_M[r.cls];
    if (half === undefined) continue; // a footpath
    const off = half + R + GAP_M + 0.5;
    for (let k = 1; k < r.line.length; k++) {
      const a = m(r.line[k - 1] as LL);
      const b = m(r.line[k] as LL);
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (len < 1) continue;
      const u: LL = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
      for (let s = STEP_M / 2; s < len; s += STEP_M)
        for (const hand of [1, -1]) {
          const side: LL = [-u[1] * hand, u[0] * hand];
          const p: LL = [a[0] + u[0] * s + side[0] * off, a[1] + u[1] * s + side[1] * off];
          if (placed.at(p).some((q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < SPOT_GAP_M)) continue;
          const c: LL = [
            Math.round((origin[0] + p[0] / KX) * 1e6) / 1e6,
            Math.round((origin[1] + p[1] / KY) * 1e6) / 1e6,
          ];
          if (!onMap(c) || !isFree(p)) continue;
          placed.add(p, [p], SPOT_GAP_M);
          // Models face south; turned clockwise until they look at the road.
          const turn = Math.round((Math.atan2(side[0], side[1]) * 180) / Math.PI);
          out.push([c[0], c[1], (turn + 360) % 360]);
        }
    }
  }
  return out;
}
