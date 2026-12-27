import { existsSync, readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { serviceOf } from "./council";
import { DEALER_PLOTS } from "./dealers";
import { TUNING, canRun, emptyHoldings, report, staffFor, tradeOf, type RunShop } from "./economy";
import { DRIVE_PLOTS, withFood } from "./food";
import { clubOf } from "./football";
import { FUEL_PLOTS } from "./fuel";
import { GARAGE_PLOTS } from "./garages";
import { glbModelFor } from "./glbModels";
import { plotBrandDomain } from "./media";
import { withName } from "./plotNames";
import { PUB_PLOTS } from "./pubs";
import type { Plot } from "./rules";
import { WIDER_LANDMARKS } from "./widerLandmarks";

const plots = readdirSync("public/data/tiles")
  .filter((f) => f !== "index.json")
  .flatMap(
    (f) => (JSON.parse(readFileSync(`public/data/tiles/${f}`, "utf8")) as { plots: Plot[] }).plots,
  )
  .map((p) => withFood(withName(p)));
const plotById = new Map(plots.map((p) => [p.id, p]));
const drives = plots.filter((p) => p.drive);

describe("drive-thrus", () => {
  it("stand on plots that exist and are nothing else", () => {
    expect(drives).toHaveLength(DRIVE_PLOTS.length);
    const taken = new Set([
      ...[...GARAGE_PLOTS, ...DEALER_PLOTS, ...FUEL_PLOTS, ...PUB_PLOTS],
      ...WIDER_LANDMARKS.map((l) => l.plot),
    ]);
    expect(drives.filter((p) => taken.has(p.id))).toEqual([]);
    for (const p of drives) {
      expect(canRun(p)).toBe(true);
      expect(tradeOf(p)).toBe("drive");
      expect(serviceOf(p.n)).toBeNull();
      expect(clubOf(p)).toBeNull();
      expect(plotBrandDomain(p), p.n).toBeDefined();
    }
  });

  it("each have a model", () => {
    for (const p of drives) expect(existsSync(`public${glbModelFor(p)?.url}`), p.n).toBe(true);
  });

  const run = (mine: Plot[], set: Partial<RunShop> = {}, population = 0) => {
    const shops = mine.map((p) => {
      const s: RunShop = { id: p.id, level: 0, staff: 0, price: "normal", ...set };
      return { ...s, staff: set.staff ?? staffFor(p, s) };
    });
    const built = new Set(mine.map((p) => p.id));
    return report({ plotById }, { ...emptyHoldings(), built, shops, population });
  };
  const laindon = plotById.get(131779)!;

  it("pay more than their rent at any price with enough crew, but not with far too many", () => {
    for (const price of ["low", "normal", "high"] as const) {
      const [r] = run([laindon], { price }).shops;
      expect(r!.profit).toBeGreaterThan(r!.rentGivenUp);
    }
    expect(run([laindon], { staff: 200 }).incomeDay).toBeLessThan(0);
  });

  it("share the town's hungry drivers, not its shoppers or those who fill up", () => {
    const empty = run(drives);
    expect(empty.shops.reduce((n, s) => n + s.wanted, 0)).toBeCloseTo(TUNING.drive.cars.passersBy);
    expect(empty.crowds.shop.wanted).toBe(0);
    expect(empty.crowds.fuel.wanted).toBe(0);
    expect(run(drives, {}, 1000).shopProfit).toBeGreaterThan(empty.shopProfit);
  });
});
