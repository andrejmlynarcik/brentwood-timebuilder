import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { BUS_ROUTES, BUS_STOPS, allBusStops, planBuses, withOneWay } from "./buses";
import {
  KX,
  KY,
  activeVehicles,
  buildGraph,
  createTraffic,
  stepTraffic,
  type LL,
  type StreetData,
} from "./traffic";

// The real town: these tests check the routes against the roads the game ships with.
const load = (name: string) => JSON.parse(readFileSync(`public/data/${name}`, "utf8"));
const roads = (load("brentwood.json").roads as [number, LL[]][]).map(([cls, line]) => ({
  cls,
  line,
}));
const raw = load("brentwood-street.json");
const street: StreetData = {
  ...raw,
  stops: raw.stops.map((s: [number, number, string]) => ({ c: [s[0], s[1]], name: s[2] })),
};
const graph = buildGraph(withOneWay(roads), street);
const plans = planBuses(graph);
const tripsOf = (no: string) => plans.find((p) => p.route.no === no)?.trips ?? [];

describe("bus routes", () => {
  it("all fit the roads of the town", () => {
    expect(plans.map((p) => p.route.no)).toEqual(BUS_ROUTES.map((r) => r.no));
  });

  it("run the 498 along its real stops, out to Sainsbury's and back", () => {
    const names = tripsOf("498")[0]?.halts.map((h) => h.stop);
    const s = BUS_STOPS;
    expect(names).toEqual([
      ...[s.parishHall, s.kavanaghs, s.cemeteryE, s.policeE, s.crownE, s.highA, s.sainsburys],
      ...[s.highF, s.crownW, s.policeW, s.cemeteryW, s.kavanaghs, s.parishHall],
    ]);
  });

  it("drive on joined-up roads, never turning back or going the wrong way round", () => {
    for (const plan of plans)
      for (const { nodes } of plan.trips)
        for (let i = 1; i < nodes.length; i++) {
          const [a, b] = [nodes[i - 1] as number, nodes[i] as number];
          const edge = graph.adj[a]?.find((e) => e.to === b);
          expect(edge).toBeDefined();
          expect(edge?.wrongWay).toBeUndefined();
          expect(nodes[i + 1]).not.toBe(a);
        }
  });

  it("halt beside each stop", () => {
    for (const plan of plans)
      for (const { nodes, halts } of plan.trips)
        for (const h of halts) {
          const a = graph.pos[nodes[h.i] as number] as LL;
          const b = graph.pos[nodes[h.i + 1] as number] as LL;
          const f = h.s / Math.hypot(b[0] - a[0], b[1] - a[1]);
          const x = a[0] + (b[0] - a[0]) * f - (h.stop.c[0] - graph.origin[0]) * KX;
          const y = a[1] + (b[1] - a[1]) * f - (h.stop.c[1] - graph.origin[1]) * KY;
          expect(Math.hypot(x, y), `${plan.route.no} ${h.stop.name}`).toBeLessThan(15);
        }
  });
});

describe("buses", () => {
  it("call at every stop in order, leave the map and come back", () => {
    const sim = createTraffic(withOneWay(roads), street, { cars: 0, buses: true });
    const bus = sim.buses[0]!;
    expect(bus.plan.route.no).toBe("498");
    const all = sim.vehicles.length;
    const called: string[] = [];
    let left = false;
    let back = false;
    let halt = bus.vehicle?.run?.halt ?? 0;
    for (let i = 0; i < 20000 && !(back && called.length >= 13); i++) {
      stepTraffic(sim, 0.1);
      const v = bus.vehicle;
      if (!v?.run) {
        left = true;
        expect(sim.vehicles.length).toBeLessThan(all);
        continue;
      }
      if (left && !back) {
        back = true;
        halt = 0;
        called.length = 0;
      }
      if (v.run.halt !== halt) {
        expect(v.wait).toBeGreaterThan(3);
        const { trip, at } = v.run;
        const h = trip.halts[halt]!;
        expect((trip.cum[at] ?? 0) + v.s).toBeCloseTo((trip.cum[h.i] ?? 0) + h.s, 0);
        called.push(v.run.trip.halts[halt]?.stop.name ?? "");
        halt = v.run.halt;
      }
    }
    expect(called).toEqual(tripsOf("498")[0]?.halts.map((h) => h.stop.name));
  });

  it("thin out at quiet hours without swapping one bus for another", () => {
    const sim = createTraffic(withOneWay(roads), street, { cars: 0, buses: true });
    const quiet = () => activeVehicles(sim, 0.2).map((v) => v.tint);
    const few = Math.ceil(sim.buses.length * 0.2);
    for (let i = 0; i < 3000; i++) {
      stepTraffic(sim, 0.1);
      expect(quiet().every((rank) => rank < few)).toBe(true);
    }
  });
});

describe("buses in full traffic", () => {
  it("all keep getting round their routes", () => {
    const sim = createTraffic(withOneWay(roads), street, { cars: 160, buses: true });
    const calls = sim.buses.map(() => 0);
    const halt = sim.buses.map((b) => b.vehicle?.run?.halt ?? 0);
    for (let i = 0; i < 6000; i++) {
      stepTraffic(sim, 0.1);
      sim.buses.forEach((b, k) => {
        const h = b.vehicle?.run?.halt ?? 0;
        if (h > (halt[k] ?? 0)) calls[k] = (calls[k] ?? 0) + 1;
        halt[k] = h;
      });
    }
    // Ten minutes: every bus should have called at several stops.
    expect(Math.min(...calls), calls.join()).toBeGreaterThan(4);
  }, 60000);
});

describe("bus stops on the map", () => {
  it("show each stop once", () => {
    const stops = allBusStops(street);
    const near = stops.filter((a, i) =>
      stops.some((b, j) => j < i && Math.hypot((a.c[0] - b.c[0]) * KX, (a.c[1] - b.c[1]) * KY) < 5),
    );
    expect(near).toEqual([]);
  });
});
