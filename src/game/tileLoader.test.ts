import { describe, expect, it, vi } from "vitest";
import { tileBounds, tileCentre } from "./grid";
import { fetchTiles, pickGround, pickTiles, type TileData } from "./tileLoader";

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

describe("pickGround", () => {
  const open = new Set(["10_9", "13_9", "14_9", "15_9", "16_9", "17_9"]);
  const middle = (id: string) => {
    const [x, y] = tileCentre(id);
    return { w: x, s: y, e: x, n: y };
  };

  it("draws the open tiles in view and a margin round them", () => {
    expect(pickGround(open, middle("13_9"), new Set())).toEqual(new Set(["13_9", "14_9", "15_9"]));
    const wide = { ...tileBounds("13_9"), e: tileCentre("15_9")[0] };
    expect(pickGround(open, wide, new Set())?.has("17_9")).toBe(true);
  });

  it("changes nothing until the view leaves what is drawn", () => {
    const shown = new Set(["13_9", "14_9", "15_9"]);
    expect(pickGround(open, middle("15_9"), shown)).toBeNull();
    expect(pickGround(open, middle("16_9"), shown)).toEqual(
      new Set(["14_9", "15_9", "16_9", "17_9"]),
    );
  });
});

describe("fetchTiles", () => {
  it("keeps the order asked for, with only some downloads at once", async () => {
    let busy = 0;
    let most = 0;
    const ids = Array.from({ length: 100 }, (_, i) => `${i}`);
    const got = await fetchTiles(ids, async (id) => {
      most = Math.max(most, ++busy);
      await new Promise((r) => setTimeout(r, Number(id) % 3));
      busy--;
      return id;
    });
    expect(got.map(([id]) => id)).toEqual(ids);
    expect(most).toBeLessThan(ids.length);
  });

  it("tries again after a failed download", async () => {
    const get = vi.fn(async (id: string) => tile(id)).mockRejectedValueOnce(new Error("offline"));
    await expect(fetchTiles(["a"], get, 0)).resolves.toEqual([["a", tile("a")]]);
  });

  it("gives up in the end, so that a saved town is never read without its plots", async () => {
    const get = vi.fn().mockRejectedValue(new Error("offline"));
    await expect(fetchTiles(["a"], get, 0)).rejects.toThrow("offline");
  });
});
