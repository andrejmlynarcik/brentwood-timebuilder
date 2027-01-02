import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { tileIdAt } from "./grid";
import { KX, KY, type LL } from "./traffic";
import {
  CLASS_345,
  TOP_SPEED,
  carPoses,
  createRailway,
  inService,
  parkTrains,
  setTrainLand,
  setTrains,
  stepRailway,
  type Railway,
  type RailwayData,
} from "./trains";

const TRAIN_LEN = CLASS_345.len;

const data = JSON.parse(readFileSync("public/data/network.json", "utf8")).railway as RailwayData;
const STEP = 0.1;
const NOON = 12;
const railway = (trains: number, hour = NOON) => {
  const rail = createRailway(data);
  setTrains(rail, trains, hour);
  return rail;
};

/** Shortest distance in metres from a point to the outline of a platform. */
function gapTo(g: LL[], p: LL): number {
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
const place = (rail: Railway, k = 0) => carPoses(rail, rail.trains[k]!)[0]?.c;

describe("Elizabeth line", () => {
  it("is nine cars and about 205 m long", () => {
    expect(TRAIN_LEN).toBeCloseTo(204.73, 2);
  });

  it("calls at every station from Romford to Shenfield, and back", () => {
    expect(createRailway(data).lines.map((l) => l.stops.map((s) => s.name))).toEqual([
      ["Romford", "Gidea Park", "Harold Wood", "Brentwood", "Shenfield"],
      ["Shenfield", "Brentwood", "Harold Wood", "Gidea Park", "Romford"],
    ]);
  });

  it("stands alongside every platform without touching it", () => {
    const rail = railway(5);
    parkTrains(rail);
    const seen = new Set<string>();
    for (const tr of rail.trains) {
      const cars = carPoses(rail, tr);
      expect(cars).toHaveLength(9);
      const way = tr.line ? "up" : "down";
      const name = rail.lines[tr.line]!.stops[tr.next]!.name;
      seen.add(`${name} ${way}`);
      const platform = data.stations.find((s) => s.name === name)![way];
      for (const c of cars) {
        expect(Math.sign(c.ux)).toBe(tr.line ? -1 : 1);
        // A car is 1.39 m either side, and on the curve its middle leans in a few centimetres.
        // The platforms at Harold Wood are a little shorter than the train.
        const gap = gapTo(platform, c.c);
        expect(gap, `${name} ${way}`).toBeGreaterThan(1.25);
        if (name === "Brentwood") expect(gap).toBeLessThan(4.3);
      }
    }
    expect(seen.size).toBe(5);
  });

  it("leaves room for two trains to pass, except where they share the platform track", () => {
    const [down, up] = createRailway(data).lines;
    down!.pts.forEach((p, i) => {
      if (down!.cum[i]! > down!.shared[0] - 150) return;
      const near = Math.min(...up!.pts.map((q) => Math.hypot(p[0] - q[0], p[1] - q[1])));
      // A car is 2.78 m wide. The platforms at Brentwood are mapped 5.7 m apart, which leaves
      // the two tracks between them about 10 cm short for some 60 m.
      expect(near).toBeGreaterThan(2.65);
    });
  });

  it("brakes to a stop, waits, and speeds up again without jumping", () => {
    const rail = railway(1);
    const tr = rail.trains[0]!;
    let v = tr.v;
    let hardest = 0;
    let stood = 0;
    for (let i = 0; i < 1100; i++) {
      stepRailway(rail, STEP, NOON);
      if (tr.v > 0.5 && v > 0.5) hardest = Math.max(hardest, Math.abs(tr.v - v) / STEP);
      v = tr.v;
      if (tr.wait > 0) stood += STEP;
    }
    expect(stood).toBeGreaterThan(19);
    expect(hardest).toBeLessThan(1.6);
    expect(v).toBe(TOP_SPEED);
  });

  it("turns round at Shenfield on the spot", () => {
    const rail = railway(1);
    const tr = rail.trains[0]!;
    let before = carPoses(rail, tr).map((c) => c.c);
    while (tr.line === 0) {
      before = carPoses(rail, tr).map((c) => c.c);
      stepRailway(rail, STEP, NOON);
    }
    const after = carPoses(rail, tr).map((c) => c.c);
    expect(after).toHaveLength(9);
    // The first car is now the last.
    after.reverse().forEach((c, i) => {
      const b = before[i]!;
      expect(Math.hypot((c[0] - b[0]) * KX, (c[1] - b[1]) * KY)).toBeLessThan(0.5);
    });
  });

  it("keeps four trains apart, all day", () => {
    const rail = railway(4);
    const [down, up] = rail.lines;
    let turns = 0;
    const line = rail.trains.map((t) => t.line);
    for (let i = 0; i < 40000; i++) {
      stepRailway(rail, STEP, NOON);
      rail.trains.forEach((t, k) => {
        if (line[k] === 0 && t.line === 1) turns++;
        line[k] = t.line;
      });
      for (const n of [0, 1]) {
        const at = rail.trains
          .filter((tr) => tr.out && tr.line === n)
          .map((tr) => tr.s)
          .sort((a, b) => a - b);
        for (let k = 1; k < at.length; k++) expect(at[k]! - at[k - 1]!).toBeGreaterThan(TRAIN_LEN);
      }
      const beyondPoints = rail.trains.filter(
        (t) => t.out && (t.line ? t.s - TRAIN_LEN < up!.shared[1] : t.s > down!.shared[0]),
      );
      expect(beyondPoints.length).toBeLessThan(2);
    }
    // An hour and a bit: each train goes round about every 25 minutes.
    expect(turns).toBeGreaterThan(8);
  });

  it("skips the land the player has not opened", () => {
    const rail = createRailway(data);
    const open = new Set(["13_8"]); // Brentwood station
    setTrainLand(rail, (c) => open.has(tileIdAt(c) ?? ""));
    setTrains(rail, 1, NOON);
    let shown = 0;
    let calls = 0;
    let waiting = false;
    for (let i = 0; i < 12000; i++) {
      stepRailway(rail, STEP, NOON);
      const tr = rail.trains[0]!;
      if (carPoses(rail, tr).some((c) => open.has(tileIdAt(c.c) ?? ""))) shown++;
      if (tr.wait > 0 && !waiting) calls++;
      waiting = tr.wait > 0;
    }
    expect(shown / 12000).toBeGreaterThan(0.5);
    expect(calls).toBeGreaterThan(8); // in twenty minutes

    // More land: a train that is on the tracks stays where it is.
    while (!rail.trains[0]!.out) stepRailway(rail, STEP, NOON);
    const at = place(rail);
    for (const t of ["17_11", "16_10", "4_3"]) open.add(t);
    setTrainLand(rail, (c) => open.has(tileIdAt(c) ?? ""));
    expect(place(rail)).toEqual(at);
    const names = new Set<string>();
    for (let i = 0; i < 12000; i++) {
      stepRailway(rail, STEP, NOON);
      const tr = rail.trains[0]!;
      if (tr.wait > 0) names.add(rail.lines[tr.line]!.stops[tr.next - 1]?.name ?? "");
    }
    expect(names).toEqual(new Set(["Harold Wood", "Brentwood", "Shenfield"]));
  });

  it("stops for the night between the last and first trains", () => {
    expect([0, 1.4, 3, 4.7, 5, 23].map(inService)).toEqual([true, true, false, false, true, true]);
    const rail = railway(2, 3);
    for (let i = 0; i < 1000; i++) stepRailway(rail, STEP, 3);
    expect(rail.trains.some((t) => t.out)).toBe(false);
    for (let i = 0; i < 300; i++) stepRailway(rail, STEP, 5);
    expect(rail.trains.some((t) => t.out)).toBe(true);
  });
});
