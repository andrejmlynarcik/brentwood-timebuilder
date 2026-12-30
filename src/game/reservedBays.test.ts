// Checks the reserved bays: each is marked out and cut from the bays filled by chance, and the car
// kept for it stands in it. Bratislava is chosen before anything loads, as bratislava.test.ts does.
import { readFileSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";

vi.hoisted(() => {
  process.env["CITY"] = "bratislava";
});
import { carParksIn, type CarParkFile } from "./carParks";
import { PARKED } from "./parked";
import { RESERVED_BAYS } from "./reservedBays";
import { KX, KY } from "./traffic";

const file = JSON.parse(
  readFileSync("public/data/bratislava/carparks.json", "utf8"),
) as CarParkFile;
const parks = carParksIn(file, "8_5");
const metres = (a: [number, number], b: [number, number]) =>
  Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY);

describe("reserved bays", () => {
  it("keep the top left corner bay in front of Strečnianska 18 out of the bays filled by chance", () => {
    expect(RESERVED_BAYS).toContainEqual({ tile: "8_5", row: 3, bay: 0, label: "RESERVED" });
    expect(parks.reserved).toHaveLength(1);
    const r = parks.reserved[0]!;
    expect(r.c[0]).toBeCloseTo(17.102669, 6);
    expect(r.c[1]).toBeCloseTo(48.104488, 6);
    expect(r.heading).toBeCloseTo(93.73);
    expect(r.label).toBe("RESERVED");
    // the bay is painted as a box round the car and lettered along it, west to east
    expect(r.box).toHaveLength(4);
    expect(r.line[0][0]).toBeLessThan(r.line[1][0]);
    for (const q of r.box) expect(metres(q, r.c)).toBeGreaterThan(2);
    // the rest of the row (three kerb bays to its right) is still filled by chance
    const row = parks.bays.filter((b) => Math.abs(b.heading - r.heading) < 0.1 && b.c[1] > r.c[1] - 0.00002);
    expect(row).toHaveLength(3);
    expect(row.every((b) => b.c[0] > r.c[0] && metres(b.c, r.c) < 21)).toBe(true);
    // nothing of the ordinary kind is left standing where the reserved bay is
    expect(parks.bays.some((b) => metres(b.c, r.c) < 2.5)).toBe(false);
  });

  it("have the red Toyota Yaris Cross standing in the reserved bay", () => {
    const car = PARKED.find((p) => p.model === "yariscross");
    const r = parks.reserved[0]!;
    expect(car, "a Yaris Cross parked in Bratislava").toBeDefined();
    expect(car!.colour).toBe("#b5121b");
    expect(metres(car!.c, r.c)).toBeLessThan(0.01);
    expect(car!.heading).toBeCloseTo(r.heading, 1);
  });
});
