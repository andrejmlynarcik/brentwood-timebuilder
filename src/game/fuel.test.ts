import { existsSync, readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { serviceOf } from "./council";
import { TUNING, canRun, emptyHoldings, report, staffFor, tradeOf, type RunShop } from "./economy";
import { clubOf } from "./football";
import { FUEL_PLOTS, withFuel } from "./fuel";
import { GARAGE_PLOTS } from "./garages";
import { glbModelFor } from "./glbModels";
import { withName } from "./plotNames";
import type { Plot } from "./rules";
import { WIDER_LANDMARKS } from "./widerLandmarks";

const plots = readdirSync("public/data/tiles")
  .filter((f) => f !== "index.json")
  .flatMap(
    (f) => (JSON.parse(readFileSync(`public/data/tiles/${f}`, "utf8")) as { plots: Plot[] }).plots,
  )
  .map((p) => withFuel(withName(p)));
const plotById = new Map(plots.map((p) => [p.id, p]));
const stations = plots.filter((p) => p.fuel);

describe("petrol stations", () => {
  it("stand on plots that exist and are nothing else", () => {
    expect(stations).toHaveLength(FUEL_PLOTS.length);
    const taken = new Set([...GARAGE_PLOTS, ...WIDER_LANDMARKS.map((l) => l.plot)]);
    expect(stations.filter((p) => taken.has(p.id))).toEqual([]);
    for (const p of stations) {
      expect(canRun(p)).toBe(true);
      expect(tradeOf(p)).toBe("fuel");
      expect(serviceOf(p.n)).toBeNull();
      expect(clubOf(p)).toBeNull();
    }
  });

  it("each have a model, built from the same list of stations", () => {
    const built = JSON.parse(readFileSync("tools/blender/petrol/stations.json", "utf8")) as Record<
      string,
      { name: string }
    >;
    expect(Object.fromEntries(stations.map((p) => [p.id, p.n]))).toEqual(
      Object.fromEntries(Object.entries(built).map(([id, s]) => [id, s.name])),
    );
    for (const p of stations) {
      const url = glbModelFor(p)?.url;
      expect(url).toBe(`/models/pt_${p.id}.glb`);
      expect(existsSync(`public${url}`)).toBe(true);
    }
  });

  const run = (mine: Plot[], set: Partial<RunShop> = {}, population = 0) => {
    const shops = mine.map((p) => {
      const s: RunShop = { id: p.id, level: 0, staff: 0, price: "normal", ...set };
      return { ...s, staff: set.staff ?? staffFor(p, s) };
    });
    const built = new Set(mine.map((p) => p.id));
    return report({ plotById }, { ...emptyHoldings(), built, shops, population });
  };
  const brookStreet = plotById.get(22439)!;

  it("pay more than their rent at any price with enough cashiers, but not with too many", () => {
    for (const price of ["low", "normal", "high"] as const) {
      const [r] = run([brookStreet], { price }).shops;
      expect(r!.profit).toBeGreaterThan(r!.rentGivenUp);
    }
    expect(run([brookStreet], { staff: 200 }).incomeDay).toBeLessThan(0);
  });

  it("share the town's drivers, not its shoppers or cars to repair", () => {
    const empty = run(stations);
    expect(empty.shops.reduce((n, s) => n + s.wanted, 0)).toBeCloseTo(
      TUNING.fuel.drivers.passersBy,
    );
    expect(empty.crowds.shop.wanted).toBe(0);
    expect(empty.crowds.garage.wanted).toBe(0);
    expect(run(stations, {}, 1000).shopProfit).toBeGreaterThan(empty.shopProfit);
  });
});
