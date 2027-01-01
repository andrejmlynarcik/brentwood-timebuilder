import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { BUS_ROUTES } from "./buses";
import { cityFrom, streetFrom, withTiles, type Raw, type RawStreet } from "./data";
import {
  PRICE_LEVELS,
  TUNING,
  busBlocked,
  emptyHoldings,
  openStops,
  report,
  staffFor,
  tileOffers,
  trainBlocked,
  type Holdings,
  type RunShop,
} from "./economy";
import { neighbours, tileBounds, tileIdAt, type TileId } from "./grid";
import { packTile, type PackedTile } from "./packTile";
import type { TileInfo } from "./tiles";
import { plotIncomePerDay } from "./rules";
import { freshSave, readSave } from "./save";
import { createTraffic, networkFrom, setBusFleet, stepTraffic } from "./traffic";
import { createRailway, setTrains, stepRailway } from "./trains";

const read = (name: string) => JSON.parse(readFileSync(`public/data/${name}.json`, "utf8"));
const oldTown = cityFrom(
  read("brentwood") as Raw,
  streetFrom(read("brentwood-street") as RawStreet),
  read("tiles/index").tiles as TileInfo[],
);
const tile = (id: TileId): [TileId, PackedTile] => [id, packTile(read(`tiles/${id}`))];
const city = withTiles(oldTown, TUNING.startTiles.map(tile));
const start = new Set(TUNING.startTiles);
const own = (h: Partial<Holdings> = {}): Holdings => ({
  ...emptyHoldings(),
  ...h,
});
const named = (n: string) => city.plots.find((p) => p.n === n)!;
const station = city.plots.find((p) => p.lm === "station")!;

describe("land", () => {
  it("starts with the whole High Street and nothing far from it", () => {
    for (const n of ["Nando's", "Boots", "Marks & Spencer", "KFC", "Zizzi"])
      expect(start.has(tileIdAt(named(n).c)!)).toBe(true);
    expect(start.has(tileIdAt(station.c)!)).toBe(false);
  });

  it("puts every plot in the tile whose edges surround it", () => {
    for (const p of city.plots) {
      const b = tileBounds(tileIdAt(p.c)!);
      expect(p.c[0] >= b.w && p.c[0] <= b.e && p.c[1] >= b.s && p.c[1] <= b.n).toBe(true);
    }
  });

  it("sells only tiles next to the player's land, dearer with each one bought", () => {
    const offers = tileOffers(city.tiles, start);
    expect(offers.length).toBeGreaterThan(3);
    for (const o of offers) {
      expect(start.has(o.info.id)).toBe(false);
      expect(neighbours(o.info.id).some((t) => start.has(t))).toBe(true);
    }
    const [first, second] = offers;
    const after = tileOffers(city.tiles, new Set([...start, first!.info.id]));
    expect(after.find((o) => o.info.id === second!.info.id)!.price).toBeGreaterThan(second!.price);
  });

  it("can reach every tile that has plots", () => {
    const tiles = new Set(start);
    for (
      let more = tileOffers(city.tiles, tiles);
      more.length;
      more = tileOffers(city.tiles, tiles)
    )
      for (const o of more) tiles.add(o.info.id);
    expect(city.plots.filter((p) => !tiles.has(tileIdAt(p.c)!))).toEqual([]);
  });
});

describe("shops", () => {
  const boots = named("Boots");
  const run = (shop: Partial<RunShop>, extra: Partial<Holdings> = {}) => {
    const s: RunShop = { id: boots.id, level: 0, staff: 0, price: "normal", ...shop };
    if (shop.staff === undefined) s.staff = staffFor(boots, s);
    return report(city, own({ built: new Set([boots.id]), shops: [s], ...extra }));
  };

  it("replaces the rent with the profit", () => {
    const let_ = report(city, own({ built: new Set([boots.id]) }));
    expect(let_.incomeDay).toBeCloseTo(plotIncomePerDay(boots));
    const mine = run({});
    expect(mine.rent).toBe(0);
    expect(mine.incomeDay).toBeCloseTo(mine.shops[0]!.profit);
    expect(mine.incomeDay).toBeGreaterThan(let_.incomeDay);
  });

  it("loses money on wages when nobody comes, and sales when nobody serves", () => {
    expect(run({ staff: 0 }).incomeDay).toBe(0);
    expect(run({ staff: 200 }).incomeDay).toBeLessThan(0);
  });

  it("shares the town's shoppers when there are too few", () => {
    const shops = city.plots
      .filter((p) => p.k === "shop")
      .map((p): RunShop => ({ id: p.id, level: 0, staff: 50, price: "normal" }));
    const r = report(city, own({ built: new Set(shops.map((s) => s.id)), shops }));
    expect(r.busy).toBeLessThan(1);
    expect(r.shops.reduce((n, s) => n + s.wanted, 0)).toBeCloseTo(r.shoppers);
    const withBus = report(city, own({ built: new Set(), shops, buses: { "498": 1 } }));
    expect(withBus.shoppers).toBeGreaterThan(r.shoppers - r.people * TUNING.shoppers.perPerson);
  });

  it("has no price that is best for every trade", () => {
    const best = (name: string) => {
      const p = named(name);
      const profit = (price: RunShop["price"]) => {
        const s: RunShop = { id: p.id, level: 0, staff: 0, price };
        s.staff = staffFor(p, s);
        return report(city, own({ built: new Set([p.id]), shops: [s] })).incomeDay;
      };
      return [...PRICE_LEVELS].sort((a, b) => profit(b) - profit(a))[0];
    };
    expect([best("Iceland"), best("Boots"), best("Zizzi")]).toEqual(["low", "normal", "high"]);
  });
});

const shipped = JSON.parse(readFileSync("public/data/network.json", "utf8"));
const network = networkFrom(shipped);

describe("transport", () => {
  const all = new Set(city.tiles.keys());
  it("sells buses once the portfolio is big enough and the route serves the player's land", () => {
    const route = BUS_ROUTES[0]!;
    expect(busBlocked(route, own(), 0)).toContain("unlock");
    expect(openStops(route, all)).toBeGreaterThan(openStops(route, start));
    const rich = TUNING.bus.unlockWorth;
    expect(busBlocked(route, own({ tiles: all }), rich)).toBeNull();
    expect(busBlocked(route, own({ tiles: new Set() }), rich)).toContain("stops");
    const full = own({ tiles: all, buses: { [route.no]: route.buses } });
    expect(busBlocked(route, full, rich)).toContain("all its buses");
  });

  it("sells trains only after the station is built", () => {
    const rich = TUNING.train.unlockWorth;
    expect(trainBlocked(station, own(), rich)).toContain("station");
    expect(trainBlocked(station, own({ built: new Set([station.id]) }), rich)).toBeNull();
    expect(trainBlocked(station, own({ built: new Set([station.id]) }), 0)).toContain("unlock");
  });

  it("only drives the buses the player owns", () => {
    const sim = createTraffic(network, { cars: 5, buses: true });
    const out = () => sim.vehicles.filter((v) => v.kind === "bus").map((v) => v.run?.route.no);
    setBusFleet(sim, {});
    stepTraffic(sim, 0.1);
    expect(out()).toEqual([]);
    setBusFleet(sim, { "498": 2 });
    stepTraffic(sim, 0.1);
    expect(sim.buses).toHaveLength(2);
    expect(out().every((no) => no === "498")).toBe(true);
    expect(sim.vehicles.filter((v) => v.kind === "car")).toHaveLength(5);
  });

  it("runs one train in both directions when the player owns one", () => {
    const rail = createRailway(shipped.railway);
    for (let i = 0; i < 100; i++) stepRailway(rail, 0.5, 12);
    expect(rail.trains).toHaveLength(0);
    setTrains(rail, 1, 12);
    const lines = new Set<number>();
    for (let i = 0; i < 3000; i++) {
      stepRailway(rail, 0.5, 12);
      expect(rail.trains.length).toBeLessThanOrEqual(1);
      for (const t of rail.trains) if (t.out) lines.add(t.line);
    }
    expect([...lines].sort()).toEqual([0, 1]);
  });
});

describe("land beyond the old town", () => {
  const far = tile("30_11"); // Billericay station
  it("adds a tile's plots once", () => {
    const more = withTiles(city, [far]);
    expect(more.plots).toHaveLength(city.plots.length + far[1].plots.length);
    expect(withTiles(more, [far])).toBe(more);
  });

  it("keeps buildings there when the save is read back", () => {
    const more = withTiles(city, [far]);
    const s = {
      ...freshSave(),
      tiles: [...TUNING.startTiles, far[0]],
      built: [far[1].plots[0]!.id],
    };
    expect(readSave(JSON.parse(JSON.stringify(s)), more)).toEqual(s);
  });
});

describe("saves", () => {
  it("keeps a town from before land had to be bought, with the land under it", () => {
    const old = { money: 5000, built: [station.id, 99999], crew: 2, dayMin: 5, clock: 12.5 };
    const s = readSave(old, city);
    expect(s).toMatchObject({ money: 5000, built: [station.id], crew: 2, dayMin: 5, clock: 12.5 });
    expect(new Set(s.tiles)).toEqual(new Set([...start, tileIdAt(station.c)]));
  });

  it("starts the clock again if a file holds a time that never ends", () => {
    expect(readSave(JSON.parse('{"built":[],"clock":1e999}'), city).clock).toBe(freshSave().clock);
  });

  it("reads back what it wrote", () => {
    const boots = named("Boots").id;
    const s = {
      ...freshSave(),
      built: [boots],
      tiles: [...TUNING.startTiles, "13_8"],
      landSpent: 9000,
      shops: [{ id: boots, level: 1, staff: 4, price: "high" as const }],
      buses: { "498": 1 },
      trains: 1,
    };
    expect(readSave(JSON.parse(JSON.stringify(s)), city)).toEqual(s);
  });

  it("drops shops that are not built and counts beyond the limits", () => {
    const s = readSave(
      {
        shops: [{ id: named("Boots").id, level: 0, staff: 1, price: "low" }],
        buses: { "498": 99, nope: 3 },
        trains: 40,
      },
      city,
    );
    expect(s.shops).toEqual([]);
    expect(s.buses).toEqual({ "498": BUS_ROUTES.find((r) => r.no === "498")!.buses });
    expect(s.trains).toBe(TUNING.train.max);
  });
});
