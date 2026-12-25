import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { packTile } from "./packTile";
import { previewLand } from "./previewLand";

const tile = (area: string) => packTile({ area, roads: [], rail: [], water: [], plots: [] });

describe("previewLand", () => {
  beforeEach(() => void vi.useFakeTimers());
  afterEach(() => void vi.useRealTimers());

  it("fetches what is looked at once, and says so once for tiles that arrive together", async () => {
    const onArrive = vi.fn();
    const get = vi.fn(async (id: string) => tile(id));
    const land = previewLand(onArrive, get);
    land.want(["1_1", "2_1"]);
    land.want(["1_1", "2_1"]);
    await vi.runAllTimersAsync();
    expect(get).toHaveBeenCalledTimes(2);
    expect(onArrive).toHaveBeenCalledTimes(1);
    expect(land.get("2_1")?.area).toBe("2_1");
  });

  it("forgets tiles the player has moved away from, even those still on their way", async () => {
    const onArrive = vi.fn();
    const land = previewLand(onArrive, async (id) => {
      await new Promise((r) => setTimeout(r, id === "slow" ? 1000 : 1));
      return tile(id);
    });
    land.want(["1_1", "slow"]);
    await vi.advanceTimersByTimeAsync(500);
    land.want([]);
    await vi.runAllTimersAsync();
    expect(land.get("1_1")).toBeUndefined();
    expect(land.get("slow")).toBeUndefined();
    expect(onArrive).toHaveBeenCalledTimes(1);
  });
});
