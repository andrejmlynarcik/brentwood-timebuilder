// Checks where the hidden houses can stand, and how a town picks its twelve.
import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { HIDDEN_HOUSES, HOUSE_RADIUS_M, RINGS, hidingPlaces, type Spot } from "./hidden";
import { planSpots } from "./hiddenPlanner";
import spots from "./hiddenSpots.json";
import { tileIdAt } from "./grid";
import type { LampGround } from "./lampPlanner";
import { KX, KY, type LL } from "./traffic";

const at = (x: number, y: number): LL => [0.3 + x / KX, 51.62 + y / KY];
const ground = (more: Partial<LampGround> = {}): LampGround => ({
  roads: [{ cls: 1, line: [at(0, 0), at(100, 0)] }],
  plots: [],
  water: [],
  rail: [],
  solid: [],
  posts: [],
  real: [],
  ...more,
});
const block = (y0: number, y1: number): LL[] => [
  at(-50, y0),
  at(150, y0),
  at(150, y1),
  at(-50, y1),
];
const plan = (more?: Partial<LampGround>, lamps: LL[] = []) =>
  planSpots(ground(more), lamps, () => true);

describe("places for hidden houses", () => {
  it("stands beside the road and faces it", () => {
    const [spot] = plan({ plots: [{ k: "home", a: 900, g: block(-40, -5) }] });
    if (!spot) throw new Error("no spot");
    expect((spot[1] - 51.62) * KY).toBeGreaterThan(HOUSE_RADIUS_M + 2.5);
    expect(spot[2]).toBe(0); // models face south, and the road is south of it
    const [other] = plan({ plots: [{ k: "home", a: 900, g: block(5, 40) }] });
    expect(other?.[2]).toBe(180);
  });

  it("keeps off buildings, named parks, railways and lamps, but may stand in a field", () => {
    const south = { k: "home" as const, a: 900, g: block(-40, -5) };
    const north = (k: "home" | "park", n?: string) => ({
      k,
      a: 900,
      g: block(5, 40),
      ...(n && { n }),
    });
    expect(plan({ plots: [south, north("home")] })).toEqual([]);
    expect(plan({ plots: [south, north("park", "King George's")] })).toEqual([]);
    expect(plan({ plots: [south, north("park", "Farmland")] }).length).toBe(1);
    expect(plan({ plots: [south], rail: [[at(-50, 14), at(150, 14)]] })).toEqual([]);
    const lamps = Array.from({ length: 21 }, (_, i) => at(i * 5, 14));
    expect(plan({ plots: [south] }, lamps)).toEqual([]);
  });
});

describe("hiding the houses of a town", () => {
  it("hides each house once, on the map, and the same way every time", () => {
    for (const seed of [0, 1, 77, 999_999]) {
      const places = hidingPlaces(seed);
      expect(new Set(places.map((p) => p.house.id)).size).toBe(HIDDEN_HOUSES.length);
      expect(new Set(places.map((p) => p.key)).size).toBe(HIDDEN_HOUSES.length);
      expect(places.every((p) => tileIdAt(p.at) !== null)).toBe(true);
      expect(hidingPlaces(seed)).toEqual(places);
    }
    expect(hidingPlaces(1)).not.toEqual(hidingPlaces(2));
  });

  it("has a place for all of them and a model for each", () => {
    expect(RINGS.reduce((n, r) => n + r.houses, 0)).toBe(HIDDEN_HOUSES.length);
    expect((spots as Spot[]).length).toBeGreaterThan(500);
    for (const h of HIDDEN_HOUSES)
      expect(existsSync(`public/models/hidden/${h.id}.glb`), h.id).toBe(true);
  });
});
