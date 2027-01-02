// The shapes of the flyovers and underpasses, built in code from src/game/flyovers.ts: raised roads
// on earth between walls or on piers, cuttings with walls and parapets, and the ground round them.
// Points are metres: x east, y north, z up from FLYOVER_ORIGIN. Everything is filed by map tile.
import { ShapeUtils, Vector2 } from "three";
import {
  FLYOVER_ORIGIN,
  NO_LEFT,
  NO_RIGHT,
  OPEN_BELOW,
  type FlyoverRoad,
  type Flyovers,
  type V3,
} from "@/game/flyovers";
import { tileIdAt, type TileId } from "@/game/grid";
import { KX, KY, TRAM, type LL } from "@/game/traffic";
import { EDGE_M, ROAD_M } from "@/game/pavements";
import { Builder, type Part } from "./bridgeModel";
import { PAVEMENT_U, pictureLength, type Flat } from "./roadModel";

const VERGE_M = 0.7; // beside a sunken road, as in flyovers.py
const DECK_M = 0.8; // how thick a bridge is
const WALL_M = 0.25;
/** The edge lies a little lower, so that it does not show on a road that runs into this one. */
const EDGE_BELOW_M = 0.12;
const PARAPET_M = 0.95;
const FLAT_M = 0.03;
const LEVEL_M = 0.15;
const STONE = "#c6bca6";
const DECK = "#d3cab6";
const CUTTING = "#b3aa96";
const FLOOR = "#a59c88";
const TRACK = "#4a4640";
const ROUND = 12; // corners of the round end of a road

const PLAIN_U = [0.2, 0.4] as const; // asphalt without lines, in the picture of the road

/** What a tile holds. Roads are covered like the flat ones; masks are not seen at all. */
export interface FlyoverPart {
  solid: Part;
  edge: Flat;
  road: Flat;
  mask: number[];
}

export function buildFlyovers(all: Flyovers): Map<TileId, FlyoverPart> {
  const m = new Builder();
  const flat = new Map<TileId, Omit<FlyoverPart, "solid">>();
  const nothing = (): Omit<FlyoverPart, "solid"> => ({
    edge: { at: [], uv: [] },
    road: { at: [], uv: [] },
    mask: [],
  });
  let here = nothing();
  const on = (x: number, y: number) => {
    m.on(x, y);
    const id = tileIdAt([FLYOVER_ORIGIN[0] + x / KX, FLYOVER_ORIGIN[1] + y / KY]) ?? "";
    let part = flat.get(id);
    if (!part) flat.set(id, (part = nothing()));
    here = part;
  };
  /** Two triangles, with the picture from u[0] to u[1] across and from v[0] to v[1] along. */
  const quad = (to: Flat, [a, b, c, d]: [V3, V3, V3, V3], u: readonly number[], v: number[]) => {
    const [u0 = 0, u1 = 0, v0 = 0, v1 = 0] = [...u, ...v];
    to.at.push(...a, ...b, ...c, ...a, ...c, ...d);
    to.uv.push(u0, v0, u1, v0, u1, v1, u0, v0, u1, v1, u0, v1);
  };

  for (const r of all.roads) lay(r);

  function lay({ cls, pts, signs }: FlyoverRoad) {
    const way = pts.map((_, i): LL => {
      // Halfway between the stretches that meet here, so that a bend has no gap.
      const [a, b] = [pts[Math.max(0, i - 1)] as V3, pts[Math.min(pts.length - 1, i + 1)] as V3];
      const p = pts[i] as V3;
      const [l, n] = [
        Math.hypot(p[0] - a[0], p[1] - a[1]) || 1,
        Math.hypot(b[0] - p[0], b[1] - p[1]) || 1,
      ];
      const x = (p[0] - a[0]) / l + (b[0] - p[0]) / n;
      const y = (p[1] - a[1]) / l + (b[1] - p[1]) / n;
      const len = Math.hypot(x, y) || 1;
      return [x / len, y / len];
    });
    const side = (i: number, off: number, z: number): V3 => {
      const [p, [ux, uy]] = [pts[i] as V3, way[i] as LL];
      return [p[0] - uy * off, p[1] + ux * off, z];
    };
    const edge = EDGE_M[cls] ?? 2;
    const road = ROAD_M[cls] ?? 1.5;
    const long = pictureLength(cls);
    const far = [0]; // how far along each point is
    for (let i = 1; i < pts.length; i++) {
      const [a, b] = [pts[i - 1] as V3, pts[i] as V3];
      far.push((far[i - 1] ?? 0) + Math.hypot(b[0] - a[0], b[1] - a[1]));
    }
    for (let i = 0; i + 1 < pts.length; i++) {
      const [a, b] = [pts[i] as V3, pts[i + 1] as V3];
      const [za, zb] = [a[2], b[2]];
      if (Math.max(Math.abs(za), Math.abs(zb)) < FLAT_M) continue;
      on((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
      const sign = signs[i] ?? 0;
      const mid = (za + zb) / 2;
      const bridge = (sign & OPEN_BELOW) > 0;
      const slab = (
        l: number,
        r: number,
        top: [number, number],
        low: [number, number],
        col: string,
      ) =>
        m.solid(
          [side(i, l, top[0]), side(i, r, top[0]), side(i, r, low[0]), side(i, l, low[0])],
          [
            side(i + 1, l, top[1]),
            side(i + 1, r, top[1]),
            side(i + 1, r, low[1]),
            side(i + 1, l, low[1]),
          ],
          col,
        );
      if (cls === TRAM) {
        for (const off of [0.72, -0.72])
          slab(off + 0.07, off - 0.07, [za + 0.14, zb + 0.14], [za, zb], TRACK);
      } else {
        // Where it leaves the ground it lies on top, to cover the round end of the flat road.
        const top = (z: number, drop: number) =>
          Math.abs(z) < LEVEL_M ? Math.max(z, 0.02) : z - drop;
        const along = [(far[i] ?? 0) / long, (far[i + 1] ?? 0) / long];
        const strip = (to: Flat, l: number, r: number, drop: number, u: readonly number[]) =>
          quad(
            to,
            [
              side(i, l, top(za, drop)),
              side(i, r, top(za, drop)),
              side(i + 1, r, top(zb, drop)),
              side(i + 1, l, top(zb, drop)),
            ],
            u,
            along,
          );
        // Where another road runs into this one there is no edge between them.
        for (const [no, k] of [
          [NO_LEFT, 1],
          [NO_RIGHT, -1],
        ] as const) {
          const joined = (sign & no) > 0;
          if (!joined) strip(here.edge, k * edge, k * road * 0.9, EDGE_BELOW_M, [0, PAVEMENT_U]);
          // No middle line: most raised roads are one half of a dual carriageway.
          strip(here.road, k * road, 0, 0, joined ? PLAIN_U : [PAVEMENT_U, PLAIN_U[1]]);
        }
        // Round where it begins and ends, like the flat roads, to fill the corners at a junction.
        for (const end of [i === 0 ? 0 : -1, i + 2 === pts.length ? i + 1 : -1]) {
          const c = pts[end];
          if (!c || Math.abs(c[2]) < LEVEL_M) continue; // the flat road goes on from here
          for (const [to, half, drop] of [
            [here.edge, edge, EDGE_BELOW_M],
            [here.road, road, 0],
          ] as const)
            for (let k = 0; k < ROUND; k++) {
              const at = (n: number): V3 => {
                const t = (n / ROUND) * 2 * Math.PI;
                return [c[0] + Math.cos(t) * half, c[1] + Math.sin(t) * half, c[2] - drop];
              };
              to.at.push(c[0], c[1], c[2] - drop, ...at(k), ...at(k + 1));
              const u = to === here.edge ? PAVEMENT_U / 2 : PLAIN_U[0];
              to.uv.push(u, 0, u, 0.01, u + 0.01, 0.01);
            }
        }
      }
      if (Math.max(Math.abs(za), Math.abs(zb)) < LEVEL_M) continue;
      if (bridge || mid > 0) {
        const low = (z: number) => (bridge ? z - DECK_M : Math.min(0, z - 0.18));
        slab(edge, -edge, [za - 0.02, zb - 0.02], [low(za), low(zb)], bridge ? DECK : STONE);
      } else {
        const half = edge + VERGE_M;
        slab(half, -half, [za - 0.18, zb - 0.18], [za - 0.3, zb - 0.3], FLOOR);
      }
      for (const [no, s] of [
        [NO_LEFT, 1],
        [NO_RIGHT, -1],
      ] as const) {
        if (sign & no) continue;
        if (mid > 0.5 || bridge) {
          const off = s * edge;
          const top: [number, number] = [za + PARAPET_M, zb + PARAPET_M];
          slab(off, off - s * WALL_M, top, [za - 0.02, zb - 0.02], DECK);
        } else if (mid < 0) {
          // The top stays under the mask, so that only the inside of the wall is seen.
          const off = s * (edge + VERGE_M);
          slab(off, off + s * WALL_M, [-0.06, -0.06], [za - 0.3, zb - 0.3], CUTTING);
        }
      }
    }
  }

  const along = (line: LL[], z: [top: number, low: number], wide: number, colour: string) => {
    for (let i = 1; i < line.length; i++) {
      const [a, b] = [line[i - 1] as LL, line[i] as LL];
      on((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
      const z0 = (z[0] + z[1]) / 2;
      m.bar([...a, z0], [...b, z0], wide, z[0] - z[1], colour);
    }
  };
  for (const line of all.rims) along(line, [PARAPET_M, 0], WALL_M, DECK);
  for (const line of all.mouths) along(line, [PARAPET_M, -DECK_M], WALL_M * 1.2, DECK);
  for (const {
    at: [x, y, z],
    ux,
    uy,
    half,
  } of all.piers) {
    on(x, y);
    const w = half - 0.6;
    const top = z - DECK_M / 2;
    m.bar([x - uy * w, y + ux * w, top / 2], [x + uy * w, y - ux * w, top / 2], 0.9, top, STONE);
  }
  for (const rings of all.masks) {
    const [outline = [], ...holes] = rings.map((g) => g.map(([x, y]) => new Vector2(x, y)));
    const corners = [outline, ...holes].flat();
    const xs = outline.map((p) => p.x);
    const ys = outline.map((p) => p.y);
    // A mask fills one tile at most, so the middle of its box is on that tile.
    on((Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...ys) + Math.max(...ys)) / 2);
    for (const t of ShapeUtils.triangulateShape(outline, holes))
      for (const i of t) here.mask.push(corners[i]?.x ?? 0, corners[i]?.y ?? 0, -0.03);
  }
  const empty: Part = { at: [], colours: [] };
  return new Map(
    [...flat].map(([id, f]) => [id, { ...f, solid: m.tiles.get(id)?.solid ?? empty }]),
  );
}
