import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { withOneWay } from "./buses";
import { aspectAt, cycleOf, headAspect, type SignalSite } from "./signals";
import {
  EMPTY_STREET,
  KX,
  KY,
  VEHICLE_LEN_M,
  createTraffic,
  stepTraffic,
  type LL,
  type RoadIn,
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
  const load = (f: string) => JSON.parse(readFileSync(`public/data/${f}.json`, "utf8"));
  const roads: RoadIn[] = load("brentwood").roads.map(([cls, line]: [number, LL[]]) => ({
    cls,
    line,
  }));
  const signals: LL[] = load("brentwood-street").signals;
  const sim = createTraffic(withOneWay(roads), { ...EMPTY_STREET, signals }, { cars: 160, buses: true });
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
    const moved = new Map(sim.vehicles.map((v) => [v, 0]));
    let ranRed = 0;
    let idle = 0;
    for (let i = 0; i < 6000; i++) {
      const before = sim.vehicles.map((v) => {
        const h = lights.byLeg.get(`${v.from}>${v.to}`);
        const line = v.len - (h === undefined ? 0 : (lights.heads[h]?.setback ?? 0));
        return { v, h, line, nose: v.s + VEHICLE_LEN_M[v.kind] / 2, from: v.from, s: v.s };
      });
      stepTraffic(sim, 0.1);
      for (const b of before) {
        moved.set(b.v, (moved.get(b.v) ?? 0) + b.v.speed * 0.1);
        if (b.h === undefined || b.v.from !== b.from || headAspect(lights, b.h, sim.t) !== "red")
          continue;
        if (b.nose < b.line && b.v.s + VEHICLE_LEN_M[b.v.kind] / 2 >= b.line) ranRed++;
      }
      if (i > 3000) idle += sim.vehicles.filter((v) => v.speed < 0.1).length / sim.vehicles.length;
    }
    expect(ranRed).toBe(0);
    expect(Math.min(...[...moved].flatMap(([v, m]) => (v.kind === "car" ? [m] : [])))).toBeGreaterThan(300); // nobody stuck in ten minutes
    expect(idle / 3000).toBeLessThan(0.5);
  }, 60000);
});
