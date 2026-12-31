// Checks the shipped tile files against the grid and against brentwood.json.
import { readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { neighbours, tileBounds, tileIdAt } from "./grid";
import { packTile, unpackTile } from "./packTile";
import type { DrawnPlot } from "./rules";
import type { TileData } from "./tileLoader";

type LL = [number, number];
interface TileFile {
  roads: [number, LL[], string?][];
  rail: LL[][];
  water: LL[][];
  plots: DrawnPlot[];
}
const read = <T>(f: string) => JSON.parse(readFileSync(`public/data/${f}`, "utf8")) as T;
const index = read<{
  nextId: number;
  tiles: { id: string; plots: number; station: string | null; area: string }[];
}>("tiles/index.json");
const base = read<{ plots: DrawnPlot[] }>("brentwood.json");
const files = new Map(index.tiles.map((t) => [t.id, read<TileFile>(`tiles/${t.id}.json`)]));

describe("map tiles", () => {
  it("lists every tile file once", () => {
    const onDisk = readdirSync("public/data/tiles").filter((f) => f !== "index.json");
    expect(onDisk.sort()).toEqual(index.tiles.map((t) => `${t.id}.json`).sort());
  });

  it("gives every new plot its own small id, clear of the ids in saved games", () => {
    const ids = [...files.values()].flatMap((f) => f.plots.map((p) => p.id));
    expect(new Set(ids).size).toBe(ids.length);
    const bad = ids.filter((i) => !Number.isInteger(i) || i < 10000 || i >= index.nextId);
    expect(bad).toEqual([]);
    expect(index.nextId).toBeLessThan(3_000_000); // see pick() in models.ts
  });

  it("files each plot under the tile its centre is in", () => {
    for (const [id, f] of files)
      expect(f.plots.filter((p) => tileIdAt(p.c) !== id).map((p) => p.id)).toEqual([]);
  });

  it("cuts roads, rail, water and green spaces at the tile edge", () => {
    for (const [id, f] of files) {
      const b = tileBounds(id);
      const slack = 2e-6;
      const shapes = [
        ...f.roads.map((r) => r[1]),
        ...f.rail,
        ...f.water,
        ...f.plots.filter((p) => p.k === "park").map((p) => p.g),
      ];
      const out = shapes
        .flat()
        .filter(
          ([x, y]) => x < b.w - slack || x > b.e + slack || y < b.s - slack || y > b.n + slack,
        );
      expect(out).toEqual([]);
    }
  });

  it("covers today's town and counts its plots", () => {
    expect(base.plots.filter((p) => !files.has(tileIdAt(p.c) ?? "")).length).toBe(0);
    const fresh = [...files.values()].reduce((n, f) => n + f.plots.length, 0);
    expect(index.tiles.reduce((n, t) => n + t.plots, 0)).toBe(fresh + base.plots.length);
  });

  it("packs every tile small and gets back exactly what was in the file", () => {
    for (const [id, f] of files) expect(unpackTile(packTile(f as TileData)), id).toEqual(f);
  }, 30000);

  it("is one connected area, so every tile can be reached from the High Street", () => {
    const seen = new Set(["13_9"]);
    const todo = ["13_9"];
    for (let id = todo.pop(); id; id = todo.pop())
      for (const n of neighbours(id))
        if (files.has(n) && !seen.has(n)) {
          seen.add(n);
          todo.push(n);
        }
    expect(seen.size).toBe(files.size);
  });

  it("includes the places and stations asked for", () => {
    const areas = new Set(index.tiles.map((t) => t.area));
    for (const a of [
      "Pilgrims Hatch",
      "Hutton",
      "Shenfield",
      "Harold Hill",
      "Harold Wood",
      "Billericay",
    ])
      expect(areas).toContain(a);
    const stations = index.tiles.flatMap((t) => t.station ?? []);
    expect(stations).toEqual(
      expect.arrayContaining(["Harold Wood", "Brentwood", "Shenfield", "Billericay"]),
    );
  });
});
