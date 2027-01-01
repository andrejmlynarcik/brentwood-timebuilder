// Checks the hand-built park GLBs (tools/blender/brentwood/parks.py) against the park plots
// they stand on: every built park model is registered, exists on disk and is anchored at its plot.
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { GLB_MODELS, GLB_PLOT_ALIASES } from "./glbModels";
import { LONDON_MODELS } from "./london/models";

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
const readParkPlots = (folder: string) => {
  const out = new Map<number, Plot>();
  const idx = JSON.parse(readFileSync(`${folder}/index.json`, "utf8")) as { tiles: { id: string }[] };
  for (const t of idx.tiles) {
    const d = JSON.parse(readFileSync(`${folder}/${t.id}.json`, "utf8")) as { plots?: Plot[] };
    for (const p of d.plots ?? []) if (p.k === "park") out.set(p.id, p);
  }
  return out;
};
const londonPlots = readParkPlots("public/data/london/tiles");

// Named multi-plot parks of the other Brentwood-area councils (one GLB per park at its main plot).
const COUNCIL_PARKS: Record<string, { main: number; plots: number[] }> = {
  "Harrow Lodge Park": { main: 76392, plots: [76392, 81536, 81776, 70230, 87220] },
  "Bedfords Park": { main: 74342, plots: [74342, 79304, 74251, 79312, 74359] },
  "Havering Country Park": { main: 62466, plots: [62466, 66204, 66259] },
  "Hornchurch Country Park": { main: 85066, plots: [85066, 89186, 142419, 85087] },
  "Little Belhus Country Park": { main: 143256, plots: [143256, 143273, 109681, 143237] },
  "Barrack Wood": { main: 29760, plots: [29760, 30738, 30750] },
  "Hutton Country Park": { main: 41862, plots: [41862, 42088, 41384] },
  "Dagnam Park": { main: 20778, plots: [20778, 19536, 20734] },
  "Cely Woods": { main: 143046, plots: [143046, 142665, 100909] },
  "Pages Wood": { main: 20903, plots: [20903, 20882, 20904] },
  "Harold Court Woods": { main: 21046, plots: [21046, 21873, 20977] },
  "Tyler's Common": { main: 21839, plots: [21839, 22267, 22222] },
  "Hainault Forest": { main: 140038, plots: [140038, 140046, 54900] },
};

// The top five London parks inside the available London tiles, one GLB per park at its main plot.
const LONDON_PARKS: Record<string, { main: number; plots: number[] }> = {
  "Kensington Gardens": { main: 2062831, plots: [2062831, 2070121, 2070061, 2062855] },
  "Hyde Park": { main: 2078105, plots: [2078105, 2086873, 2078142, 2086919] },
  "Hampstead Heath": { main: 2082394, plots: [2082394, 2090576, 2098888, 2074120] },
  "The Regent's Park": { main: 2088618, plots: [2088618, 2096444, 2088677, 2096505] },
  "Victoria Park": { main: 2214049, plots: [2214049, 2197766, 2206745, 2206872] },
};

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

  it("models the named parks of the other Brentwood-area councils, one GLB per park at its main plot", () => {
    for (const [name, { main, plots: members }] of Object.entries(COUNCIL_PARKS)) {
      const m = GLB_MODELS[`#${main}`];
      expect(m, name).toBeDefined();
      expect(m!.url, name).toBe(`/models/park_${main}.glb`);
      expect(existsSync(`public${m!.url}`), m!.url).toBe(true);
      const p = plots.get(main);
      expect(p, `${name} main plot ${main}`).toBeDefined();
      expect(Math.abs(m!.at[0] - p!.c[0]), name).toBeLessThan(1e-5);
      expect(Math.abs(m!.at[1] - p!.c[1]), name).toBeLessThan(1e-5);
      for (const id of members) {
        if (id === main) continue;
        expect(GLB_PLOT_ALIASES[id], `${name} alias ${id}`).toBe(main);
      }
    }
  });

  it("keeps the Billericay-batch models for Norsey Wood and Mill Meadows rather than drawing them twice", () => {
    expect(GLB_MODELS["#53768"]!.url).toBe("/models/btp_53768.glb");
    expect(GLB_MODELS["#51232"]!.url).toBe("/models/btp_51232.glb");
    expect(existsSync("public/models/park_53768.glb")).toBe(false);
    expect(existsSync("public/models/park_51232.glb")).toBe(false);
  });

  it("models the top five London parks inside the London tiles, one GLB per park at its main plot", () => {
    for (const [name, { main, plots: members }] of Object.entries(LONDON_PARKS)) {
      const m = LONDON_MODELS[`#${main}`];
      expect(m, name).toBeDefined();
      expect(m!.url, name).toBe(`/models/lo_park_${main}.glb`);
      expect(existsSync(`public${m!.url}`), m!.url).toBe(true);
      const p = londonPlots.get(main);
      expect(p, `${name} main plot ${main}`).toBeDefined();
      expect(Math.abs(m!.at[0] - p!.c[0]), name).toBeLessThan(1e-5);
      expect(Math.abs(m!.at[1] - p!.c[1]), name).toBeLessThan(1e-5);
      for (const id of members) {
        if (id === main) continue;
        expect(GLB_PLOT_ALIASES[id], `${name} alias ${id}`).toBe(main);
      }
      const bytes = readFileSync(`public${m!.url}`).length;
      expect(bytes, name).toBeGreaterThan(50_000);
      expect(bytes, name).toBeLessThan(2_000_000);
    }
    expect(Object.keys(LONDON_PARKS)).toHaveLength(5);
  });

  it("never stores or ships Street View images with the park models", () => {
    const files = readdirSync("public/models").filter((f) => f.startsWith("park_"));
    expect(files.every((f) => f.endsWith(".glb"))).toBe(true);
    expect(readdirSync("tools/blender/brentwood").filter((f) => /\.(jpg|jpeg|png|webp)$/i.test(f))).toEqual([]);
  });
});
