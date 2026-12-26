import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { freshCouncil } from "./council";
import { CYCLING, laneOffers, laneSigns, laneStreets, lanesPrice, lengthOf } from "./cycling";
import { cityFrom, streetFrom, withTiles, type Raw, type RawStreet } from "./data";
import { emptyHoldings, report, tally } from "./economy";
import { packTile } from "./packTile";
import { freshSave, readSave } from "./save";
import type { TileData } from "./tileLoader";
import type { TileInfo } from "./tiles";
import { KX, KY } from "./traffic";

const read = (name: string) => JSON.parse(readFileSync(`public/data/${name}.json`, "utf8"));
const { tiles: infos } = read("tiles/index") as { tiles: TileInfo[] };
const city = withTiles(
  cityFrom(read("brentwood") as Raw, streetFrom(read("brentwood-street") as RawStreet), infos),
  infos.map((t) => [t.id, packTile(read(`tiles/${t.id}`) as TileData)]),
);
const START = ["13_9", "14_9"];

describe("cycle lanes", () => {
  it("can be built almost everywhere people live", () => {
    const people = (list: TileInfo[]) => list.reduce((n, t) => n + t.people, 0);
    const without = infos.filter((t) => !laneStreets(city, t.id).length);
    expect(people(without)).toBeLessThan(people(infos) * 0.005);
  });

  it("run along the High Street but not along a bypass", () => {
    const high = city.roads.find((r) => r.name === "High Street")!;
    const points = new Set(
      START.flatMap((id) => laneStreets(city, id).flatMap((s) => s.line)).map(String),
    );
    expect(high.line.some((p) => points.has(String(p)))).toBe(true);
    const bypass = city.roads
      .filter((r) => r.name === "Brentwood Bypass")
      .flatMap((r) => r.line.slice(1, -1).map(String));
    const everywhere = new Set(
      infos.flatMap((t) => laneStreets(city, t.id).flatMap((s) => s.line)).map(String),
    );
    expect(bypass.filter((p) => everywhere.has(p))).toEqual([]);
  });

  it("raise the town score by the share of residents near them", () => {
    const built = new Set(city.oldPlots.map((p) => p.id));
    const { homes, homesOn } = tally(city, built, new Set());
    const score = (lanes: string[]) =>
      report(city, {
        ...emptyHoldings(),
        built,
        population: homes,
        council: { ...freshCouncil(7), open: true },
        lanes: new Set(lanes),
      });
    const some = score(["13_9"]);
    expect(some.cycling).toBeCloseTo((homesOn.get("13_9") ?? 0) / homes);
    expect(some.appeal.total - score([]).appeal.total).toBeCloseTo(CYCLING.points * some.cycling);
    expect(score([...homesOn.keys()]).cycling).toBeCloseTo(1);
  });

  it("are offered by tile, at a price for their length, until they are built", () => {
    const offers = laneOffers(city, new Set(START), new Set(), new Map([["14_9", 5]]));
    expect(offers.map((o) => o.id)).toEqual(["14_9", "13_9"]);
    for (const o of offers) expect(o.price).toBe(lanesPrice(lengthOf(laneStreets(city, o.id))));
    expect(laneOffers(city, new Set(START), new Set(START), new Map())).toEqual([]);
  });

  it("have their bicycles beside the road, facing the way riders go on the left", () => {
    const signs = laneSigns([
      {
        cls: 0,
        line: [
          [0.3, 51.62],
          [0.3, 51.62 + 90 / KY],
        ],
      },
    ]);
    expect(signs).toHaveLength(4);
    for (const { c, turn } of signs) {
      const east = (c[0] - 0.3) * KX;
      expect(Math.abs(east)).toBeGreaterThan(3.5);
      expect(Math.abs(turn)).toBeCloseTo(east < 0 ? 0 : 180);
    }
  });

  it("are kept in the save, on the player's own land only", () => {
    const save = readSave({ ...freshSave(), lanes: ["13_9", "0_0"] }, city);
    expect(save.lanes).toEqual(["13_9"]);
    const { lanes: _, ...old } = freshSave();
    expect(readSave(old, city).lanes).toEqual([]);
  });
});
