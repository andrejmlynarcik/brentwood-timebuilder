import { readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { serviceOf } from "./council";
import {
  TUNING,
  canRun,
  emptyHoldings,
  maxStaff,
  report,
  staffFor,
  tradeOf,
  type RunShop,
} from "./economy";
import { withDealer } from "./dealers";
import { clubOf } from "./football";
import { withFuel } from "./fuel";
import { GARAGE_PLOTS, withGarage } from "./garages";
import { withName } from "./plotNames";
import type { Plot } from "./rules";
import { WIDER_LANDMARKS } from "./widerLandmarks";

const read = (f: string) =>
  (JSON.parse(readFileSync(`public/data/${f}`, "utf8")) as { plots: Plot[] }).plots;
const plots = [
  ...read("brentwood.json").map((p, id) => ({ ...p, id })),
  ...readdirSync("public/data/tiles")
    .filter((f) => f !== "index.json")
    .flatMap((f) => read(`tiles/${f}`)),
].map((p) => withFuel(withDealer(withGarage(withName(p)))));
const plotById = new Map(plots.map((p) => [p.id, p]));
const garages = plots.filter((p) => p.garage);

describe("car repair garages", () => {
  it("stand on plots that exist and aren't landmarks", () => {
    expect(garages).toHaveLength(GARAGE_PLOTS.length);
    const landmarks = new Set(WIDER_LANDMARKS.map((l) => l.plot));
    expect(garages.filter((p) => p.k === "landmark" || landmarks.has(p.id))).toEqual([]);
  });

  it("can all be run as a garage, and are nobody's home, school or football ground", () => {
    for (const p of garages) {
      expect(canRun(p)).toBe(true);
      expect(tradeOf(p)).toBe("garage");
      expect(["shop", "generic"]).toContain(p.k);
      expect(serviceOf(p.n)).toBeNull();
      expect(clubOf(p)).toBeNull();
    }
    expect(
      plots.filter((p) => !p.garage && !p.dealer && !p.fuel && p.k !== "shop" && canRun(p)),
    ).toEqual([]);
  });

  const run = (mine: Plot[], set: Partial<RunShop> = {}, population = 0) => {
    const shops = mine.map((p) => {
      const s: RunShop = { id: p.id, level: 0, staff: 0, price: "normal", ...set };
      return { ...s, staff: set.staff ?? staffFor(p, s) };
    });
    const built = new Set(mine.map((p) => p.id));
    return report({ plotById }, { ...emptyHoldings(), built, shops, population });
  };
  const kwikFit = plotById.get(23420)!;

  it("pay more than their rent with enough mechanics, and lose money with far too many", () => {
    const [r] = run([kwikFit]).shops;
    expect(r!.profit).toBeGreaterThan(r!.rentGivenUp);
    expect(run([kwikFit], { staff: 200 }).incomeDay).toBeLessThan(0);
    expect(run([kwikFit], { staff: 0 }).incomeDay).toBe(0);
    expect(maxStaff(kwikFit, r!.shop)).toBeGreaterThanOrEqual(r!.shop.staff);
  });

  it("share the town's cars, not its shoppers", () => {
    const empty = run(garages);
    const wanted = empty.shops.reduce((n, s) => n + s.wanted, 0);
    expect(wanted).toBeCloseTo(TUNING.garage.cars.passersBy);
    expect(empty.shoppersWanted).toBe(0);
    expect(empty.busy).toBe(1);
    const full = run(garages, {}, 1000);
    expect(full.crowds.garage.come).toBeGreaterThan(empty.crowds.garage.come);
    expect(full.shopProfit).toBeGreaterThan(empty.shopProfit);
  });
});
