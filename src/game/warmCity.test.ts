import { describe, expect, it, vi } from "vitest";
import { CITIES, type City, type CityId } from "./city";
import {
  savedTilesOf,
  takeWarm,
  tileCentreOf,
  WARM_CACHE,
  warmCity,
  warmPlan,
  warmTiles,
} from "./warmCity";

const city = (id: CityId) => CITIES.find((c) => c.id === id) as City;

/** A tiny in-memory Cache Storage stand-in. */
function fakeCache() {
  const store = new Map<string, string>();
  return {
    store,
    put: async (url: string, res: Response) => {
      store.set(url, await res.clone().text());
    },
    match: async (url: string) =>
      store.has(url) ? new Response(store.get(url)!, { status: 200 }) : undefined,
    delete: async (url: string) => store.delete(url),
  } as unknown as Cache & { store: Map<string, string> };
}

/** A fetch stand-in that answers every map file, and records the order of the URLs. */
function fakeFetch(indexIds: string[], fail: string[] = []) {
  const asked: string[] = [];
  const impl = vi.fn(async (url: string | URL | Request) => {
    const u = String(url);
    asked.push(u);
    if (fail.some((f) => u.endsWith(f))) return new Response("no", { status: 404 });
    if (u.endsWith("tiles/index.json")) {
      return new Response(JSON.stringify({ tiles: indexIds.map((id) => ({ id })) }), {
        status: 200,
      });
    }
    if (u.endsWith("lamps.json")) return new Response("{}", { status: 200 });
    if (u.endsWith("network.json"))
      return new Response(JSON.stringify({ roads: [], signals: [] }), { status: 200 });
    return new Response(JSON.stringify({ area: "x", roads: [], rail: [], water: [], plots: [] }), {
      status: 200,
    });
  });
  return { impl: impl as unknown as typeof fetch, asked };
}

describe("warming the next city's map", () => {
  it("knows where a tile of any city lies, not only the city being played", () => {
    for (const id of ["brentwood", "bratislava", "london"] as const) {
      const c = city(id);
      const t = c.startTiles[0]!;
      const [lng, lat] = tileCentreOf(c, t);
      const [col, row] = t.split("_").map(Number);
      expect(lng).toBeCloseTo((c.grid.west + (col! + 0.5) * c.grid.stepLon) / 1e6, 9);
      expect(lat).toBeCloseTo((c.grid.south + (row! + 0.5) * c.grid.stepLat) / 1e6, 9);
      // the centre of the city lies in or next to its first tiles
      expect(Math.abs(lng - c.centre[0])).toBeLessThan(0.05);
      expect(Math.abs(lat - c.centre[1])).toBeLessThan(0.05);
    }
  });

  it("warms the owned tiles nearest the middle first, then the tiles round it, up to the limit", () => {
    const to = city("london");
    const have = new Set<string>();
    for (let c = 0; c <= 26; c++) for (let r = 0; r <= 19; r++) have.add(`${c}_${r}`);
    // a wide town: tiles far away and tiles near the centre
    const saved = [
      "0_0",
      "26_19",
      "13_9",
      "14_9",
      "12_10",
      "15_8",
      "10_10",
      "16_10",
      "13_8",
      "13_10",
      "14_10",
      "11_9",
      "15_9",
      "9_9",
    ];
    const picked = warmTiles(to, have, saved, 6);
    expect(picked).toHaveLength(6);
    expect(new Set(picked).size).toBe(6);
    // the first tile is one of the nearest owned ones to the centre, not a far corner
    const cx = to.centre[0];
    const cy = to.centre[1];
    const d = (id: string) => {
      const [x, y] = tileCentreOf(to, id);
      return Math.hypot((x - cx) * to.kx, (y - cy) * 110540);
    };
    expect(Math.max(...picked.map(d))).toBeLessThan(d("0_0"));
    expect(Math.min(...picked.map(d))).toBeLessThanOrEqual(d("13_9"));
    // only tiles that exist in the index come back
    expect(picked.every((id) => have.has(id))).toBe(true);
    // a new town with no save warms the first tiles and the neighbours of the centre
    const fresh = warmTiles(to, have, [], 8);
    expect(fresh).toContain("13_9");
    expect(fresh).toContain("14_9");
    expect(fresh).toHaveLength(8);
    // a large limit still stops at the tiles round the centre (5x5 = 25 tiles, the outer corners cut)
    const all = warmTiles(to, have, [], 500);
    expect(all).toHaveLength(21);
    expect(all).toContain("13_9");
    expect(all).not.toContain("0_0");
    // tiles missing from the index are skipped
    const partial = warmTiles(to, new Set(["13_9", "14_9"]), [], 8);
    expect(partial).toEqual(["13_9", "14_9"]);
  });

  it("plans the core files in the order the arriving page needs them", () => {
    const lon = city("london");
    const plan = warmPlan(lon, new Set(["13_9", "14_9"]), []);
    expect(plan.first).toEqual(["/data/london/lamps.json"]);
    expect(plan.last).toEqual(["/data/london/network.json", "/data/london/carparks.json"]);
    expect(plan.tiles).toContain("13_9");
    // Brentwood also keeps its old town and street file outside the tiles folder
    const bre = city("brentwood");
    const bp = warmPlan(bre, new Set(bre.startTiles), []);
    expect(bp.first).toEqual([
      "/data/lamps.json",
      "/data/brentwood.json",
      "/data/brentwood-street.json",
    ]);
  });

  it("fetches the index first, then lamps, the tiles, and the roads last, storing each in the cache", async () => {
    const to = city("london");
    const ids: string[] = [];
    for (let c = 0; c <= 26; c++) for (let r = 0; r <= 19; r++) ids.push(`${c}_${r}`);
    const cache = fakeCache();
    const { impl, asked } = fakeFetch(ids);
    const seen: { done: number; total: number; tilesDone: number; tilesTotal: number }[] = [];
    const out = await warmCity(to, {
      cache,
      fetchImpl: impl,
      saved: ["13_9", "14_9"],
      limit: 4,
      onProgress: (p) => seen.push({ ...p }),
    });
    const plan = warmPlan(to, new Set(ids), ["13_9", "14_9"], 4);
    // index + lamps + 4 tiles + network + carparks
    const total = 1 + 1 + plan.tiles.length + 2;
    expect(out).toEqual({ done: total, total, tilesDone: 4, tilesTotal: 4 });
    expect(asked[0]).toBe("/data/london/tiles/index.json");
    expect(asked[1]).toBe("/data/london/lamps.json");
    // roads come after the tiles and lamps
    expect(asked.indexOf("/data/london/network.json")).toBeGreaterThan(
      asked.indexOf("/data/london/lamps.json"),
    );
    expect(asked.indexOf("/data/london/network.json")).toBeGreaterThan(
      Math.max(...plan.tiles.map((t) => asked.indexOf(`/data/london/tiles/${t}.json`))),
    );
    expect(asked.slice(-2)).toEqual(["/data/london/network.json", "/data/london/carparks.json"]);
    // every file fetched is in the cache, and the progress only grows
    expect(asked.every((u) => cache.store.has(u))).toBe(true);
    expect(seen[0]).toEqual({ done: 0, total: 1, tilesDone: 0, tilesTotal: 0 });
    expect(seen[1]).toEqual({ done: 1, total, tilesDone: 0, tilesTotal: 4 });
    expect(seen.at(-1)).toEqual(out);
    expect(seen.map((p) => p.done)).toEqual([...seen.map((p) => p.done)].sort((a, b) => a - b));
  });

  it("goes on when a file cannot be had, and stops when the trip is skipped", async () => {
    const to = city("bratislava");
    const ids = ["8_14", "9_14", "8_13", "9_13", "10_14", "10_13"];
    const cache = fakeCache();
    const { impl } = fakeFetch(ids, ["lamps.json"]);
    const out = await warmCity(to, { cache, fetchImpl: impl, saved: [], limit: 3 });
    expect(out.done).toBe(out.total);
    expect(out.tilesDone).toBe(3);
    expect(cache.store.has("/data/bratislava/lamps.json")).toBe(false);
    expect(cache.store.has("/data/bratislava/network.json")).toBe(true);
    // an aborted signal stops everything at once
    const ctl = new AbortController();
    ctl.abort();
    const { impl: impl2, asked } = fakeFetch(ids);
    const stopped = await warmCity(to, {
      cache: fakeCache(),
      fetchImpl: impl2,
      saved: [],
      signal: ctl.signal,
    });
    expect(asked).toEqual([]);
    expect(stopped.done).toBe(0);
  });

  it("serves a warmed file once, and never one left over from an earlier trip", async () => {
    const files = new Map<string, Response>();
    const cache = {
      put: async (url: string, res: Response) => void files.set(url, res),
      match: async (url: string) => files.get(url),
      delete: async (url: string) => files.delete(url),
    } as unknown as Cache;
    vi.stubGlobal("caches", { open: async () => cache, delete: async () => files.clear() });
    vi.useFakeTimers({ toFake: ["Date"] });
    try {
      const { impl } = fakeFetch(["13_9", "14_9"]);
      await warmCity(city("london"), { fetchImpl: impl, saved: [] });
      const tile = (await takeWarm("/data/london/tiles/13_9.json"))!;
      expect(await tile.json()).toMatchObject({ area: "x" });
      expect(await takeWarm("/data/london/tiles/13_9.json")).toBeNull();
      vi.setSystemTime(Date.now() + 60 * 60_000);
      expect(await takeWarm("/data/london/tiles/14_9.json")).toBeNull();
      expect(files.has("/data/london/tiles/14_9.json")).toBe(false);
    } finally {
      vi.useRealTimers();
      vi.unstubAllGlobals();
    }
  });

  it("reads the destination town's owned tiles from its own save", () => {
    const to = city("bratislava");
    localStorage.removeItem(to.saveKey);
    expect(savedTilesOf(to)).toEqual([]);
    localStorage.setItem(to.saveKey, JSON.stringify({ tiles: ["8_14", 7, "9_14"] }));
    try {
      expect(savedTilesOf(to)).toEqual(["8_14", "9_14"]);
    } finally {
      localStorage.removeItem(to.saveKey);
    }
    expect(WARM_CACHE).toMatch(/warm/);
  });
});
