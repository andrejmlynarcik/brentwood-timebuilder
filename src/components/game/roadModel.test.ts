// Checks the shapes of the roads on a made-up T-junction, and that the files cut from the pack fit.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { FLYOVER_ORIGIN } from "@/game/flyovers";
import { KX, KY, type LL, type RoadIn } from "@/game/traffic";
import lampPost from "./lampPost.json";
import { ROAD_M } from "@/game/pavements";
import { buildRoads, givingWay, setback } from "./roadModel";

const at = (x: number, y: number): LL => [FLYOVER_ORIGIN[0] + x / KX, FLYOVER_ORIGIN[1] + y / KY];
const main: RoadIn = { cls: 0, line: [at(0, 100), at(50, 100), at(100, 100)] };
const side: RoadIn = { cls: 1, line: [at(50, 100), at(50, 0)] };
const points = (a: number[]) =>
  Array.from({ length: a.length / 3 }, (_, i) => [a[i * 3] ?? 0, a[i * 3 + 1] ?? 0] as LL);

describe("the roads of the pack", () => {
  const drawn = [main, side, { cls: 2, line: [at(20, 100), at(20, 140)] }];

  it("leave the middle of a junction without lines, and give way from the side road only", () => {
    const { lined, stops, pavement, asphalt } = buildRoads(drawn, [main, side], []);
    for (const p of [pavement, asphalt, lined, stops]) {
      expect(p.at.length % 9).toBe(0);
      expect(p.uv.length / 2).toBe(p.at.length / 3);
      expect(p.at.every(Number.isFinite)).toBe(true);
    }
    const lines = points(lined.at);
    expect(lines.some(([x, y]) => Math.abs(x - 50) < 2 && y > 97.5)).toBe(false);
    expect(Math.min(...lines.map((p) => p[0]))).toBeCloseTo(0, 1);
    expect(Math.max(...lines.map((p) => p[0]))).toBeCloseTo(100, 1);
    const across = points(stops.at);
    expect(across.length).toBe(12); // two lines
    expect(across.every(([x, y]) => Math.abs(x - 50) < 2 && y < 97 && y > 94)).toBe(true);
  });

  it("stay as wide as the flat map draws them", () => {
    const ys = points(buildRoads([], [main], []).lined.at).map((p) => p[1]);
    expect(Math.max(...ys) - Math.min(...ys)).toBeCloseTo(2 * (ROAD_M[0] ?? 0), 2);
  });

  it("have no second stop line at traffic lights, and none on a one-way street leading away", () => {
    expect(buildRoads(drawn, [main, side], [[50, 105]]).stops.at).toEqual([]);
    expect(buildRoads(drawn, [main, { ...side, oneWay: true }], []).stops.at).toEqual([]);
  });

  it("keep the biggest and straightest road going", () => {
    const arm = (cls: number, ux: number, uy: number) => ({ cls, ux, uy, leaves: false });
    const arms = [arm(0, 1, 0), arm(1, 0, 1), arm(0, -1, 0), arm(1, 0, -1)];
    expect(givingWay(arms)).toEqual([arms[1], arms[3]]);
    expect(setback(arm(0, 1, 0), arms.slice(2))).toBeGreaterThan(ROAD_M[1] ?? 0);
  });

  it("come with a lamp post that stands on its foot and reaches forward, and both pictures", () => {
    const ys = lampPost.post.filter((_, i) => i % 3 === 1);
    expect(Math.min(...ys)).toBeCloseTo(0, 2);
    expect(Math.max(...ys)).toBeCloseTo(7.8, 1);
    const xs = lampPost.glass.filter((_, i) => i % 3 === 0);
    expect((Math.min(...xs) + Math.max(...xs)) / 2).toBeCloseTo(2.28, 1);
    for (const name of ["road", "asphalt"])
      expect(readFileSync(`public/textures/roads/${name}.webp`).length).toBeGreaterThan(1000);
  });
});
