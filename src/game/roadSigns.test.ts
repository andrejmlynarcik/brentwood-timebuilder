// Checks where road signs are put, on made-up streets and in the shipped files.
import { existsSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { tileIdAt } from "./grid";
import type { LampGround } from "./lampPlanner";
import { countryside, planSigns } from "./roadSignPlanner";
import { SIGN_KINDS, packSigns, signsIn, type PackedSigns } from "./roadSigns";
import { KX, KY, buildGraph, type LL, type RoadIn } from "./traffic";

const at = (x: number, y: number): LL => [0.3 + x / KX, 51.62 + y / KY];
const plan = (roads: RoadIn[]) => {
  const ground: LampGround = {
    roads,
    plots: [],
    water: [],
    rail: [],
    solid: [],
    posts: [],
    real: [],
  };
  return planSigns(ground, roads, buildGraph({ roads })).map(({ kind, c, heading }) => ({
    kind,
    x: (c[0] - 0.3) * KX,
    y: (c[1] - 51.62) * KY,
    heading: (Math.round(heading) + 360) % 360,
  }));
};
const mainRoad: RoadIn = { cls: 0, line: [at(-100, 0), at(0, 0), at(100, 0)] };

describe("placing road signs", () => {
  it("stops a side street at a main road, on the left, where it can be read", () => {
    const [sign, ...rest] = plan([mainRoad, { cls: 1, line: [at(0, -80), at(0, 0)] }]);
    expect(rest).toEqual([]);
    expect(sign).toMatchObject({ kind: "stop", heading: 0 });
    expect(sign?.x).toBeLessThan(-2.5);
    expect(sign?.y).toBeLessThan(-3.5);
    expect(sign?.y).toBeGreaterThan(-16);
  });

  it("closes the far end of a one-way street on both sides, and only that end", () => {
    const signs = plan([mainRoad, { cls: 1, oneWay: true, line: [at(0, -80), at(0, 0)] }]);
    const closed = signs.filter((s) => s.kind === "noEntry");
    expect(closed.map((s) => s.heading)).toEqual([180, 180]);
    expect(closed.map((s) => Math.sign(s.x)).sort()).toEqual([-1, 1]);
    expect(closed.every((s) => s.y > -20)).toBe(true);
  });

  it("tells a roundabout from a block of one-way streets", () => {
    const ring = (n: number): LL[] =>
      Array.from({ length: n + 1 }, (_, i) => {
        const a = (-2 * Math.PI * (i % n)) / n; // clockwise, as traffic on the left goes
        return at(20 * Math.cos(a), 20 * Math.sin(a));
      });
    const into = { cls: 1, line: [at(100, 0), at(20, 0)] };
    const kinds = (n: number) =>
      plan([{ cls: 1, oneWay: true, line: ring(n) }, into]).map((s) => s.kind);
    expect(kinds(16)).toEqual(["roundaboutLeft"]);
    expect(kinds(4)).not.toContain("roundaboutLeft");
  });

  it("leaves short gaps between houses at the town's limit", () => {
    const road = [...Array(30).fill(false), ...Array(20).fill(true), ...Array(30).fill(false)];
    expect(countryside(road).some(Boolean)).toBe(false);
    const open = [...Array(30).fill(false), ...Array(100).fill(true)];
    expect(countryside(open).indexOf(true)).toBe(30);
  });
});

describe("the shipped road signs", () => {
  it("survive packing, each under its own tile", () => {
    const packed = JSON.parse(readFileSync("public/data/roadsigns.json", "utf8")) as PackedSigns;
    for (const id of ["13_9", "14_9"]) {
      const signs = signsIn(packed, id);
      expect(signs.length).toBeGreaterThan(5);
      expect(signs.every((s) => tileIdAt(s.c) === id)).toBe(true);
      expect(packSigns(signs)[id]).toEqual(packed[id]);
    }
  });

  it("are there for every city, and every kind has a model", () => {
    for (const city of ["", "bratislava/", "london/"])
      expect(existsSync(`public/data/${city}roadsigns.json`)).toBe(true);
    const file = readFileSync("public/models/roadsigns.glb");
    const gltf = JSON.parse(file.subarray(20, 20 + file.readUInt32LE(12)).toString());
    const names = gltf.nodes.map((n: { name?: string }) => n.name);
    expect(names.sort()).toEqual([...SIGN_KINDS].sort());
  });
});
