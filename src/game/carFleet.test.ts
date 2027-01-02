import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { CAR_KINDS, CAR_SCALE, PARKABLE, carFor } from "./carFleet";
import { HALF_CAR } from "./carParks";

describe("the cars", () => {
  it("has a model for every kind, and a lighter one for those that park", () => {
    const file = readFileSync("public/models/cars.glb");
    const json = JSON.parse(file.toString("utf8", 20, 20 + file.readUInt32LE(12)));
    const nodes = new Map<string, Record<string, number[]>>(
      json.nodes.map((n: { name: string; extras?: object }) => [n.name, n.extras ?? {}]),
    );
    for (const { id, length } of CAR_KINDS) {
      const spots = nodes.get(id);
      expect(Object.keys(spots ?? {}), id).toEqual(["front", "rear", "head", "tail"]);
      // Plates and lamps sit on the ends of the car, nose first.
      for (const s of ["front", "head"]) expect(spots?.[s]?.[0], id).toBeGreaterThan(length * 0.3);
      for (const s of ["rear", "tail"]) expect(spots?.[s]?.[0], id).toBeLessThan(length * -0.2);
    }
    for (const { id } of PARKABLE) expect(nodes.has(`${id}-lot`), id).toBe(true);
  });

  it("parks only cars that fit a bay", () => {
    for (const k of PARKABLE)
      expect((k.length * CAR_SCALE) / 2, k.id).toBeLessThanOrEqual(HALF_CAR[0] + 0.02);
  });

  it("sends out each kind about as often as its share", () => {
    const seen = CAR_KINDS.map(() => 0);
    for (let i = 0; i < 1000; i++) seen[carFor(i).kind]!++;
    const all = CAR_KINDS.reduce((sum, k) => sum + k.share, 0);
    CAR_KINDS.forEach((k, i) =>
      expect(Math.abs(seen[i]! / 1000 - k.share / all), k.id).toBeLessThan(0.02),
    );
    expect(carFor(7)).toEqual(carFor(7));
  });
});
