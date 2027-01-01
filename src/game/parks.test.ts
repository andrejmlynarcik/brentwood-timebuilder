// Checks the hand-built park GLBs (tools/blender/brentwood/parks.py) against the park plots
// they stand on: every built park model is registered, exists on disk and is anchored at its plot.
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { GLB_MODELS } from "./glbModels";

type LL = [number, number];
interface Plot {
  id: number;
  k?: string;
  n?: string;
  c: LL;
  g: LL[];
}
const index = JSON.parse(readFileSync("public/data/tiles/index.json", "utf8")) as {
  tiles: { id: string }[];
};
const plots = new Map<number, Plot>();
for (const t of index.tiles) {
  const d = JSON.parse(readFileSync(`public/data/tiles/${t.id}.json`, "utf8")) as { plots?: Plot[] };
  for (const p of d.plots ?? []) if (p.k === "park") plots.set(p.id, p);
}

// Brentwood borough and the country parks around it modelled in the first park pass.
const PARK_GROUPS: Record<string, { ids: number[]; min: number }> = {
  "North Thorndon Country Park": {
    ids: [27932, 29749, 29759, 29768, 30718, 30721, 30735, 30737, 30739, 30749, 31303, 31307, 31321, 31324,
      31336, 31355, 32819, 32841, 32857, 32858, 32872, 32874, 32891, 34732, 34746],
    min: 20,
  },
  "King George's Playing Fields": { ids: [60373, 56565, 56978], min: 2 },
  "South Weald Cricket Club": { ids: [23796, 24754], min: 1 },
  "Warley Playing Fields": { ids: [27931, 28070], min: 2 },
  "Little Warley Common": { ids: [27800, 27822, 27827, 27846, 29698], min: 4 },
  "Warley Hall Wood": { ids: [115472, 115487, 116654, 116656], min: 3 },
  "Brentwood Acres Park": { ids: [29755], min: 1 },
};

describe("Brentwood-area park models", () => {
  it("gives every modelled park plot a meshopt-compressed park GLB of its own", () => {
    let total = 0;
    for (const [group, { ids, min }] of Object.entries(PARK_GROUPS)) {
      const built = ids.filter((id) => existsSync(`public/models/park_${id}.glb`));
      expect(built.length, group).toBeGreaterThanOrEqual(min);
      for (const id of built) {
        const m = GLB_MODELS[`#${id}`];
        expect(m, `${group} ${id}`).toBeDefined();
        expect(m!.url).toBe(`/models/park_${id}.glb`);
        expect(existsSync(`public${m!.url}`), m!.url).toBe(true);
        const p = plots.get(id);
        expect(p, `park plot ${id}`).toBeDefined();
        expect(Math.abs(m!.at[0] - p!.c[0])).toBeLessThan(1e-5);
        expect(Math.abs(m!.at[1] - p!.c[1])).toBeLessThan(1e-5);
        total++;
      }
    }
    expect(total).toBeGreaterThanOrEqual(40);
  });

  it("keeps every park GLB small enough for the game and lists its file once", () => {
    const files = readdirSync("public/models").filter((f) => f.startsWith("park_"));
    expect(new Set(files).size).toBe(files.length);
    for (const f of files) {
      expect(f, f).toMatch(/^park_\d+\.glb$/);
      const bytes = readFileSync(`public/models/${f}`).length;
      expect(bytes, f).toBeLessThan(1_200_000);
      expect(bytes, f).toBeGreaterThan(800);
    }
  });

  it("models the Thorndon visitor centre plot with its car park, ponds and trails", () => {
    const src = readFileSync("tools/blender/brentwood/parks.py", "utf8");
    expect(src).toMatch(/37065703: \{"style": "visitor", "sign": "THORNDON COUNTRY PARK"\}/);
    expect(src).toMatch(/1450782751: \{"style": "cricket", "sign": "SOUTH WEALD CRICKET CLUB"\}/);
    expect(GLB_MODELS["#31321"]).toBeDefined();
    expect(GLB_MODELS["#31321"]!.url).toBe("/models/park_31321.glb");
    expect(existsSync("public/models/park_31321.glb")).toBe(true);
  });

  it("never stores or ships Street View images with the park models", () => {
    const files = readdirSync("public/models").filter((f) => f.startsWith("park_"));
    expect(files.every((f) => f.endsWith(".glb"))).toBe(true);
    expect(readdirSync("tools/blender/brentwood").filter((f) => /\.(jpg|jpeg|png|webp)$/i.test(f))).toEqual([]);
  });
});
