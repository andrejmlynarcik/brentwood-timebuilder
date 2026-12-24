import { describe, expect, it, vi } from "vitest";
import { tileCentre } from "./grid";
import { createTileStore, pickTiles, type TileData } from "./tileLoader";

const tile = (area: string): TileData => ({ area, roads: [], rail: [], water: [], plots: [] });

describe("pickTiles", () => {
  const open = new Set(["13_9", "14_9", "15_9", "20_9"]);

  it("draws the open tiles nearest the view, up to the limit", () => {
    expect(pickTiles(open, tileCentre("13_9"), new Set(), 2)).toEqual(["13_9", "14_9"]);
  });

  it("keeps a drawn tile until another is clearly nearer", () => {
    const a = tileCentre("13_9");
    const b = tileCentre("15_9");
    const justPast: [number, number] = [(a[0] + b[0]) / 2 + 0.0005, a[1]];
    const pair = new Set(["13_9", "15_9"]);
    expect(pickTiles(pair, justPast, new Set(["13_9"]), 1)).toEqual(["13_9"]);
    expect(pickTiles(pair, b, new Set(["13_9"]), 1)).toEqual(["15_9"]);
  });
});

describe("tile store", () => {
  it("downloads a tile once and drops the least recently used", async () => {
    const get = vi.fn(async (id: string) => tile(id));
    const store = createTileStore(get, 2);
    await Promise.all([store.load("a"), store.load("a")]);
    expect(get).toHaveBeenCalledTimes(1);
    await store.load("b");
    await store.load("a");
    await store.load("c"); // pushes out b
    await store.load("a");
    expect(get).toHaveBeenCalledTimes(3);
    await store.load("b");
    expect(get).toHaveBeenCalledTimes(4);
  });

  it("tries again after a failed download", async () => {
    const get = vi.fn(async (id: string) => tile(id)).mockRejectedValueOnce(new Error("offline"));
    const store = createTileStore(get);
    await expect(store.load("a")).rejects.toThrow("offline");
    await expect(store.load("a")).resolves.toMatchObject({ area: "a" });
  });
});
