import { readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { serviceOf } from "./council";
import { DEALER_PLOTS, withDealer } from "./dealers";
import {
  TUNING,
  canRun,
  emptyHoldings,
  report,
  staffFor,
  tradeOf,
  type PriceLevel,
  type RunShop,
} from "./economy";
import { clubOf } from "./football";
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
].map((p) => withDealer(withGarage(withName(p))));
const plotById = new Map(plots.map((p) => [p.id, p]));
const dealers = plots.filter((p) => p.dealer);

describe("car dealerships", () => {
  it("stand on plots that exist and aren't landmarks or garages", () => {
    expect(dealers).toHaveLength(DEALER_PLOTS.length);
    const taken = new Set([...WIDER_LANDMARKS.map((l) => l.plot), ...GARAGE_PLOTS]);
    expect(dealers.filter((p) => p.k === "landmark" || taken.has(p.id))).toEqual([]);
  });

  it("can all be run as a dealership, and are nobody's home, school or football ground", () => {
    for (const p of dealers) {
      expect(canRun(p)).toBe(true);
      expect(tradeOf(p)).toBe("dealer");
      expect(["shop", "generic"]).toContain(p.k);
      expect(serviceOf(p.n)).toBeNull();
      expect(clubOf(p)).toBeNull();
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
  const aston = plotById.get(23309)!;

  it("pay more than their rent when well staffed, and lose money with far too many staff", () => {
    for (const p of dealers) {
      const [r] = run([p], {}, 3000).shops;
      expect(r!.profit, p.n).toBeGreaterThan(r!.rentGivenUp);
    }
    expect(run([aston], { staff: 200 }).incomeDay).toBeLessThan(0);
    expect(run([aston], { staff: 0 }).incomeDay).toBe(0);
  });

  it("make money at every price, and never a fortune by asking more", () => {
    const at = (price: PriceLevel) => {
      const s: RunShop = { id: aston.id, level: 0, staff: 0, price };
      return run([aston], { price, staff: staffFor(aston, s) }, 1000).shops[0]!.profit;
    };
    for (const price of ["low", "normal", "high"] as const) expect(at(price)).toBeGreaterThan(0);
    expect(at("high")).toBeLessThan(at("normal") * 1.5);
  });

  it("share the town's car buyers, not its shoppers or repairs", () => {
    const empty = run(dealers);
    const wanted = empty.shops.reduce((n, s) => n + s.wanted, 0);
    expect(wanted).toBeCloseTo(TUNING.dealer.buyers.passersBy);
    expect(empty.shoppersWanted).toBe(0);
    expect(empty.crowds.garage.wanted).toBe(0);
    expect(run(dealers, {}, 1000).shopProfit).toBeGreaterThan(empty.shopProfit);
  });
});
