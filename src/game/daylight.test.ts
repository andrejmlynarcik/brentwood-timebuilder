import { describe, expect, it } from "vitest";
import {
  DEFAULT_DAY_MIN,
  clampDayMin,
  clockLabel,
  darkness,
  dayPart,
  rentPerSecond,
  trafficShare,
} from "./daylight";
import { plotIncome, plotIncomePerDay, type Plot } from "./rules";

describe("day and night", () => {
  it("lasts 3 minutes unless the player picks another whole number of minutes", () => {
    expect(DEFAULT_DAY_MIN).toBe(3);
    expect(clampDayMin(7)).toBe(7);
    expect(clampDayMin(0)).toBe(1);
    expect(clampDayMin(Number.NaN)).toBe(3);
  });

  it("is light at noon, dark at midnight, with a sunrise and a sunset between", () => {
    expect(darkness(12)).toBe(0);
    expect(darkness(0)).toBe(1);
    expect(darkness(6)).toBeCloseTo(0.5);
    expect(darkness(19)).toBeCloseTo(0.5);
    expect([0, 6, 12, 19, 23].map(dayPart)).toEqual(["Night", "Sunrise", "Day", "Sunset", "Night"]);
    expect(clockLabel(1.5)).toBe("12:00");
  });

  it("puts more traffic on the road at rush hour than at night", () => {
    expect(trafficShare(8)).toBe(1);
    expect(trafficShare(17)).toBe(1);
    expect(trafficShare(13)).toBeLessThan(1);
    expect(trafficShare(2)).toBeLessThan(0.15);
  });
});

describe("rent follows the length of the day", () => {
  const home: Plot = { id: 0, k: "home", a: 100, h: 6, c: [0.3, 51.62], g: [] };

  it("pays the same per second as before on the default 3 minute day", () => {
    expect(rentPerSecond(plotIncomePerDay(home), 3)).toBeCloseTo(plotIncome(home));
  });

  it("pays the same rent per day whatever the day length, so shorter days earn faster", () => {
    const perDay = plotIncomePerDay(home);
    expect(rentPerSecond(perDay, 1) * 60).toBeCloseTo(perDay);
    expect(rentPerSecond(perDay, 6) * 360).toBeCloseTo(perDay);
    expect(rentPerSecond(perDay, 1)).toBeCloseTo(rentPerSecond(perDay, 6) * 6);
  });
});
