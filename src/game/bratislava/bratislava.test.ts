// Bratislava is chosen as the city before anything else loads, so this file has it to itself.
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";
import type { TileData } from "../tileLoader";
import type { TileInfo } from "../tiles";

vi.hoisted(() => {
  process.env["CITY"] = "bratislava";
});
import { CITY } from "../city";
import { CLUBS, clubOf, realLevel } from "../football";
import { tileIdAt } from "../grid";
import { GLB_MODELS, glbModelFor } from "../glbModels";
import { LANDMARKS, TOWN_FACTS, withLandmark } from "../landmarks";
import { LEAGUES } from "../leagues";
import { PHOTOS } from "../media";
import { BRATISLAVA_LANDMARKS } from "./landmarks";
import {
  BLOCK_PUBS,
  BRATISLAVA_DEALERS,
  BRATISLAVA_FUEL,
  BRATISLAVA_GARAGES,
  BRATISLAVA_NAMES,
  BRATISLAVA_PUBS,
} from "./places";

const dir = "public/data/bratislava/tiles";
const plots = new Map(
  readdirSync(dir)
    .filter((f) => /^\d+_\d+\.json$/.test(f))
    .flatMap((f) => {
      const t = JSON.parse(readFileSync(`${dir}/${f}`, "utf8")) as TileData;
      return t.plots.map((p) => [p.id, { ...p, tile: f.slice(0, -5) }] as const);
    }),
);

describe("Bratislava", () => {
  it("is the city being played here", () => {
    expect(CITY.id).toBe("bratislava");
    expect(CITY.startTiles.every((t) => existsSync(`${dir}/${t}.json`))).toBe(true);
  });

  it("has its landmarks on real plots, each with a model and a story of its own", () => {
    expect(LANDMARKS).toEqual(BRATISLAVA_LANDMARKS);
    expect(new Set(LANDMARKS.map((l) => l.id)).size).toBe(LANDMARKS.length);
    for (const l of BRATISLAVA_LANDMARKS) {
      const p = plots.get(l.plot);
      expect(p?.c, l.name).toEqual(l.at);
      expect(p?.tile, l.name).toBe(tileIdAt(l.at));
      expect(withLandmark(p!), l.name).toMatchObject({ k: "landmark", lm: l.id });
      expect(glbModelFor(withLandmark(p!)), l.name).toBeDefined();
    }
    const at = TOWN_FACTS.map((f) => f.at);
    expect(at).toEqual([...at].sort((a, b) => a - b));
  });

  it("counts its landmarks in the list of tiles", () => {
    const { tiles } = JSON.parse(readFileSync(`${dir}/index.json`, "utf8")) as {
      tiles: TileInfo[];
    };
    const listed = tiles.reduce((n, t) => n + (t.landmarks ?? 0), 0);
    expect(listed).toBe(LANDMARKS.length);
  });

  it("has a file for every model, standing on its plot", () => {
    for (const [key, m] of Object.entries(GLB_MODELS)) {
      expect(existsSync(`public${m.url}`), m.url).toBe(true);
      if (key.startsWith("#")) expect(plots.get(Number(key.slice(1)))?.c, key).toEqual(m.at);
    }
  });

  it("has every business on a plot, only one on each, and each with a model", () => {
    const tables = [BRATISLAVA_PUBS, BLOCK_PUBS, BRATISLAVA_GARAGES, BRATISLAVA_DEALERS];
    const ids = [...tables, BRATISLAVA_FUEL].flatMap((t) => Object.keys(t));
    expect(new Set(ids).size).toBe(ids.length);
    for (const id of ids) expect(GLB_MODELS[`#${id}`], id).toBeDefined();
    for (const id of [...ids, ...Object.keys(BRATISLAVA_NAMES)])
      expect(plots.has(Number(id)), id).toBe(true);
    const landmarks = new Set(BRATISLAVA_LANDMARKS.map((l) => String(l.plot)));
    expect(ids.filter((id) => landmarks.has(id))).toEqual([]);
  });

  it("has its football clubs in a real league, with a ground to buy", () => {
    for (const l of LEAGUES) {
      expect(l.clubs.length % 2, l.name).toBe(0);
      expect(new Set(l.clubs).size, l.name).toBe(l.clubs.length);
    }
    for (const c of CLUBS) {
      expect(LEAGUES[realLevel(c.name) - 1]?.clubs).toContain(c.name);
      const grounds = [...plots.values()].filter(
        (p) => clubOf({ n: BRATISLAVA_NAMES[p.id] ?? "" }) === c.name,
      );
      expect(
        grounds.some((p) => p.tile === c.tile),
        c.name,
      ).toBe(true);
    }
  });
});

describe("photos of Bratislava", () => {
  it("are Bratislava's own files, each on a landmark and credited", () => {
    const ids = new Set(LANDMARKS.map((l) => l.id));
    for (const [id, photo] of Object.entries(PHOTOS)) {
      expect(ids.has(id), id).toBe(true);
      expect(photo.url).toContain(`/places/bratislava/${id}.jpg`);
      expect(photo.credit).toMatch(/, (CC|Public)/);
    }
  });
});
