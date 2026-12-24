import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { aspectAt, cycleOf, headAspect, type SignalSite } from "./signals";
import {
  KX,
  KY,
  VEHICLE_LEN_M,
  createTraffic,
  networkFrom,
  setCarArea,
  stepTraffic,
  type LL,
  type Vehicle,
} from "./traffic";

const site = (kind: SignalSite["kind"], stages: number): SignalSite => ({
  kind,
  stages,
  offset: 0,
  centre: [0, 0],
  ux: 1,
  uy: 0,
  cls: 0,
});

describe("signal timing", () => {
  it("runs the UK order: red, red with amber, green, amber, red", () => {
    const s = site("crossing", 1);
    const seen: string[] = [];
    for (let t = 0; t < cycleOf(s); t += 0.5) {
      const a = aspectAt(s, 0, t);
      if (a !== seen[seen.length - 1]) seen.push(a);
    }
    expect(seen).toEqual(["ready", "green", "amber", "red"]);
  });

  it("never lets crossing roads go together", () => {
    const s = site("junction", 2);
    for (let t = 0; t < cycleOf(s); t += 0.25) {
      const shows = [aspectAt(s, 0, t), aspectAt(s, 1, t)];
      expect(shows).toContain("red");
    }
  });
});

describe("Brentwood's lights", () => {
  const net = networkFrom(JSON.parse(readFileSync("public/data/network.json", "utf8")));
  // Only the old town's lights: the ones that have been checked against the streets.
  const signals: LL[] = JSON.parse(
    readFileSync("public/data/brentwood-street.json", "utf8"),
  ).signals;
  const sim = createTraffic({ ...net, signals }, { cars: 0, buses: true });
  const town = new Set<string>();
  for (let col = 9; col < 18; col++) for (let row = 6; row < 13; row++) town.add(`${col}_${row}`);
  setCarArea(sim, town, 160);
  const lights = sim.graph.signals;
  const siteNear = (lon: number, lat: number) => {
    const m = [(lon - sim.graph.origin[0]) * KX, (lat - sim.graph.origin[1]) * KY] as const;
    const i = lights.sites.findIndex(
      (s) => Math.hypot(s.centre[0] - m[0], s.centre[1] - m[1]) < 25,
    );
    return { site: lights.sites[i], heads: lights.heads.filter((h) => h.site === i) };
  };

  it("have three signalled junctions, and crossings everywhere else", () => {
    expect(lights.sites.filter((s) => s.kind === "junction")).toHaveLength(3);
    expect(lights.sites.filter((s) => s.kind === "crossing")).toHaveLength(12);
  });

  it("give High Street and the roads across it separate turns", () => {
    const { site: s, heads } = siteNear(0.29783, 51.619296); // Weald Road and Kings Road
    expect(s?.stages).toBe(2);
    expect(heads).toHaveLength(5);
  });

  it("put a light on all four roads at Seven Arches Road", () => {
    const { site: s, heads } = siteNear(0.309761, 51.618221);
    expect(s?.stages).toBe(2);
    expect(heads.map((h) => h.stage).sort()).toEqual([0, 0, 1, 1]);
  });

  it("are obeyed, and traffic keeps moving", () => {
    const standing = new Map<Vehicle, number>();
    let longest = 0; // seconds
    let ranRed = 0;
    let idle = 0;
    for (let i = 0; i < 6000; i++) {
      const before = sim.vehicles.map((v) => {
        const h = lights.byLeg.get(`${v.from}>${v.to}`);
        const line = v.len - (h === undefined ? 0 : (lights.heads[h]?.setback ?? 0));
        return { v, h, line, nose: v.s + VEHICLE_LEN_M[v.kind] / 2, from: v.from, s: v.s };
      });
      stepTraffic(sim, 0.1);
      for (const v of sim.vehicles) {
        const stood = v.speed < 0.1 ? (standing.get(v) ?? 0) + 0.1 : 0;
        standing.set(v, stood);
        longest = Math.max(longest, stood);
      }
      for (const b of before) {
        if (b.h === undefined || b.v.from !== b.from || headAspect(lights, b.h, sim.t) !== "red")
          continue;
        if (b.nose < b.line && b.v.s + VEHICLE_LEN_M[b.v.kind] / 2 >= b.line) ranRed++;
      }
      if (i > 3000) idle += sim.vehicles.filter((v) => v.speed < 0.1).length / sim.vehicles.length;
    }
    expect(ranRed).toBe(0);
    expect(longest).toBeLessThan(180); // nobody stuck in ten minutes
    expect(idle / 3000).toBeLessThan(0.5);
  }, 60000);
});
