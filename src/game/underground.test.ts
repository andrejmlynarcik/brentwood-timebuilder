import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { KX, KY, type LL } from "./traffic";
import {
  S7,
  carPoses,
  createRailway,
  parkTrains,
  setTrainLand,
  setTrains,
  stepRailway,
  undergroundTrains,
  type RailwayData,
} from "./trains";

const NOON = 12;
const load = (folder: string) =>
  JSON.parse(readFileSync(`public/data/${folder}underground.json`, "utf8")) as RailwayData[];
type Named = RailwayData & { name: string };
const LINES = [...load(""), ...load("london/")] as Named[];
const line = (name: string) => LINES.find((l) => l.name === name)!;
const apart = (a: LL, b: LL) => Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY);

describe("London Underground", () => {
  it("runs seven-car S7 trains, 116 m long", () => {
    expect(S7.cars).toHaveLength(7);
    expect(S7.len).toBeCloseTo(115.69, 2);
  });

  it("goes to Upminster, and along every open-air line in London", () => {
    expect(LINES.map((l) => l.name)).toEqual([
      "District",
      "Hammersmith & City and Circle",
      "District, Wimbledon branch",
      "District",
      "Piccadilly",
      "District and Hammersmith & City",
      "Metropolitan",
      "Jubilee",
      "Central, White City",
      "Central, Leyton",
      "Bakerloo",
    ]);
  });

  it.each(LINES)("$name: calls at its stations in order, both ways", (data) => {
    for (const l of createRailway(data, S7).lines) {
      const at = l.stops.map((s) => s.at);
      expect(at).toEqual([...at].sort((a, b) => a - b));
      expect(at[0]).toBeGreaterThan(0);
      expect(at.at(-1)).toBeLessThan(l.total);
    }
  });

  it.each(LINES)("$name: keeps its trains apart, and all of them moving", (data) => {
    const rail = createRailway(data, S7);
    setTrains(rail, undergroundTrains(rail), NOON);
    expect(rail.trains.some((t) => t.out)).toBe(true);
    const gone = rail.trains.map(() => 0);
    for (let i = 0; i < 18000; i++) {
      const before = rail.trains.map((t) => t.s);
      stepRailway(rail, 0.1, NOON);
      rail.trains.forEach((t, k) => (gone[k]! += Math.abs(t.s - before[k]!)));
      for (const n of [0, 1]) {
        const at = rail.trains
          .filter((t) => t.out && t.line === n)
          .map((t) => t.s)
          .sort((a, b) => a - b);
        for (let k = 1; k < at.length; k++) expect(at[k]! - at[k - 1]!).toBeGreaterThan(S7.len);
      }
    }
    for (const g of gone) expect(g).toBeGreaterThan(3000); // in half an hour
  });

  it.each(LINES.filter((l) => l.turns))("$name: turns round on the spot at its end", (data) => {
    const rail = createRailway(data, S7);
    setTrains(rail, 1, NOON);
    const tr = rail.trains[0]!;
    let before = carPoses(rail, tr);
    for (let i = 0; i < 20000 && tr.line === 0; i++) {
      before = carPoses(rail, tr);
      stepRailway(rail, 0.1, NOON);
    }
    const after = carPoses(rail, tr).reverse();
    expect(before).toHaveLength(7);
    expect(after).toHaveLength(7);
    after.forEach((c, i) => expect(apart(c.c, before[i]!.c)).toBeLessThan(0.5));
  });

  it("lets one train at a time into Upminster, also when only the land round it is open", () => {
    const data = LINES[0]!;
    const [x] = data.stations.at(-1)!.down[0]!;
    const rail = createRailway(data, S7);
    setTrainLand(rail, (c) => c[0] > x - 0.02);
    setTrains(rail, 6, NOON);
    const [down, up] = rail.lines;
    for (let i = 0; i < 18000; i++) {
      stepRailway(rail, 0.1, NOON);
      const inside = rail.trains.filter(
        (t) => t.out && (t.line ? t.s - S7.len < up!.shared[1] : t.s > down!.shared[0]),
      );
      expect(inside.length).toBeLessThan(2);
    }
  });

  it("does not turn round where a line leaves the map", () => {
    const rail = createRailway(line("Jubilee"), S7);
    setTrains(rail, 1, NOON);
    const tr = rail.trains[0]!;
    while (tr.out) {
      expect(tr.line).toBe(0);
      stepRailway(rail, 0.1, NOON);
    }
    expect(tr.s).toBeGreaterThan(rail.lines[0]!.total);
  });

  it("shows no car in a tunnel", () => {
    const rail = createRailway(line("District, Wimbledon branch"), S7);
    const [from, to] = rail.lines[0]!.tunnels[0]!;
    expect(to - from).toBeGreaterThan(150);
    setTrains(rail, 1, NOON);
    const tr = rail.trains[0]!;
    const count = (s: number) => carPoses(rail, { ...tr, out: true, s }).length;
    expect(count(from - 1)).toBe(7);
    expect(count(from + S7.len / 2)).toBeLessThan(5);
    expect(count(to - 1)).toBe(0);
  });

  it("stands at the platforms when nothing may move, and keeps off land that is closed", () => {
    const rail = createRailway(line("Jubilee"), S7);
    setTrains(rail, 4, NOON);
    parkTrains(rail);
    expect(rail.trains.every((t) => t.out && t.v === 0)).toBe(true);
    setTrainLand(rail, () => false);
    expect(rail.trains.every((t) => !t.out)).toBe(true);
    for (let i = 0; i < 2000; i++) stepRailway(rail, 0.5, NOON);
    expect(rail.trains.every((t) => !t.out)).toBe(true);
  });
});
