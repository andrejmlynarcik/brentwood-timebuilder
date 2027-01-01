import { existsSync, readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { serviceOf } from "./council";
import {
  TUNING,
  canRun,
  emptyHoldings,
  maxStaff,
  report,
  staffFor,
  takeoverCost,
  tradeOf,
  type RunShop,
} from "./economy";
import { withDealer } from "./dealers";
import { withFood } from "./food";
import { withFuel } from "./fuel";
import { GARAGE_PLOTS, withGarage } from "./garages";
import { glbModelFor } from "./glbModels";
import { withName } from "./plotNames";
import type { Plot } from "./rules";
import { WASTE_PLOTS, withWaste } from "./waste";
import { WIDER_LANDMARKS } from "./widerLandmarks";

const read = (f: string) =>
  (JSON.parse(readFileSync(`public/data/${f}`, "utf8")) as { plots: Plot[] }).plots;
const plots = [
  ...read("brentwood.json").map((p, id) => ({ ...p, id })),
  ...readdirSync("public/data/tiles")
    .filter((f) => f !== "index.json")
    .flatMap((f) => read(`tiles/${f}`)),
].map((p) => withFood(withFuel(withDealer(withWaste(withGarage(withName(p)))))));
const plotById = new Map(plots.map((p) => [p.id, p]));
const waste = plots.filter((p) => p.waste);

describe("waste and recycling companies", () => {
  it("stand on plots that exist and are nothing else", () => {
    expect(waste).toHaveLength(WASTE_PLOTS.length);
    const landmarks = new Set(WIDER_LANDMARKS.map((l) => l.plot));
    expect(waste.filter((p) => p.k === "landmark" || landmarks.has(p.id))).toEqual([]);
    const taken = new Set([...GARAGE_PLOTS, ...landmarks]);
    expect(waste.filter((p) => taken.has(p.id) || p.garage || p.dealer || p.fuel)).toEqual([]);
    for (const p of waste) {
      expect(canRun(p)).toBe(true);
      expect(tradeOf(p)).toBe("waste");
      expect(["shop", "generic"]).toContain(p.k);
      expect(serviceOf(p.n)).toBeNull();
      expect(takeoverCost(p)).toBeGreaterThan(0);
    }
    expect(
      plots.filter((p) => !p.garage && !p.dealer && !p.fuel && !p.waste && p.k !== "shop" && canRun(p)),
    ).toEqual([]);
  });

  it("give Grove Farm recycling centre its own model", () => {
    const grove = plotById.get(22005)!;
    const model = glbModelFor(grove);
    expect(model?.url).toBe("/models/wa_22005.glb");
    expect(existsSync(`public${model!.url}`)).toBe(true);
  });

  const run = (mine: Plot[], set: Partial<RunShop> = {}, population = 0, built = true) => {
    const shops = mine.map((p) => {
      const s: RunShop = { id: p.id, level: 0, staff: 0, price: "normal", ...set };
      return { ...s, staff: set.staff ?? staffFor(p, s) };
    });
    const builtSet = new Set(built ? mine.map((p) => p.id) : []);
    return report({ plotById }, { ...emptyHoldings(), built: builtSet, shops, population });
  };
  const grove = plotById.get(22005)!;

  it("pay more than their rent with enough collectors, and lose money with far too many", () => {
    for (const p of waste) {
      const [r] = run([p]).shops;
      expect(r!.profit, p.n).toBeGreaterThan(r!.rentGivenUp);
    }
    const [r] = run([grove]).shops;
    expect(r!.profit).toBeGreaterThan(r!.rentGivenUp);
    expect(run([grove], { staff: 200 }).incomeDay).toBeLessThan(0);
    expect(run([grove], { staff: 0 }).incomeDay).toBe(0);
    expect(maxStaff(grove, r!.shop)).toBeGreaterThanOrEqual(r!.shop.staff);
  });

  it("share the town's waste-collection contracts, not its shoppers or cars", () => {
    const empty = run(waste);
    expect(empty.shops.reduce((n, s) => n + s.wanted, 0)).toBeCloseTo(
      TUNING.waste.contracts.passersBy,
    );
    expect(empty.shoppersWanted).toBe(0);
    expect(empty.crowds.shop.wanted).toBe(0);
    expect(empty.crowds.garage.wanted).toBe(0);
    expect(run(waste, {}, 1000).shopProfit).toBeGreaterThan(empty.shopProfit);
  });

  it("put a free garbage team on the road once built", () => {
    const books = run([], {}, 600, false);
    const built = new Set([grove.id]);
    const withOne = report({ plotById }, { ...emptyHoldings(), built, shops: [], population: 600 });
    expect(books.services.garbage.free).toBe(0);
    expect(withOne.services.garbage.free).toBe(1);
    expect(withOne.services.garbage.teams).toBeGreaterThan(books.services.garbage.teams);
    expect(withOne.services.garbage.served).toBeGreaterThan(books.services.garbage.served);
  });
});
