import { readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { serviceOf } from "./council";
import { NAMED_PLOTS, withName } from "./plotNames";
import type { DrawnPlot } from "./rules";
import { WIDER_LANDMARKS } from "./widerLandmarks";

const DIR = "public/data/tiles";
const plots = readdirSync(DIR)
  .filter((f) => f !== "index.json")
  .flatMap(
    (f) => (JSON.parse(readFileSync(`${DIR}/${f}`, "utf8")) as { plots: DrawnPlot[] }).plots,
  );
const byId = new Map(plots.map((p) => [p.id, p]));

describe("corrected names", () => {
  it("belong to plots that exist and aren't landmarks, which have names of their own", () => {
    const landmarks = new Set(WIDER_LANDMARKS.map((l) => l.plot));
    expect(NAMED_PLOTS.filter((id) => !byId.has(id) || landmarks.has(id))).toEqual([]);
  });

  it("replace a name, or take a wrong one away", () => {
    expect(withName(byId.get(14309)!).n).toBe("Inkd Tattoo Studio");
    expect(byId.get(14931)!.n).toBe("Deers Rest");
    expect(withName(byId.get(14931)!)).not.toHaveProperty("n");
  });

  it("make a service of every school named here", () => {
    const schools = NAMED_PLOTS.map((id) => withName(byId.get(id)!)).filter((p) => p.k === "civic");
    expect(schools.length).toBe(13);
    expect(schools.filter((p) => serviceOf(p.n) !== "school")).toEqual([]);
  });
});
