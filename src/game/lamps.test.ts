// Checks where street lamps are put, on a made-up street and in the shipped file.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import type { Raw } from "./data";
import { tileIdAt } from "./grid";
import {
  LAMP_GAP_M,
  distToSegment,
  isInside,
  joinRoads,
  planLamps,
  type LampGround,
} from "./lampPlanner";
import { lampsIn, packLamps, type PackedLamps } from "./lamps";
import type { TileData } from "./tileLoader";
import { KX, KY, type LL } from "./traffic";

const at = (x: number, y: number): LL => [0.3 + x / KX, 51.62 + y / KY];
const metres = (p: LL): LL => [(p[0] - 0.3) * KX, (p[1] - 51.62) * KY];
const block = (x0: number, y0: number, x1: number, y1: number): LL[] => [
  at(x0, y0),
  at(x1, y0),
  at(x1, y1),
  at(x0, y1),
];
const empty: LampGround = {
  roads: [],
  plots: [],
  water: [],
  rail: [],
  solid: [],
  posts: [],
  real: [],
};
/** A residential street 400 m long, in two pieces, with houses along it. */
const street = [
  { cls: 1, line: [at(0, 0), at(200, 0)] },
  { cls: 1, line: [at(400, 0), at(200, 0)] },
];
const houses = Array.from({ length: 20 }, (_, i) => ({
  k: "home" as const,
  a: 80,
  g: block(i * 20 + 4, 10, i * 20 + 14, 18),
}));
const plan = (more: Partial<LampGround>) =>
  planLamps({ ...empty, roads: street, plots: houses, ...more }).map(metres);
const bySpot = (a: LL, b: LL) => a[0] - b[0];

describe("placing street lamps", () => {
  it("spaces them evenly on alternate sides, also where two pieces of a street meet", () => {
    const lamps = plan({}).sort(bySpot);
    expect(lamps.length).toBe(11);
    lamps.slice(1).forEach((p, i) => {
      const before = lamps[i] as LL;
      expect(Math.abs(p[0] - before[0] - (LAMP_GAP_M.town[1] ?? 0))).toBeLessThan(3);
      expect(Math.sign(p[1])).toBe(-Math.sign(before[1]));
    });
  });

  it("puts far fewer along a country road", () => {
    const n = plan({ plots: [] }).length;
    expect(n).toBeGreaterThan(1);
    expect(n).toBeLessThan(5);
  });

  it("uses the other side of a street beside a park, and leaves the road through a park dark", () => {
    const park = (g: LL[]) => ({ k: "park" as const, a: 9000, n: "King George's", g });
    const beside = plan({ plots: [...houses, park(block(-10, -80, 410, -3))] });
    expect(beside.length).toBeGreaterThan(8);
    expect(beside.every((p) => p[1] > 0)).toBe(true);
    expect(plan({ plots: [...houses, park(block(-10, -80, 410, 80))] })).toEqual([]);
  });

  it("keeps out of buildings, water, other roads, railways and bus stops", () => {
    const shop = block(100, -30, 180, -3);
    const pond = block(200, 3, 260, 30);
    const lamps = plan({
      roads: [...street, { cls: 0, line: [at(300, -50), at(300, 50)] }],
      plots: [...houses, { k: "shop", a: 2000, g: shop }],
      water: [pond],
      rail: [[at(350, -50), at(350, 50)]],
      posts: [at(17, 3.7)],
    });
    for (const p of lamps) {
      expect(isInside(p, shop.map(metres)) || isInside(p, pond.map(metres))).toBe(false);
      expect(distToSegment(p, [300, -50], [300, 50])).toBeGreaterThan(3.5);
      expect(distToSegment(p, [350, -50], [350, 50])).toBeGreaterThan(3.5);
      expect(Math.hypot(p[0] - 17, p[1] - 3.7)).toBeGreaterThan(2.4);
    }
  });

  it("keeps a recorded lamp, but not one inside a building", () => {
    const real = [at(50, 5), at(9, 14)];
    const lamps = plan({ real });
    const has = (q: LL) => lamps.some((p) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.01);
    expect([has([50, 5]), has([9, 14])]).toEqual([true, false]);
  });

  it("joins the pieces of a street but not a side street", () => {
    const m = (line: LL[], name: string) => ({ cls: 1, line, name });
    const joined = joinRoads([
      m([[0, 0], [50, 0]], "A"), // prettier-ignore
      m([[90, 0], [50, 0]], "A"), // prettier-ignore
      m([[50, 0], [50, 40]], "B"), // prettier-ignore
    ]);
    expect(joined.map((r) => r.line.length).sort()).toEqual([2, 3]);
  });
});

describe("the shipped lamps", () => {
  const read = <T>(f: string) => JSON.parse(readFileSync(`public/data/${f}`, "utf8")) as T;
  const packed = read<PackedLamps>("lamps.json");
  const base = read<Raw>("brentwood.json");

  it("survive packing, each under its own tile", () => {
    for (const id of ["13_9", "-1_-8", "2_6"]) {
      const lamps = lampsIn(packed, id);
      expect(lamps.length).toBeGreaterThan(50);
      expect(lamps.every((c) => tileIdAt(c) === id)).toBe(true);
      expect(packLamps(lamps)[id]).toEqual(packed[id]);
    }
  });

  // If this fails after the map or a rule changed, run: bun tools/osm/lamps.ts
  it("stand clear of buildings, parks, water and roads", () => {
    for (const id of ["13_9", "14_9", "13_10", "2_6", "-1_-8", "20_12"]) {
      const tile = read<TileData>(`tiles/${id}.json`);
      const plots = [...base.plots, ...tile.plots];
      const solid = plots.filter((p) => p.k !== "park").map((p) => p.g);
      const parks = plots.filter((p) => p.k === "park" && p.n);
      const named = parks.filter((p) => p.n !== "Farmland" && p.n !== "Meadow").map((p) => p.g);
      const shapes = [...solid, ...named, ...base.water, ...tile.water];
      const roads = [...base.roads, ...tile.roads].filter(([cls]) => cls < 3);
      const bad = lampsIn(packed, id).filter(
        (c) =>
          shapes.some((g) => isInside(c, g)) ||
          roads.some(([cls, line]) =>
            line.some((q, i) => {
              const before = line[i - 1];
              if (!before) return false;
              const d = distToSegment(metres(c), metres(before), metres(q));
              return d < ([3.5, 2.5, 1.5][cls] ?? 0);
            }),
          ),
      );
      expect(bad).toEqual([]);
    }
  });
});
