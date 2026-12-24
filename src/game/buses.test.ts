import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { allDrives } from "./busPlanner";
import { BUS_ROUTES, BUS_STOPS, busPlans, openParts, tilesOfStops } from "./buses";
import {
  KX,
  KY,
  activeVehicles,
  createTraffic,
  networkFrom,
  setBusFleet,
  setBusLand,
  setCarArea,
  stepTraffic,
  type LL,
} from "./traffic";

// The real roads: these tests check the lines against the network the game ships with.
const net = networkFrom(JSON.parse(readFileSync("public/data/network.json", "utf8")));
const { graph } = createTraffic(net, { cars: 0, buses: false });
const plans = busPlans(graph, net.drives ?? {}, BUS_ROUTES);
const tripsOf = (no: string) => plans.find((p) => p.route.no === no)?.trips ?? [];
const HIGH_STREET = new Set(["13_9", "14_9"]);

describe("bus lines", () => {
  it("all fit the roads of the map", () => {
    expect(plans.map((p) => p.route.no)).toEqual(BUS_ROUTES.map((r) => r.no));
  });

  it("drive the way they were worked out (if not, run tools/osm/drives.ts)", () => {
    const now = busPlans(graph, allDrives(graph), BUS_ROUTES);
    // A stop right at a junction may count as on either side of it, so compare the distances.
    const calls = (p: (typeof plans)[number]) =>
      p.trips.map((t) => t.halts.map((h) => (t.cum[h.i] ?? 0) + h.s));
    now.forEach((p, i) => {
      const was = plans[i]!;
      expect(was.trips.map((t) => t.nodes)).toEqual(p.trips.map((t) => t.nodes));
      const [a, b] = [calls(was).flat(), calls(p).flat()];
      expect(a.length).toBe(b.length);
      a.forEach((s, k) => expect(Math.abs(s - b[k]!)).toBeLessThan(0.2));
    });
  }, 60000);

  it("run the 498 from Queen's Hospital to Sainsbury's and back", () => {
    const names = tripsOf("498").flatMap((t) => t.halts.map((h) => h.stop.name));
    expect(names).toHaveLength(51);
    expect(names).toContain("Sainsburys");
    expect(names[0]).toBe("Queens Hospital");
  });

  it("include lines that never reach Brentwood", () => {
    const numbers = BUS_ROUTES.filter((r) => !tilesOfStops(r).some((t) => HIGH_STREET.has(t)));
    expect(numbers.map((r) => r.no)).toEqual(
      expect.arrayContaining([
        "174",
        "256",
        "294",
        "346",
        "496",
        "499",
        "12",
        "300",
        "5",
        "248",
        "B1",
        "20",
      ]),
    );
  });

  it("drive on joined-up roads, never turning back or going the wrong way round", () => {
    for (const plan of plans)
      for (const { nodes } of plan.trips)
        for (let i = 1; i < nodes.length; i++) {
          const [a, b] = [nodes[i - 1] as number, nodes[i] as number];
          const edge = graph.adj[a]?.find((e) => e.to === b);
          if (!edge || edge.wrongWay || nodes[i + 1] === a)
            throw new Error(`Route ${plan.route.no} goes wrong at ${i}`);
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
          expect(Math.hypot(x, y), `${plan.route.no} ${h.stop.name}`).toBeLessThan(31);
        }
  });
});

describe("buses", () => {
  it("call at every stop in order, leave the map and come back", () => {
    const sim = createTraffic(net, { cars: 0, buses: false });
    setBusFleet(sim, { "66": 1 });
    const bus = sim.buses[0]!;
    const called = bus.parts.map((): string[] => []);
    let away = 0;
    let before = { halt: 0, trip: -1 };
    for (let i = 0; i < 40000; i++) {
      stepTraffic(sim, 0.1);
      const v = bus.vehicle;
      if (!v?.run) {
        away++;
        before = { halt: 0, trip: -1 };
        continue;
      }
      if (v.run.halt > before.halt && before.trip === bus.trip) {
        expect(v.wait).toBeGreaterThan(3);
        called[bus.trip]?.push(v.run.trip.halts[before.halt]?.stop.name ?? "");
      }
      before = { halt: v.run.halt, trip: bus.trip };
    }
    expect(away).toBeGreaterThan(0);
    bus.parts.forEach((part, k) => {
      const names = part.halts.map((h) => h.stop.name).join();
      expect(called[k]?.join()).toContain(names);
    });
  }, 60000);

  it("only drive on open land, and are not held up by the rest", () => {
    const isOpen = (t: string) => HIGH_STREET.has(t);
    const sim = createTraffic(net, { cars: 0, buses: false });
    setBusLand(sim, isOpen);
    setBusFleet(sim, { "498": 3, "81": 2, "174": 2 });
    let seen = 0;
    for (let i = 0; i < 6000; i++) {
      stepTraffic(sim, 0.1);
      for (const v of sim.vehicles) {
        // At most one stretch of road before or after the open land.
        const near = [v.from, v.to].some((n) => HIGH_STREET.has(sim.tileOf(n) ?? ""));
        expect(near || v.run?.trip.part).toBeTruthy();
        expect(v.run?.route.no).not.toBe("174");
        if (near) seen++;
      }
    }
    // Five buses for ten minutes: most of the time they are where the player can see them.
    expect(seen / 6000 / 5).toBeGreaterThan(0.6);
  });

  it("keep their place when more land is opened", () => {
    const sim = createTraffic(net, { cars: 0, buses: false });
    const open = new Set(HIGH_STREET);
    setBusLand(sim, (t) => open.has(t));
    setBusFleet(sim, { "498": 3 });
    for (let i = 0; i < 300; i++) stepTraffic(sim, 0.1);
    const where = () =>
      sim.vehicles.map((v) => [v.from, v.to, v.s, v.run?.trip.halts[v.run.halt]?.stop]);
    const before = where();
    expect(before.length).toBeGreaterThan(0);
    for (const t of ["12_9", "12_8", "11_8", "11_7"]) open.add(t);
    setBusLand(sim, (t) => open.has(t));
    before.forEach((b, i) => expect(where()[i]?.slice(0, 3)).toEqual(b.slice(0, 3)));
    for (let i = 0; i < 6000; i++) stepTraffic(sim, 0.1);
    expect(sim.vehicles.length).toBeGreaterThan(0);
  });

  it("cut a trip where it leaves open land", () => {
    const trip = tripsOf("498")[0]!;
    const middle = trip.nodes[Math.floor(trip.nodes.length / 2)]!;
    const parts = openParts(trip, (n) => n === middle);
    expect(parts.length).toBeGreaterThan(0);
    for (const p of parts) expect(p.nodes).toContain(middle);
    expect(openParts(trip, () => true)).toEqual([trip]);
    expect(openParts(trip, () => false)).toEqual([]);
  });

  it("thin out at quiet hours without swapping one bus for another", () => {
    const sim = createTraffic(net, { cars: 0, buses: true });
    const few = Math.ceil(sim.buses.length * 0.2);
    for (let i = 0; i < 1000; i++) {
      stepTraffic(sim, 0.1);
      expect(activeVehicles(sim, 0.2).every((v) => v.tint < few)).toBe(true);
    }
  });
});

describe("full traffic", () => {
  // Harold Hill, Harold Wood and Gallows Corner: the busiest of the new towns.
  const hill = new Set<string>();
  for (let col = 0; col < 7; col++) for (let row = 2; row < 9; row++) hill.add(`${col}_${row}`);

  it("keeps buses going round and cars on open land", () => {
    const sim = createTraffic(net, { cars: 0, buses: false });
    setBusLand(sim, (t) => hill.has(t));
    setBusFleet(sim, { "174": 2, "256": 2, "294": 2, "346": 2, "496": 2, "498": 3, "499": 2 });
    setCarArea(sim, hill, 160);
    const cars = () => sim.vehicles.filter((v) => v.kind === "car");
    const full = cars().length;
    expect(full).toBeGreaterThan(100);
    const calls = sim.buses.map(() => 0);
    const halt = sim.buses.map((b) => b.vehicle?.run?.halt ?? 0);
    let least = full;
    for (let i = 0; i < 6000; i++) {
      stepTraffic(sim, 0.1);
      least = Math.min(least, cars().length);
      sim.buses.forEach((b, k) => {
        const h = b.vehicle?.run?.halt ?? 0;
        if (h > (halt[k] ?? 0)) calls[k] = (calls[k] ?? 0) + 1;
        halt[k] = h;
      });
    }
    expect(least).toBeGreaterThan(full * 0.8);
    expect(cars().length).toBeLessThanOrEqual(full);
    for (const v of cars())
      expect([v.from, v.to].some((n) => hill.has(sim.tileOf(n) ?? ""))).toBe(true);
    // Ten minutes: every bus should have called at several stops.
    expect(Math.min(...calls), calls.join()).toBeGreaterThan(4);
  }, 60000);
});

describe("bus stops", () => {
  it("are each known by name and place", () => {
    for (const r of BUS_ROUTES)
      for (const code of r.trips.flat()) if (code) expect(BUS_STOPS.get(code)?.name).toBeTruthy();
  });
});
