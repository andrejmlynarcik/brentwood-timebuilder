import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { TUNING, cabBlocked, emptyHoldings, rankBlocked, report } from "./economy";
import { readSave } from "./save";
import { OTHERS, RANK_TILE, TAXI, noTaxis, runTaxis, setCabs } from "./taxis";
import { createTraffic, networkFrom, setBusLand, stepTraffic, vehiclePose } from "./traffic";

const net = networkFrom(JSON.parse(readFileSync("public/data/network.json", "utf8")));
const city = { plotById: new Map(), tiles: new Map() };
const owned = { rank: true, black: 2, regular: 1, drivers: 2 };

describe("the taxi business", () => {
  it("earns only with both a car and a driver", () => {
    const profit = (t: object) => runTaxis({ ...noTaxis(), rank: true, ...t }, 5000, 0).profit;
    expect(profit({})).toBe(0);
    expect(profit({ black: 1 })).toBe(0);
    expect(profit({ black: 1, drivers: 1 })).toBeGreaterThan(0);
    expect(profit({ black: 1, drivers: 1 })).toBeGreaterThan(profit({ regular: 1, drivers: 1 }));
  });

  it("cannot serve more customers than there are", () => {
    const quiet = runTaxis({ rank: true, black: 8, regular: 0, drivers: 8 }, 0, 0);
    expect(quiet.rides).toBe(TAXI.customers.passersBy);
    expect(quiet.room).toBeGreaterThan(quiet.rides);
  });

  it("counts towards income and worth, and needs the station's tile", () => {
    const h = { ...emptyHoldings(), taxis: owned };
    const books = report(city, h);
    expect(books.incomeDay).toBeCloseTo(books.taxis.profit);
    expect(books.worth.transport).toBe(
      TAXI.rank + 2 * TAXI.cars.black.price + TAXI.cars.regular.price,
    );
    expect(rankBlocked(h)).not.toBeNull();
    expect(rankBlocked({ ...h, tiles: new Set([RANK_TILE]) })).toBeNull();
    expect(cabBlocked(h)).toBeNull();
    expect(cabBlocked({ ...h, taxis: { ...owned, black: TAXI.spaces } })).not.toBeNull();
  });

  it("is read from a save, and older saves have none", () => {
    expect(readSave({}, city).taxis).toEqual(noTaxis());
    expect(readSave({ taxis: owned }, city).taxis).toEqual(owned);
    const odd = { rank: true, black: 99, regular: 5, drivers: 99 };
    expect(readSave({ taxis: odd }, city).taxis).toEqual({
      rank: true,
      black: TAXI.spaces,
      regular: 0,
      drivers: TAXI.spaces,
    });
  });
});

describe("cabs on the road", () => {
  const land = new Set([...TUNING.startTiles, RANK_TILE]);
  const start = () => {
    const sim = createTraffic(net, { cars: 0, buses: false });
    setBusLand(sim, (t) => land.has(t));
    return sim;
  };

  it("take customers away and come back to the rank, on open land and the right way", () => {
    const sim = start();
    setCabs(sim, OTHERS);
    const cabs = sim.rank!.cabs;
    expect(cabs).toHaveLength(4);
    const trips = new Map(cabs.map((c) => [c, 0]));
    const was = new Map(cabs.map((c) => [c, vehiclePose(sim, c.vehicle).c]));
    for (let i = 0; i < 12000; i++) {
      const before = new Map(cabs.map((c) => [c, c.out]));
      stepTraffic(sim, 0.1);
      for (const c of cabs) {
        const v = c.vehicle;
        if (before.get(c) && !c.out) trips.set(c, trips.get(c)! + 1);
        const e = sim.graph.adj[v.from]?.find((x) => x.to === v.to);
        expect(e && !e.wrongWay && !e.busOnly).toBe(true);
        expect(sim.isOpen(v.from) && sim.isOpen(v.to)).toBe(true);
        // Nobody jumps, not even when leaving or reaching the rank.
        const [p, q] = [was.get(c)!, vehiclePose(sim, v).c];
        expect(Math.hypot((p[0] - q[0]) * 69200, (p[1] - q[1]) * 110540)).toBeLessThan(2);
        was.set(c, q);
      }
    }
    for (const n of trips.values()) expect(n).toBeGreaterThan(1);
  }, 30000);

  it("stay parked without a driver, and leave when the car is gone or the land is shut", () => {
    const sim = start();
    setCabs(sim, { ...owned, drivers: 1 });
    for (let i = 0; i < 3000; i++) {
      stepTraffic(sim, 0.1);
      expect(sim.rank!.cabs.filter((c) => c.out && !c.crewed)).toHaveLength(0);
    }
    setCabs(sim, { ...owned, black: 0, regular: 0, drivers: 0 });
    expect(sim.rank!.cabs).toHaveLength(0);
    expect(sim.vehicles).toHaveLength(0);
    setBusLand(sim, () => false);
    setCabs(sim, OTHERS);
    expect(sim.rank!.cabs).toHaveLength(0);
  });
});
