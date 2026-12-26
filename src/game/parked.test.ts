// Checks that parked cars stand clear of the driving lanes, the buildings and the street lamps.
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { tileBounds, tileIdAt, tilesIn } from "./grid";
import { distToSegment, isInside } from "./lampPlanner";
import { lampsIn, type PackedLamps } from "./lamps";
import { PARKED } from "./parked";
import type { TileData } from "./tileLoader";
import { KX, KY, buildGraph, networkFrom, roadsNear, type LL, type RawNetwork } from "./traffic";

const read = (file: string) => JSON.parse(readFileSync(`public/data/${file}`, "utf8"));
const lamps = read("lamps.json") as PackedLamps;
const graph = buildGraph(networkFrom(read("network.json") as RawNetwork));
// How far moving cars reach from the middle of each class of road, at their drawn size.
const REACH = [2.9, 2.4, 1.95];

/** Points round the edge of a parked car, 5.8 by 2.2 metres as drawn, in metres from its middle. */
const edgeOf = (heading: number) => {
  const a = (heading * Math.PI) / 180;
  return [-2.9, -1.45, 0, 1.45, 2.9].flatMap((along) =>
    [-1.1, 1.1].map((across): LL => [
      Math.sin(a) * along + Math.cos(a) * across,
      Math.cos(a) * along - Math.sin(a) * across,
    ]),
  );
};

it.each(PARKED)("a parked $model is in nobody's way", ({ c, heading }) => {
  const metres = (p: LL): LL => [(p[0] - c[0]) * KX, (p[1] - c[1]) * KY];
  const edge = edgeOf(heading);
  const mid: LL = [(c[0] - graph.origin[0]) * KX, (c[1] - graph.origin[1]) * KY];
  const local = (i: number): LL => {
    const p = graph.pos[i] as LL;
    return [p[0] - mid[0], p[1] - mid[1]];
  };
  const id = tileIdAt(c);
  expect(id).not.toBeNull();
  let roads = 0;
  for (const [from, e] of roadsNear(graph, mid, 40)) {
    roads++;
    if (e.busOnly) continue; // the stretch it stands on is closed to cars
    for (const p of edge)
      expect(distToSegment(p, local(from), local(e.to))).toBeGreaterThan(REACH[e.cls] as number);
  }
  expect(roads).toBeGreaterThan(0);
  const town = (read("brentwood.json") as { plots: TileData["plots"] }).plots;
  const near = tilesIn(tileBounds(id as string), 1);
  for (const { k, g } of [
    ...town,
    ...near.flatMap((t) => (read(`tiles/${t}.json`) as TileData).plots),
  ])
    if (k !== "park") for (const p of edge) expect(isInside(p, g.map(metres))).toBe(false);
  for (const lamp of near.flatMap((t) => lampsIn(lamps, t)))
    expect(Math.hypot(...metres(lamp))).toBeGreaterThan(3.5);
});

it("parked cars do not touch each other", () => {
  const corners = [0, 1, 9, 8]; // of the points from edgeOf, in order round the car
  for (const a of PARKED)
    for (const b of PARKED) {
      if (a === b) continue;
      const box = edgeOf(b.heading);
      const ring = corners.map((k) => box[k] as LL);
      const off: LL = [(a.c[0] - b.c[0]) * KX, (a.c[1] - b.c[1]) * KY];
      for (const [x, y] of edgeOf(a.heading))
        expect(isInside([x + off[0], y + off[1]], ring)).toBe(false);
    }
});
