// Checks that the cars for sale stand clear of the buildings, the driving lanes and each other.
import { existsSync, readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { DEALER_PLOTS } from "./dealers";
import { FORECOURTS, carsForSale } from "./forecourts";
import { tileBounds, tileIdAt, tilesIn } from "./grid";
import { distToSegment, isInside } from "./lampPlanner";
import type { TileData } from "./tileLoader";
import { KX, KY, buildGraph, networkFrom, roadsNear, type LL, type RawNetwork } from "./traffic";

const read = (file: string) => JSON.parse(readFileSync(`public/data/${file}`, "utf8"));
const graph = buildGraph(networkFrom(read("network.json") as RawNetwork));
const town = (read("brentwood.json") as { plots: TileData["plots"] }).plots;
const REACH = [2.9, 2.4, 1.95]; // how far moving cars reach from the middle of each class of road

/** The corners of a car, 5.8 by 2.2 metres as drawn, in metres from its middle. */
const cornersOf = (heading: number): LL[] => {
  const a = (heading * Math.PI) / 180;
  const turn = (along: number, across: number): LL => [
    Math.sin(a) * along + Math.cos(a) * across,
    Math.cos(a) * along - Math.sin(a) * across,
  ];
  return [turn(-2.9, -1.1), turn(-2.9, 1.1), turn(2.9, 1.1), turn(2.9, -1.1)];
};

it("only dealerships have cars for sale, and only while they stand", () => {
  for (const f of FORECOURTS) expect(DEALER_PLOTS.includes(f.plot)).toBe(true);
  expect(carsForSale(() => false)).toEqual([]);
  const first = FORECOURTS[0];
  expect(carsForSale((id) => id === first?.plot)).toHaveLength(first?.cars.length ?? -1);
});

it.each(FORECOURTS)("the cars outside plot $plot are in nobody's way", ({ plot, c, heading }) => {
  // A dealership at the edge of the map has no tile on its far side.
  const near = tilesIn(tileBounds(tileIdAt(c) as string), 1).filter((t) =>
    existsSync(`public/data/tiles/${t}.json`),
  );
  const plots = [...town, ...near.flatMap((t) => (read(`tiles/${t}.json`) as TileData).plots)]
    .filter((p) => p.k !== "park")
    .filter((p) => Math.abs(p.c[0] - c[0]) * KX < 400 && Math.abs(p.c[1] - c[1]) * KY < 400);
  const corners = cornersOf(heading);
  const cars = carsForSale((id) => id === plot);
  for (const car of cars) {
    const metres = (p: LL): LL => [(p[0] - car.c[0]) * KX, (p[1] - car.c[1]) * KY];
    for (const { g } of plots) {
      const ring = g.map(metres);
      for (const p of corners) expect(isInside(p, ring)).toBe(false);
    }
    const mid: LL = [(car.c[0] - graph.origin[0]) * KX, (car.c[1] - graph.origin[1]) * KY];
    const local = (i: number): LL => {
      const p = graph.pos[i] as LL;
      return [p[0] - mid[0], p[1] - mid[1]];
    };
    for (const [from, e] of roadsNear(graph, mid, 40))
      for (const p of corners)
        expect(distToSegment(p, local(from), local(e.to))).toBeGreaterThan(REACH[e.cls] as number);
    for (const other of cars) {
      if (other === car) continue;
      const [ox, oy] = metres(other.c);
      const ring = corners.map(([x, y]): LL => [x + ox, y + oy]);
      for (const p of corners) expect(isInside(p, ring)).toBe(false);
    }
  }
});
