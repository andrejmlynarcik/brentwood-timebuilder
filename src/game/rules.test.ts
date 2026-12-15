import { describe, expect, it } from "vitest";
import { affordablePlots, plotCost, type Plot } from "./rules";

const plot = (id: number, k: Plot["k"], a: number): Plot => ({ id, k, a, h: 6, c: [0.3, 51.62], g: [] });

describe("build list", () => {
  const plots = [plot(0, "home", 100), plot(1, "shop", 200), plot(2, "civic", 1000), plot(3, "home", 400)];

  it("only offers plots within the available budget", () => {
    // home 100 m² = £50, shop 200 m² = £180, civic 1000 m² = £1200, home 400 m² = £200
    const ids = affordablePlots(plots, new Set(), 190).map((p) => p.id);
    expect(ids.sort()).toEqual([0, 1]);
    for (const id of ids) expect(plotCost(plots[id]!)).toBeLessThanOrEqual(190);
  });

  it("leaves out plots that are already built", () => {
    expect(affordablePlots(plots, new Set([1]), 190).map((p) => p.id)).toEqual([0]);
  });

  it("puts the best earner first", () => {
    expect(affordablePlots(plots, new Set(), 250).map((p) => p.id)).toEqual([1, 3, 0]);
  });
});
