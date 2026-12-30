import { describe, expect, it } from "vitest";
import { buildStop } from "./vehicleModels";

describe("the generic public transport stop", () => {
  it("is one model for bus, trolleybus and tram stops in every city", () => {
    const stop = buildStop();
    expect(stop.paint).toBeDefined();
    expect(stop.glass).toBeDefined();
    expect(stop.trim).toBeDefined();
    for (const part of [stop.paint!, stop.glass!, stop.trim!]) {
      part.computeBoundingBox();
      const box = part.boundingBox!;
      for (const v of [box.min.x, box.min.y, box.min.z, box.max.x, box.max.y, box.max.z])
        expect(Number.isFinite(v)).toBe(true);
      expect(box.max.y - box.min.y).toBeLessThan(6);
      expect(box.max.x - box.min.x).toBeLessThan(5);
    }
    const box = stop.trim!.boundingBox!;
    expect(box.min.y).toBeGreaterThan(-0.01);
    expect(box.max.y).toBeGreaterThan(3); // the stop pole and sign
  });
});
