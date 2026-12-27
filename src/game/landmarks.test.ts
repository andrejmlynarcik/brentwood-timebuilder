import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { cityFrom, withTiles, type Raw } from "./data";
import { TUNING } from "./economy";
import { tileIdAt, type TileId } from "./grid";
import { NO_PHOTO_YET, repeats, twins } from "./landmarkRules";
import { LANDMARKS, TOWN_FACTS, withLandmark } from "./landmarks";
import { PHOTOS } from "./media";
import { packTile } from "./packTile";
import { plotCost } from "./rules";
import { readSave } from "./save";
import type { TileData } from "./tileLoader";
import type { TileInfo } from "./tiles";
import { EMPTY_STREET } from "./traffic";
import { WIDER_LANDMARKS } from "./widerLandmarks";

const read = <T>(f: string) => JSON.parse(readFileSync(`public/data/${f}.json`, "utf8")) as T;
const tileOf = (at: [number, number]) => tileIdAt(at) as TileId;
const infos = read<{ tiles: TileInfo[] }>("tiles/index").tiles;
const load = (id: TileId) => {
  const t = read<TileData>(`tiles/${id}`);
  return { ...t, plots: t.plots.map(withLandmark) };
};

describe("landmarks", () => {
  it("each have their own id, and town stories come in order", () => {
    expect(new Set(LANDMARKS.map((l) => l.id)).size).toBe(LANDMARKS.length);
    expect(new Set(WIDER_LANDMARKS.map((l) => l.plot)).size).toBe(WIDER_LANDMARKS.length);
    const at = TOWN_FACTS.map((f) => f.at);
    expect(at).toEqual([...at].sort((a, b) => a - b));
  });

  it("are never the same place twice", () => {
    expect(twins(LANDMARKS)).toEqual([]);
  });

  it("have a photo each, but for the older ones still waiting for theirs", () => {
    for (const l of LANDMARKS)
      expect(!!PHOTOS[l.id], `${l.name} needs a photo in media.ts`).toBe(!NO_PHOTO_YET.has(l.id));
    expect(repeats(Object.values(PHOTOS).map((p) => p.page))).toEqual([]);
  });

  it("stand on a real plot, in the tile their place says", () => {
    for (const l of WIDER_LANDMARKS) {
      const p = load(tileOf(l.at)).plots.find((x) => x.id === l.plot);
      expect(p, l.name).toMatchObject({ k: "landmark", lm: l.id, c: l.at });
      expect(plotCost(p!)).toBe(l.cost);
    }
  });

  it("are counted in the list of tiles", () => {
    const counts = new Map<string, number>();
    for (const l of LANDMARKS) counts.set(tileOf(l.at), (counts.get(tileOf(l.at)) ?? 0) + 1);
    const listed = infos.filter((t) => t.landmarks).map((t) => [t.id, t.landmarks] as const);
    expect(new Map(listed)).toEqual(counts);
  });

  it("pay back a player who ran a shop where one now stands", () => {
    const museum = WIDER_LANDMARKS.find((l) => l.id === "cater")!;
    const id = tileOf(museum.at);
    const city = withTiles(cityFrom(read<Raw>("brentwood"), EMPTY_STREET, infos), [
      [id, packTile(load(id))],
    ]);
    const save = readSave(
      {
        money: 100,
        built: [museum.plot],
        shops: [{ id: museum.plot, level: 0, staff: 1, price: "normal" }],
      },
      city,
    );
    expect(save.built).toEqual([museum.plot]);
    expect(save.shops).toEqual([]);
    expect(save.money).toBe(100 + museum.cost * TUNING.shop.takeover);
  });
});
