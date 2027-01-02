// Checks that people keep to the pavements and cross only at zebras: on a made-up crossroads, and
// in the real streets in the middle of every city.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import {
  ROAD_M,
  buildPavements,
  pavementAt,
  zebrasOf,
  type Pavements,
  type Street,
  type Zebra,
} from "./pavements";
import { createCrowd, gatherCrowd, moveCrowd, stepPeople, waitingAt, walkerPoses } from "./people";
import { KX, KY, buildGraph, networkFrom, type LL } from "./traffic";

const at = (x: number, y: number): LL => [x / KX, y / KY];
const cross: Street[] = [
  { cls: 0, line: [at(-200, 0), at(0, 0), at(200, 0)] },
  { cls: 1, line: [at(0, -200), at(0, 0), at(0, 200)] },
];
const zebra: Zebra = { site: 5, at: at(60, 0), ux: 1, uy: 0, cls: 0 };

/** How far over the kerb a place is, on the road where that is most. */
function over(g: Pavements, p: LL): number {
  let most = -Infinity;
  for (const { a, b, cls } of g.roads) {
    const [dx, dy] = [b[0] - a[0], b[1] - a[1]];
    const f = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy);
    const k = Math.min(1, Math.max(0, f));
    const d = Math.hypot(a[0] + dx * k - p[0], a[1] + dy * k - p[1]);
    most = Math.max(most, (ROAD_M[cls] ?? 0) - d);
  }
  return most;
}
const KERB = 0.45; // cutting a corner, a foot may come over the kerb

/** Lets a crowd walk, and returns how often someone was on a road away from and on a zebra. */
function walk(g: Pavements, centre: LL, reach: number, seconds: number, open = () => true) {
  const crowd = createCrowd(7);
  gatherCrowd(g, crowd, centre, reach, () => true);
  const count = { people: crowd.people.length, astray: 0, crossing: 0 };
  for (let t = 0; t < seconds; t++) {
    stepPeople(g, crowd.people, 1, open);
    walkerPoses(g, crowd.people).forEach(({ m }, i) => {
      const w = crowd.people[i]!;
      const onZebra = g.adj[w.from]!.find((e) => e.to === w.to)?.site !== undefined;
      if (onZebra) count.crossing++;
      else if (over(g, m) > KERB) count.astray++;
    });
  }
  return count;
}

describe("pavements", () => {
  const g = buildPavements(cross, [zebra], [0, 0]);

  it("keep everyone off the road, except on the zebra", () => {
    const seen = walk(g, [0, 0], 150, 300);
    expect(seen.people).toBeGreaterThan(40);
    expect(seen.astray).toBe(0);
    expect(seen.crossing).toBeGreaterThan(0);
  });

  it("have no way over a road without a zebra", () => {
    const none = buildPavements(cross, [], [0, 0]);
    const from = none.pos.findIndex(([x, y]) => x > 20 && y > 0);
    const seen = new Set([from]);
    for (const i of seen) for (const e of none.adj[i]!) seen.add(e.to);
    for (const i of seen) expect(Math.min(none.pos[i]![0], none.pos[i]![1])).toBeGreaterThan(0);
  });

  it("lead round the corner of two streets", () => {
    const near = (x: number, y: number) =>
      g.pos.findIndex((p) => Math.hypot(p[0] - x, p[1] - y) < 4);
    const seen = new Set([near(200, 3)]);
    for (const i of seen) for (const e of g.adj[i]!) seen.add(e.to);
    expect(seen.has(near(2, 200))).toBe(true);
  });

  it("hold people at the zebra until the cars have stopped", () => {
    const seen = walk(g, [0, 0], 150, 300, () => false);
    expect(seen.astray).toBe(0);
    expect(seen.crossing).toBe(0);
  });

  it("stop at a building that stands across them", () => {
    const wall = [at(100, 2), at(110, 2), at(110, 20), at(100, 20)];
    const built = buildPavements(cross, [zebra], [0, 0], [wall]);
    const into = ([x, y]: LL) => x > 99.9 && x < 110.1 && y > 1.9 && y < 20.1;
    const middles = built.adj.flatMap((edges, i) =>
      edges.flatMap((e) =>
        [0, 0.25, 0.5, 0.75].map((f): LL => {
          const [a, b] = [built.pos[i]!, built.pos[e.to]!];
          return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
        }),
      ),
    );
    expect(middles.length).toBeGreaterThan(20);
    expect(middles.some(into)).toBe(false);
  });

  it("keep people where they are when they are made again", () => {
    const crowd = createCrowd(7);
    gatherCrowd(g, crowd, [0, 0], 150, () => true);
    const before = walkerPoses(g, crowd.people).map((p) => p.m);
    const more = buildPavements(
      [{ cls: 2, line: [at(90, 50), at(150, 50)] }, ...cross],
      [zebra],
      [0, 0],
    );
    moveCrowd(g, more, crowd);
    expect(walkerPoses(more, crowd.people).map((p) => p.m)).toEqual(before);
  });

  it("have people waiting at a stop who face the road", () => {
    const people = waitingAt(g, [100, 5]);
    expect(people.length).toBeGreaterThan(0);
    for (const p of people) {
      expect(over(g, p.m)).toBeLessThan(0);
      expect(p.uy).toBeCloseTo(-1);
    }
    expect(waitingAt(g, [100, 50])).toEqual([]);
    expect(pavementAt(g, [100, 50], 9)).toBeNull();
  });
});

describe("pavements of the real streets", () => {
  const read = (f: string) => JSON.parse(readFileSync(`public/data/${f}`, "utf8"));
  const places: [string, LL, string[]][] = [
    ["", [0.3043, 51.6203], []],
    ["bratislava/", [17.107, 48.144], ["7_14", "8_13", "8_14", "8_15", "9_13", "9_14", "9_15"]],
    ["london/", [-0.1415, 51.5154], ["10_10", "11_9", "11_10", "11_11", "12_9", "12_10", "12_11"]],
  ];
  it.each(places)(
    "keep everyone off the road in %s",
    (folder, [lon, lat], tiles) => {
      const roads: [number, LL[], string?][] = tiles.length
        ? tiles.flatMap((t) => read(`${folder}tiles/${t}.json`).roads)
        : read("brentwood.json").roads;
      const near = ([x, y]: LL) => Math.hypot((x - lon) * KX, (y - lat) * KY) < 480;
      const streets = roads.flatMap(([cls, line]) =>
        cls < 3
          ? line.slice(1).flatMap((b, i) => (near(b) ? [{ cls, line: [line[i]!, b] }] : []))
          : [],
      );
      const zebras = zebrasOf(buildGraph(networkFrom(read(`${folder}network.json`))));
      const g = buildPavements(
        streets,
        zebras.filter((z) => near(z.at)),
        [lon, lat],
      );
      const seen = walk(g, [0, 0], 350, 40);
      expect(seen.people).toBeGreaterThan(150);
      expect(seen.astray).toBe(0);
      expect(g.adj.flat().some((e) => e.site !== undefined)).toBe(true);
    },
    30_000,
  );
});
