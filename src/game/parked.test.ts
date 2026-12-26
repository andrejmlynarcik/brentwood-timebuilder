// Checks that parked cars stand clear of the driving lanes, the buildings and the street lamps.
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { tileBounds, tileIdAt, tilesIn } from "./grid";
import { distToSegment, isInside } from "./lampPlanner";
import { lampsIn, type PackedLamps } from "./lamps";
import { PARKED } from "./parked";
import type { TileData } from "./tileLoader";
import { KX, KY, type LL } from "./traffic";

const read = (file: string) => JSON.parse(readFileSync(`public/data/${file}`, "utf8"));
const lamps = read("lamps.json") as PackedLamps;
// How far moving cars reach from the middle of each class of road, at their drawn size.
const REACH = [2.9, 2.4, 1.95];

it.each(PARKED)("a parked $model is in nobody's way", ({ c, heading }) => {
  const id = tileIdAt(c);
  expect(id).not.toBeNull();
  const metres = (p: LL): LL => [(p[0] - c[0]) * KX, (p[1] - c[1]) * KY];
  const a = (heading * Math.PI) / 180;
  // Points round the edge of the car, 5.8 by 2.2 metres as drawn.
  const edge = [-2.9, -1.45, 0, 1.45, 2.9].flatMap((along) =>
    [-1.1, 1.1].map((across): LL => [
      Math.sin(a) * along + Math.cos(a) * across,
      Math.cos(a) * along - Math.sin(a) * across,
    ]),
  );
  for (const tile of tilesIn(tileBounds(id as string))) {
    const { roads, plots } = read(`tiles/${tile}.json`) as TileData;
    for (const [cls, line] of roads) {
      const reach = REACH[cls];
      if (!reach) continue; // paths have no cars
      const l = line.map(metres);
      for (const p of edge)
        for (let i = 1; i < l.length; i++)
          expect(distToSegment(p, l[i - 1] as LL, l[i] as LL)).toBeGreaterThan(reach);
    }
    for (const plot of plots)
      if (plot.k !== "park")
        for (const p of edge) expect(isInside(p, plot.g.map(metres))).toBe(false);
    for (const lamp of lampsIn(lamps, tile))
      expect(Math.hypot(...metres(lamp))).toBeGreaterThan(3.5);
  }
});
