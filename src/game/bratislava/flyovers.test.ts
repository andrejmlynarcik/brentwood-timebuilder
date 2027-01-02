// The flyovers and underpasses of Bratislava, which is chosen before anything loads.
import { readFileSync } from "node:fs";
import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";

vi.hoisted(() => {
  process.env["CITY"] = "bratislava";
});
import { flyoverChecks } from "../../test/flyoverChecks";
import { onGround } from "../bridges";
import { isRoofed, setFlyovers, unpackFlyovers, type RawFlyovers } from "../flyovers";
import { TRAM, type LL } from "../traffic";

flyoverChecks({ lifted: 150, tight: 3, steps: 2 });

const all = unpackFlyovers(
  JSON.parse(readFileSync("public/data/bratislava/flyovers.json", "utf8")) as RawFlyovers,
);

describe("the tunnel under the castle hill", () => {
  beforeAll(() => setFlyovers(all));
  afterAll(() => setFlyovers(null));

  it("keeps the trams out of sight from one end to the other", () => {
    // Both tracks of the tunnel, well inside its ends.
    const tracks: LL[][] = [
      [
        [17.101, 48.1438],
        [17.0943, 48.14238],
      ],
      [
        [17.0943, 48.142342],
        [17.101, 48.14376],
      ],
    ];
    for (const track of tracks) {
      expect(onGround(track, TRAM)).toEqual([]);
      const [a, b] = track as [LL, LL];
      for (let k = 0; k <= 100; k++) {
        const p: LL = [a[0] + ((b[0] - a[0]) * k) / 100, a[1] + ((b[1] - a[1]) * k) / 100];
        expect(isRoofed(p), `${k}% of the way`).toBe(true);
      }
    }
  });
});
