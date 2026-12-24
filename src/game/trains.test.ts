import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { KX, KY, type LL, type StreetData } from "./traffic";
import {
  TOP_SPEED,
  TRAIN_LEN,
  carPoses,
  createRailway,
  inService,
  parkTrains,
  stepRailway,
} from "./trains";

const street = JSON.parse(readFileSync("public/data/brentwood-street.json", "utf8")) as StreetData;
const STEP = 0.1;
const NOON = 12;

/** Shortest distance in metres from a point to the outline of a platform. */
function gapTo(ref: string, p: LL): number {
  const g = street.platforms.find((q) => q.ref === ref)!.g;
  return Math.min(
    ...g.slice(1).map((b, i) => {
      const a = g[i]!;
      const [ax, ay] = [(a[0] - p[0]) * KX, (a[1] - p[1]) * KY];
      const [dx, dy] = [(b[0] - a[0]) * KX, (b[1] - a[1]) * KY];
      const f = Math.min(1, Math.max(0, -(ax * dx + ay * dy) / (dx * dx + dy * dy || 1)));
      return Math.hypot(ax + dx * f, ay + dy * f);
    }),
  );
}

describe("Elizabeth line", () => {
  it("is nine cars and about 205 m long", () => {
    expect(TRAIN_LEN).toBeCloseTo(204.73, 2);
  });

  it("stands alongside platform 4 for Shenfield and platform 3 for London", () => {
    const rail = createRailway(street, NOON);
    parkTrains(rail);
    expect(rail.lines.map((l) => [l.platform, l.dir])).toEqual([
      ["4", 1],
      ["3", -1],
    ]);
    rail.trains.forEach((tr, i) => {
      const cars = carPoses(rail, tr);
      expect(cars).toHaveLength(9);
      // Heading east or west and beside the platform: a car is 1.39 m either side, and on the
      // curve its middle leans in a few centimetres.
      for (const c of cars) {
        expect(Math.sign(c.ux)).toBe(rail.lines[i]!.dir);
        const gap = gapTo(rail.lines[i]!.platform, c.c);
        expect(gap).toBeGreaterThan(1.35);
        expect(gap).toBeLessThan(4);
      }
    });
  });

  it("leaves room for two trains to pass anywhere on the line", () => {
    const [down, up] = createRailway(street, NOON).lines;
    // Tightest between platforms 3 and 4, where the mapped platforms are only 5.7 m apart.
    for (const p of down!.pts) {
      const near = Math.min(...up!.pts.map((q) => Math.hypot(p[0] - q[0], p[1] - q[1])));
      expect(near).toBeGreaterThan(2.77);
    }
  });

  it("brakes to a stop, waits, and speeds up again without jumping", () => {
    const rail = createRailway(street, NOON);
    const tr = rail.trains[0]!;
    let v = tr.v;
    let hardest = 0;
    let stood = 0;
    for (let i = 0; i < 1500 && rail.trains.includes(tr); i++) {
      stepRailway(rail, STEP, NOON);
      if (tr.v > 0.5 && v > 0.5) hardest = Math.max(hardest, Math.abs(tr.v - v) / STEP);
      v = tr.v;
      if (tr.wait > 0) stood += STEP;
    }
    expect(tr.called).toBe(true);
    expect(stood).toBeGreaterThan(19);
    expect(hardest).toBeLessThan(1.6);
    expect(v).toBe(TOP_SPEED);
  });

  it("keeps running all day without trains meeting on one track", () => {
    const rail = createRailway(street, NOON);
    const seen = new Set<object>();
    for (let i = 0; i < 12000; i++) {
      stepRailway(rail, STEP, NOON);
      for (const tr of rail.trains) seen.add(tr);
      rail.lines.forEach((_, line) => {
        const at = rail.trains
          .filter((tr) => tr.line === line)
          .map((tr) => tr.s)
          .sort((a, b) => a - b);
        for (let k = 1; k < at.length; k++) expect(at[k]! - at[k - 1]!).toBeGreaterThan(TRAIN_LEN);
      });
    }
    expect(seen.size).toBeGreaterThan(20); // 20 minutes, both ways
  });

  it("stops for the night between the last and first trains", () => {
    expect([0, 1.4, 3, 4.7, 5, 23].map(inService)).toEqual([true, true, false, false, true, true]);
    const rail = createRailway(street, 3);
    for (let i = 0; i < 600; i++) stepRailway(rail, STEP, 3);
    expect(rail.trains).toHaveLength(0);
    stepRailway(rail, STEP, 5);
    expect(rail.trains).toHaveLength(2);
  });
});
