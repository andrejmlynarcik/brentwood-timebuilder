// Checks the marked-out car parks of both cities: nothing parks on a road, in a building or on
// another car, and they are busier by day than at night.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { ROAD_CLEAR_M, planCarParks } from "./carParkPlanner";
import { HALF_CAR, carParksIn, type Bay, type CarParkFile } from "./carParks";
import { CITIES } from "./city";
import { parkedShare } from "./daylight";
import { tileBounds } from "./grid";
import { Squares, distToSegment, isInside, type LampGround } from "./lampPlanner";
import { PARKED } from "./parked";
import type { TileData } from "./tileLoader";
import { KX, KY, buildGraph, networkFrom, roadsNear, type LL, type RawNetwork } from "./traffic";

const read = <T>(file: string) => JSON.parse(readFileSync(`public/data/${file}`, "utf8")) as T;
const file = read<CarParkFile>("carparks.json");
const ids = Object.keys(file);
const parks = ids.map((id) => ({ id, ...carParksIn(file, id) }));
const bays = parks.flatMap((p) => p.bays);
const O = tileBounds("13_9");
const m = (p: LL): LL => [(p[0] - O.w) * KX, (p[1] - O.s) * KY];
/** The corners and sides of a car, a little inside its edge, because places are rounded. */
const edgeOf = ({ c, heading }: Pick<Bay, "c" | "heading">): LL[] => {
  const a = (heading * Math.PI) / 180;
  const [x, y] = m(c);
  return [-1, 0, 1].flatMap((f) =>
    [-1, 1].map((s): LL => {
      const [along, across] = [f * (HALF_CAR[0] - 0.15), s * (HALF_CAR[1] - 0.15)];
      return [
        x + Math.sin(a) * along + Math.cos(a) * across,
        y + Math.cos(a) * along - Math.sin(a) * across,
      ];
    }),
  );
};
const ringOf = (b: Bay) => [0, 1, 5, 4].map((i) => edgeOf(b)[i] as LL);

describe("car parks", () => {
  it("have bays on most of the map, in both cities", () => {
    expect(bays.length).toBeGreaterThan(20000);
    const other = JSON.parse(
      readFileSync(
        `public/${CITIES.find((c) => c.id === "bratislava")?.data}/carparks.json`,
        "utf8",
      ),
    ) as CarParkFile;
    const count = Object.values(other).flatMap((t) => t.rows.map((r) => r[3]));
    expect(count.reduce((a, b) => a + b, 0)).toBeGreaterThan(20000);
  });

  it("have cars that touch neither each other nor the cars parked elsewhere", () => {
    const near = new Squares<Bay>(20);
    for (const b of bays) near.add(b, [m(b.c)], 7);
    const bad = bays.filter((b) =>
      near
        .at(m(b.c))
        .some(
          (o) =>
            o !== b &&
            Math.hypot(m(o.c)[0] - m(b.c)[0], m(o.c)[1] - m(b.c)[1]) < 6.2 &&
            edgeOf(b).some((p) => isInside(p, ringOf(o))),
        ),
    );
    expect(bad).toEqual([]);
    for (const p of PARKED)
      for (const b of near.at(m(p.c)))
        expect(edgeOf(b).some((q) => Math.hypot(q[0] - m(p.c)[0], q[1] - m(p.c)[1]) < 1.5)).toBe(
          false,
        );
  }, 30000);

  it("have cars clear of moving traffic", () => {
    const graph = buildGraph(networkFrom(read<RawNetwork>("network.json")));
    // Traffic's own roads differ from the drawn ones by a few centimetres.
    const shift = m(graph.origin);
    const bad = bays.filter((b, i) => {
      if (i % 5) return false; // a fifth of them, to be quick
      const mid = m(b.c);
      const local: LL = [mid[0] - shift[0], mid[1] - shift[1]];
      return [...roadsNear(graph, local, 12)].some(([from, e]) =>
        edgeOf(b).some(
          (p) =>
            distToSegment(
              [p[0] - shift[0], p[1] - shift[1]],
              graph.pos[from] as LL,
              graph.pos[e.to] as LL,
            ) <
            (ROAD_CLEAR_M[e.cls] as number) - 0.15,
        ),
      );
    });
    expect(bad).toEqual([]);
  });

  it("have cars clear of buildings", () => {
    const old = read<{ plots: TileData["plots"] }>("brentwood.json").plots;
    const walls = new Squares<LL[]>(20);
    const wanted = ids.slice(0, 120);
    for (const { k, g } of [
      ...old,
      ...wanted.flatMap((id) => read<TileData>(`tiles/${id}.json`).plots),
    ])
      if (k !== "park") walls.add(g.map(m), g.map(m), 0);
    const bad = parks
      .flatMap((p) => p.bays)
      .filter((b) => walls.at(m(b.c)).some((g) => edgeOf(b).some((q) => isInside(q, g))));
    expect(bad).toEqual([]);
  });

  it("fill up by day and empty at night", () => {
    const taken = (hour: number) => bays.filter((b) => b.order < parkedShare(hour)).length;
    expect(taken(12)).toBeGreaterThan(bays.length * 0.8);
    expect(taken(2)).toBeLessThan(bays.length * 0.2);
    expect(taken(2)).toBeGreaterThan(0);
  });
});

describe("planCarParks", () => {
  const at = (x: number, y: number): LL => [O.w + x / KX, O.s + y / KY];
  const field = [at(0, 0), at(60, 0), at(60, 17), at(0, 17)];
  const ground: LampGround = {
    roads: [],
    plots: [],
    water: [],
    rail: [],
    solid: [],
    posts: [],
    real: [],
  };

  it("lines cars up on both sides of a lane", () => {
    const rows = planCarParks(
      [field],
      { ...ground, roads: [{ cls: 2, line: [at(0, 8.5), at(60, 8.5)] }] },
      [],
      [],
    );
    expect(rows[0]).toHaveLength(2);
    expect(rows[0]?.reduce((n, r) => n + r.count, 0)).toBeGreaterThan(38);
  });

  it("makes its own rows where the map has no lane, and leaves room round a lamp", () => {
    const lamp = at(30, 3);
    const plan = (lamps: LL[]) => planCarParks([field], ground, lamps, [])[0] ?? [];
    const count = plan([lamp]).reduce((n, r) => n + r.count, 0);
    expect(count).toBeGreaterThan(38);
    const file = {
      "13_9": {
        areas: [],
        rows: plan([lamp]).map((r): [number, number, number, number] => [
          (r.c[0] - O.w) * 1e6,
          (r.c[1] - O.s) * 1e6,
          r.heading,
          r.count,
        ]),
      },
    };
    const cars = carParksIn(file, "13_9").bays;
    expect(cars).toHaveLength(count);
    expect(cars.some((b) => isInside(m(lamp), ringOf(b)))).toBe(false);
  });
});
