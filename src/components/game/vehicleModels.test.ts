import { describe, expect, it } from "vitest";
import { buildStop, buildVoyager, buildYarisCross } from "./vehicleModels";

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

describe("the tail lamps of the cars", () => {
  it("stay on the flanks and do not smear red slivers across the tailgate", () => {
    // A lamp edge at or above the top of the body used to be laid on the centre line, where the
    // body ring closes over the roof: the Voyager's tall lamps left thin red triangles there.
    for (const build of [buildVoyager, buildYarisCross]) {
      const m = build();
      const g = m.trim!;
      const pos = g.getAttribute("position");
      const col = g.getAttribute("color");
      let smeared = 0;
      for (let i = 0; i < pos.count; i++) {
        const red = col.getX(i) > 0.5 && col.getY(i) < 0.2 && col.getZ(i) < 0.2;
        if (red && pos.getX(i) < -1.3 && Math.abs(pos.getZ(i)) < 0.4) smeared++;
      }
      expect(smeared, build.name).toBe(0);
    }
  });
});
