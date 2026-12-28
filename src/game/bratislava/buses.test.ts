import { readFileSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";

vi.hoisted(() => {
  process.env["CITY"] = "bratislava";
});

import { buildStock } from "@/components/game/mhdModels";
import { allDrives } from "../busPlanner";
import { BUS_ROUTES, BUS_STOPS, busPlans, typesOn } from "../buses";
import { CITY } from "../city";
import { vehiclesOut } from "../economy";
import {
  KX,
  KY,
  createTraffic,
  lengthOf,
  networkFrom,
  partPoses,
  setBusFleet,
  setBusLand,
  stepTraffic,
} from "../traffic";
import { LINE_STOCK, STOCK, type StockId } from "./fleet";

const net = networkFrom(JSON.parse(readFileSync("public/data/bratislava/network.json", "utf8")));
const { graph } = createTraffic(net, { cars: 0, buses: false });
const plans = busPlans(graph, net.drives ?? {}, BUS_ROUTES);
const start = new Set(CITY.startTiles);

describe("lines", () => {
  it("all fit the roads and tracks, the way they were worked out", () => {
    expect(plans.map((p) => p.route.no)).toEqual(BUS_ROUTES.map((r) => r.no));
    const now = busPlans(graph, allDrives(graph), BUS_ROUTES);
    now.forEach((p, i) =>
      expect(plans[i]?.trips.map((t) => t.nodes)).toEqual(p.trips.map((t) => t.nodes)),
    );
  }, 60000);

  it("include every tram line, and run both ways", () => {
    expect(BUS_ROUTES.filter((r) => r.tram).map((r) => r.no)).toEqual(["1", "3", "4", "9"]);
    for (const no of ["4", "9", "39", "42", "44", "47"]) {
      const trips = BUS_ROUTES.find((r) => r.no === no)?.trips ?? [];
      // One that turns round on the map comes back on the same trip, past the stops it began with.
      const names = (trips[0] ?? []).filter(Boolean).map((c) => BUS_STOPS.get(c)?.name);
      const back = names.length > 10 && names[0] === names[names.length - 1];
      expect(trips.length > 1 || back, no).toBe(true);
    }
  });
});

describe("vehicles", () => {
  it("are of a real type on every line, and every type is used", () => {
    expect(Object.keys(LINE_STOCK).sort()).toEqual(BUS_ROUTES.map((r) => r.no).sort());
    expect(new Set(Object.values(LINE_STOCK).flat())).toEqual(new Set(Object.keys(STOCK)));
  });

  it("have a model for each part, as long as the part", () => {
    for (const [id, { parts }] of Object.entries(STOCK)) {
      const models = buildStock(id as StockId);
      expect(models).toHaveLength(parts.length);
      models.forEach((m, i) => {
        m.paint?.computeBoundingBox();
        const box = m.paint!.boundingBox!;
        expect(Math.abs(box.max.x - box.min.x - parts[i]!), id).toBeLessThan(0.8);
      });
    }
  });

  it("run on the first land without being bought", () => {
    const out = vehiclesOut({}, start);
    const trams = BUS_ROUTES.filter((r) => r.tram && out[r.no]);
    expect(trams.length).toBeGreaterThan(0);
    expect(Object.values(out).reduce((a, b) => a + b, 0)).toBeGreaterThan(5);
    expect(vehiclesOut({}, new Set())["1"]).toBe(0);
    const line = BUS_ROUTES.find((r) => out[r.no] && (out[r.no] ?? 0) < r.buses)!;
    expect(vehiclesOut({ [line.no]: 1 }, start)[line.no]).toBe((out[line.no] ?? 0) + 1);
    expect(vehiclesOut({ [line.no]: 99 }, start)[line.no]).toBe(line.buses);
  });

  it("keep going round the first land, with their parts joined up", () => {
    const sim = createTraffic(net, { cars: 0, buses: false });
    setBusLand(sim, (t) => start.has(t));
    setBusFleet(sim, vehiclesOut({}, start));
    const seen = new Set<string>();
    let still = 0;
    let steps = 0;
    let joints = 0;
    let apart = 0;
    for (let i = 0; i < 6000; i++) {
      stepTraffic(sim, 0.1);
      for (const v of sim.vehicles) {
        steps++;
        if (v.speed < 0.1 && v.wait <= 0) still++;
        if (i % 50) continue;
        const { route, stock } = v.run!;
        expect(typesOn(route)).toContain(stock);
        seen.add(route.no);
        const { parts } = STOCK[stock!];
        expect(lengthOf(v)).toBeCloseTo(parts.reduce((a: number, b) => a + b, 0));
        const ends = partPoses(sim, v).map(({ c, ux, uy }, k) => {
          const [x, y, half] = [c[0] * KX, c[1] * KY, parts[k]! / 2];
          return { nose: [x + ux * half, y + uy * half], tail: [x - ux * half, y - uy * half] };
        });
        for (let k = 1; k < ends.length; k++) {
          const [a, b] = [ends[k - 1]!.tail, ends[k]!.nose];
          joints++;
          if (Math.hypot(a[0]! - b[0]!, a[1]! - b[1]!) > 1) apart++;
        }
      }
    }
    const lines = Object.entries(vehiclesOut({}, start)).filter(([, n]) => n);
    expect([...seen].sort()).toEqual(lines.map(([no]) => no).sort());
    expect(still / steps).toBeLessThan(0.05);
    expect(joints).toBeGreaterThan(1000);
    expect(apart / joints).toBeLessThan(0.01); // only where the tracks turn a sharp corner
  }, 60000);

  it("wait for each other where tram tracks join", () => {
    const sim = createTraffic(net, { cars: 0, buses: false });
    setBusLand(sim, (t) => start.has(t));
    setBusFleet(sim, { "1": 1, "3": 1, "4": 1, "9": 1 });
    let met = 0;
    for (let i = 0; i < 9000; i++) {
      stepTraffic(sim, 0.1);
      if (i % 10) continue;
      const trams = sim.vehicles.map((v) => partPoses(sim, v));
      trams.forEach((a, k) => {
        for (const p of a)
          for (const q of trams.slice(k + 1).flat()) {
            const apart = Math.hypot((p.c[0] - q.c[0]) * KX, (p.c[1] - q.c[1]) * KY);
            if (apart < 2.6 && p.ux * q.ux + p.uy * q.uy > 0.3) met++;
          }
      });
    }
    expect(met).toBe(0);
  });
});
