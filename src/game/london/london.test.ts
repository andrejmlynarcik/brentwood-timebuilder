// London is chosen as the city before anything else loads, so this file has it to itself.
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";
import type { TileData } from "../tileLoader";
import type { TileInfo } from "../tiles";

vi.hoisted(() => {
  process.env["CITY"] = "london";
});
import { BUS_ROUTES, BUS_STOPS, busPlans, tilesOfStops } from "../buses";
import { carParksIn, type CarParkFile } from "../carParks";
import { CITY } from "../city";
import { tradeOf } from "../economy";
import { GLB_MODELS, glbModelFor } from "../glbModels";
import { WASTE_PLOTS, withWaste } from "../waste";
import { buildGraph, networkFrom, type RawNetwork } from "../traffic";
import { neighbours, tileIdAt, type TileId } from "../grid";
import { LANDMARKS, TOWN_FACTS, withLandmark } from "../landmarks";
import { repeats, twins } from "../landmarkRules";
import { PHOTOS } from "../media";
import { LONDON_LANDMARKS } from "./landmarks";
import { LONDON_MODELS } from "./models";

const read = <T>(f: string) => JSON.parse(readFileSync(`public/data/london/${f}.json`, "utf8")) as T;
const dir = "public/data/london/tiles";
const files = readdirSync(dir)
  .filter((f) => /^-?\d+_\d+\.json$/.test(f))
  .map((f) => ({
    tile: f.slice(0, -5),
    data: JSON.parse(readFileSync(`${dir}/${f}`, "utf8")) as TileData,
  }));
const plots = new Map(
  files.flatMap(({ tile, data }) => data.plots.map((p) => [p.id, { ...p, tile }] as const)),
);

interface Glb {
  nodes: { name?: string }[];
  materials: { name?: string }[];
  meshes: { primitives: { indices?: number; attributes: { POSITION: number } }[] }[];
  accessors: { count: number }[];
  extensionsUsed?: string[];
  extensionsRequired?: string[];
}
const glbJson = (url: string): Glb => {
  const b = readFileSync(`public${url}`);
  expect(b.toString("ascii", 0, 4), url).toBe("glTF");
  const len = b.readUInt32LE(12);
  return JSON.parse(b.toString("utf8", 20, 20 + len)) as Glb;
};
const glbTriangles = (g: Glb) =>
  g.meshes.reduce(
    (n, m) => n + m.primitives.reduce((k, p) => k + (g.accessors[p.indices ?? p.attributes.POSITION]?.count ?? 0) / 3, 0),
    0,
  );

describe("London", () => {
  it("is the city being played here, with its own save", () => {
    expect(CITY.id).toBe("london");
    expect(CITY.data).toBe("data/london");
    expect(CITY.saveKey).toBe("build-london-v1");
    expect(CITY.hand).toBe(1);
    expect(CITY.startTiles.every((t) => existsSync(`${dir}/${t}.json`))).toBe(true);
  });

  it("has a tile for every square of its grid, so no land is left as a gap, and all can be reached", () => {
    const have = new Set(files.map((f) => f.tile));
    expect(files).toHaveLength(580);
    for (let c = CITY.grid.first[0]; c <= CITY.grid.last[0]; c++)
      for (let r = CITY.grid.first[1]; r <= CITY.grid.last[1]; r++) expect(have.has(`${c}_${r}`), `${c}_${r}`).toBe(true);
    const left = new Set(files.map((f) => f.tile));
    const next = [...CITY.startTiles];
    for (let t = next.pop(); t; t = next.pop()) if (left.delete(t)) next.push(...neighbours(t));
    expect([...left]).toEqual([]);
    const { tiles } = read<{ tiles: TileInfo[] }>("tiles/index");
    expect(tiles).toHaveLength(580);
  });

  it("has real plots on every tile, each with its own id, and the map has roads and rail", () => {
    const all = files.flatMap((f) => f.data.plots);
    expect(all.length).toBeGreaterThan(200_000);
    expect(all.filter((p) => p.id < 2_000_000)).toEqual([]);
    expect(plots.size).toBe(all.length);
    expect(all.filter((p) => p.k === "landmark")).toEqual([]); // landmarks are placed on load by withLandmark
    const net = read<{ roads: unknown[]; signals: unknown[] }>("network");
    expect(net.roads.length).toBeGreaterThan(40_000);
    expect(net.signals.length).toBeGreaterThan(4_000);
    expect(files.some(({ data }) => data.rail.length > 0)).toBe(true);
    expect(files.some(({ data }) => (data.street?.stops?.length ?? 0) > 0 || data.street?.station)).toBe(true);
  });

  it("has its landmarks on real plots, each with a model, a story and a photo of its own", () => {
    expect(LANDMARKS).toEqual(LONDON_LANDMARKS);
    expect(LANDMARKS).toHaveLength(100);
    expect(new Set(LANDMARKS.map((l) => l.id)).size).toBe(LANDMARKS.length);
    expect(repeats(LONDON_LANDMARKS.map((l) => l.plot))).toEqual([]);
    for (const l of LONDON_LANDMARKS) {
      const p = plots.get(l.plot);
      expect(p?.c, l.name).toEqual(l.at);
      expect(p?.tile, l.name).toBe(tileIdAt(l.at));
      expect(withLandmark(p!), l.name).toMatchObject({ k: "landmark", lm: l.id });
      const m = glbModelFor(withLandmark(p!));
      expect(m, l.name).toBeDefined();
      expect(existsSync(`public${m!.url}`), `${l.name}: ${m!.url}`).toBe(true);
    }
    const at = TOWN_FACTS.map((f) => f.at);
    expect(at.length).toBeGreaterThanOrEqual(10);
    expect(at).toEqual([...at].sort((a, b) => a - b));
    expect(new Set(TOWN_FACTS.map((f) => f.title)).size).toBe(TOWN_FACTS.length);
  });

  it("shows a picture of every landmark, with its credit, and never the same one twice", () => {
    for (const l of LANDMARKS) {
      const photo = PHOTOS[l.id];
      expect(photo, `${l.name} needs a photo in london/photos.ts`).toBeDefined();
      expect(photo?.credit, l.name).toMatch(/, (CC BY|CC0|Public domain)/);
      expect(photo?.page, l.name).toMatch(/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/);
      expect(existsSync(`src/assets/places/london/${l.id}.jpg`), l.name).toBe(true);
      expect(readFileSync(`src/assets/places/london/${l.id}.jpg`).length, l.name).toBeGreaterThan(5_000);
    }
    expect(Object.keys(PHOTOS).sort()).toEqual(LANDMARKS.map((l) => l.id).sort());
    expect(repeats(Object.values(PHOTOS).map((p) => p.page))).toEqual([]);
    expect(repeats(Object.values(PHOTOS).map((p) => p.url))).toEqual([]);
  });

  it("has no landmark twice", () => {
    expect(twins(LANDMARKS)).toEqual([]);
    const models = LANDMARKS.map((l) => readFileSync(`public${GLB_MODELS[l.id]?.url}`, "base64"));
    expect(repeats(models)).toEqual([]);
  });

  it("counts its landmarks in the list of tiles", () => {
    const { tiles } = read<{ tiles: TileInfo[] }>("tiles/index");
    const listed = tiles.reduce((n, t) => n + (t.landmarks ?? 0), 0);
    expect(listed).toBe(LANDMARKS.length);
    const counts = new Map<string, number>();
    for (const l of LANDMARKS) counts.set(tileIdAt(l.at) as TileId, (counts.get(tileIdAt(l.at) as TileId) ?? 0) + 1);
    expect(new Map(tiles.filter((t) => t.landmarks).map((t) => [t.id, t.landmarks] as const))).toEqual(counts);
  });

  it("has a file for every model, standing on its plot, and every model is reachable in the game", () => {
    expect(Object.keys(LONDON_MODELS).filter((k) => !k.startsWith("#")).sort()).toEqual(LANDMARKS.map((l) => l.id).sort());
    // 294 public buildings (including Greenwich's university courts and high street), pubs and
    // theatres, the five named London parks (Hyde Park, The Regent's Park, Kensington Gardens,
    // Hampstead Heath and Victoria Park), and the 362 hand-built buildings along the main roads
    // of the City of London.
    expect(Object.keys(LONDON_MODELS).filter((k) => k.startsWith("#"))).toHaveLength(661);
    for (const [key, m] of Object.entries(GLB_MODELS)) {
      expect(existsSync(`public${m.url}`), m.url).toBe(true);
      expect(m.url, key).toMatch(/^\/models\/lo_(pub_|tavern_|th_|park_|city_)?[a-z0-9]+\.glb$/);
      // 8-10 Moorgate (key #2158518) is one model over plots 2158518 and 2158520, so it stands at
      // the centroid of the two plots, not at the centre of the first alone.
      if (key === "#2158518")
        expect(Math.hypot((m.at[0] - plots.get(2158518)!.c[0]) * 69300, (m.at[1] - plots.get(2158518)!.c[1]) * 110540), key).toBeLessThan(20);
      else if (key.startsWith("#")) expect(plots.get(Number(key.slice(1)))?.c, key).toEqual(m.at);
    }
    const landmarkPlot = new Map(LONDON_LANDMARKS.map((l) => [l.id, l.plot]));
    for (const [key, m] of Object.entries(LONDON_MODELS)) {
      const plot = plots.get(key.startsWith("#") ? Number(key.slice(1)) : (landmarkPlot.get(key) ?? -1));
      expect(plot, key).toBeDefined();
      expect(glbModelFor(withLandmark(plot!)), key).toBe(m);
    }
  });

  it("has waste and recycling companies that can be bought and run", () => {
    expect(WASTE_PLOTS).toHaveLength(4);
    for (const id of WASTE_PLOTS) {
      const p = withWaste(plots.get(id)!);
      expect(p.waste, String(id)).toBe(true);
      expect(p.k, String(id)).toBe("generic");
      expect(tradeOf(p), String(id)).toBe("waste");
      expect(LONDON_LANDMARKS.some((l) => l.plot === id), String(id)).toBe(false);
    }
  });

  it("models London's hospitals, health centres and government buildings on their own plots", () => {
    const pubs = Object.entries(GLB_MODELS).filter(([k, m]) => k.startsWith("#") && m.url.includes("/lo_pub_"));
    expect(pubs).toHaveLength(143);
    for (const [key, m] of pubs) {
      const id = Number(key.slice(1));
      const p = plots.get(id);
      expect(p, key).toBeDefined();
      expect(m.url, key).toBe(`/models/lo_pub_${id}.glb`);
      expect(m.at, key).toEqual(p!.c);
      expect(m.rotation, key).toBe(0);
      expect(glbModelFor(withLandmark(p!)), key).toBe(m);
      expect(existsSync(`public${m.url}`), key).toBe(true);
    }
    // the biggest hospitals, courts, departments, town halls and stations of the map are all in the list
    for (const id of [2019005, 2061251, 2111841, 2189086, 2142910, 2118450, 2118510, 2118021, 2054031, 2164943, 2125819, 2164915]) {
      const m = GLB_MODELS[`#${id}`];
      expect(m?.url, String(id)).toBe(`/models/lo_pub_${id}.glb`);
      expect(glbModelFor(plots.get(id)!), String(id)).toBe(m);
    }
  });


  it("models the buildings along the City of London's main roads on their own plots", () => {
    const city = Object.entries(GLB_MODELS).filter(
      ([k, m]) => k.startsWith("#") && m.url.includes("/lo_city_"),
    );
    expect(city).toHaveLength(362);
    for (const [key, m] of city) {
      const id = Number(key.slice(1));
      const p = plots.get(id);
      expect(p, key).toBeDefined();
      expect(m.url, key).toBe(`/models/lo_city_${id}.glb`);
      expect(m.at, key).toEqual(p!.c);
      expect(m.rotation, key).toBe(0);
      expect(existsSync(`public${m.url}`), key).toBe(true);
      expect(glbModelFor(withLandmark(p!)), key).toBe(m);
    }
  });

  it("models all 21 Thames bridges at their bridge centres, turned along the river crossings", () => {
    // every road, rail and foot crossing of the Thames inside the London tiles, west to east
    const bridges = [
      "hammersmithbridge", "putneybridge", "fulhamrailwaybridge", "wandsworthbridge", "cremornebridge",
      "batterseabridge", "albertbridge", "chelseabridge", "grosvenorbridge", "vauxhallbridge", "lambethbridge",
      "westminsterbridge", "hungerfordbridge", "waterloobridge", "blackfriarsbridge", "blackfriarsrailwaybridge",
      "millenniumbridge", "southwarkbridge", "cannonstreetrailwaybridge", "londonbridge", "towerbridge",
    ];
    expect(Object.keys(LONDON_MODELS).filter((id) => bridges.includes(id))).toHaveLength(21);
    for (const id of bridges) {
      const m = LONDON_MODELS[id]!;
      const l = LONDON_LANDMARKS.find((x) => x.id === id)!;
      expect(m, id).toBeDefined();
      // Grosvenor and Blackfriars Railway run almost due north across the river (0.5°)
      expect(Math.abs(m.rotation), id).toBeGreaterThanOrEqual(0.4);
      expect(Math.abs(m.rotation), id).toBeLessThanOrEqual(180);
      // the bridge centre (where the model stands) is on the river between the two banks
      expect(m.at[0], id).toBeGreaterThan(-0.236);
      expect(m.at[0], id).toBeLessThan(-0.06);
      expect(m.at[1], id).toBeGreaterThan(51.462);
      expect(m.at[1], id).toBeLessThan(51.52);
      // the landmark's card sits on the riverside plot that opens it, within reach of its bridge
      expect(plots.has(l.plot), id).toBe(true);
    }
    // the new ones are in order west to east along the river
    const x = bridges.map((id) => LONDON_MODELS[id]!.at[0]);
    expect(x).toEqual([...x].sort((a, b) => a - b));
    // bridge centres are the OSM bridge-way midpoints, not points well off the crossing
    // (these four were more than 80 m off before the Street View review)
    expect(LONDON_MODELS["millenniumbridge"]!.at[1]).toBeGreaterThan(51.5094);
    expect(LONDON_MODELS["waterloobridge"]!.at[1]).toBeGreaterThan(51.5078);
    expect(LONDON_MODELS["southwarkbridge"]!.at[1]).toBeGreaterThan(51.5086);
    expect(LONDON_MODELS["chelseabridge"]!.at[0]).toBeLessThan(-0.149);
    expect(LONDON_MODELS["cannonstreetrailwaybridge"]!.at[1]).toBeLessThan(51.5078);
    for (const id of Object.keys(LONDON_MODELS)) if (!bridges.includes(id)) expect(LONDON_MODELS[id]!.rotation, id).toBe(0);
  });

  it("keeps the reserved bay of Bratislava's tile 8_5 out of London's tile of the same name", () => {
    const file = read<CarParkFile>("carparks");
    expect(file["8_5"]!.rows.length).toBeGreaterThan(3); // the row that Bratislava reserves a bay in
    expect(carParksIn(file, "8_5").reserved).toEqual([]);
  });

  it("runs real TfL bus routes with red double-deckers over stops and roads that fit the map", () => {
    expect(BUS_ROUTES.map((r) => r.no)).toEqual(["8", "9", "11", "14", "15", "19", "23", "24", "38", "148", "453"]);
    expect(BUS_STOPS.size).toBeGreaterThan(400);
    for (const [code, stop] of BUS_STOPS) {
      expect(stop.c[0], `${code} ${stop.name}`).toBeGreaterThanOrEqual(-0.236);
      expect(stop.c[0], `${code} ${stop.name}`).toBeLessThanOrEqual(-0.004);
      expect(stop.c[1], `${code} ${stop.name}`).toBeGreaterThanOrEqual(51.462);
      expect(stop.c[1], `${code} ${stop.name}`).toBeLessThanOrEqual(51.559);
      expect(stop.name.length, code).toBeGreaterThan(1);
    }
    const net = read<RawNetwork>("network");
    for (const r of BUS_ROUTES) {
      expect(r.operator, r.no).toBe("London Buses");
      expect(r.doubleDecker, r.no).toBe(true);
      expect(r.buses, r.no).toBeGreaterThanOrEqual(3);
      expect(r.trips.length, r.no).toBeGreaterThanOrEqual(1);
      for (const trip of r.trips) {
        const known = trip.filter((c) => c && BUS_STOPS.has(c));
        expect(known.length, r.no).toBeGreaterThan(15);
        expect(trip.length, r.no).toBeGreaterThanOrEqual(known.length);
      }
      expect(tilesOfStops(r).length, r.no).toBeGreaterThan(0);
      expect((net.drives as Record<string, unknown[]>)[r.no]?.length, `${r.no} drives`).toBe(r.trips.length);
    }
    // every trip is planned once over the shipped drives, so buses really run on these lines
    const plans = busPlans(buildGraph(networkFrom(net)), net.drives ?? {}, BUS_ROUTES);
    expect(plans.map((p) => p.route.no)).toEqual(BUS_ROUTES.map((r) => r.no));
    for (const p of plans) {
      expect(p.trips.length, p.route.no).toBeGreaterThanOrEqual(1);
      for (const t of p.trips) expect(t.halts.length, p.route.no).toBeGreaterThan(10);
    }
  }, 30_000);

  it("models 8-10 Moorgate with its reception lobby and the ten pubs round it", () => {
    // 8-10 Moorgate: one model over plots 2158518 and 2158520, at the centroid of both
    const mo = LONDON_MODELS["#2158518"]!;
    expect(mo.url).toBe("/models/lo_moorgate.glb");
    const g = glbJson(mo.url);
    const nodes = g.nodes.map((n) => n.name);
    const mats = g.materials.map((m) => m.name);
    expect(nodes).toContain("lo_moorgate");
    expect(nodes).toContain("MoorgateLobbyInterior");
    expect(mats).toContain("LO_EnterGlass");
    expect(mats).toContain("LO_EnterGlow");
    expect(mats).toContain("LOI_ExitGlass");
    expect(mats).toContain("LOI_ExitGlow");
    // the lobby has a camera view in the game
    const layer = readFileSync("src/components/game/glbLayer.ts", "utf8");
    expect(layer).toMatch(/2158518:\s*\{\s*eye:\s*\[[^\]]+\],\s*target:\s*\[[^\]]+\],\s*yaw:/);
    // the ten nearby pubs, each on its own plot, with its own model and name
    const pubs = [2158516, 2158477, 2158614, 2158566, 2158491, 2158602, 2158632, 2158731, 2152015, 2151937];
    const names = readFileSync("src/game/plotNames.ts", "utf8");
    for (const id of pubs) {
      const m = LONDON_MODELS[`#${id}`];
      expect(m?.url, String(id)).toBe(`/models/lo_tavern_${id}.glb`);
      expect(plots.get(id)?.c, String(id)).toEqual(m!.at);
      expect(existsSync(`public${m!.url}`), String(id)).toBe(true);
      expect(names, String(id)).toContain(`${id}: "`);
    }
  });

  it("models London's theatres, one building for each theatre plot of its own", () => {
    const th = Object.entries(GLB_MODELS).filter(([k, m]) => k.startsWith("#") && m.url.includes("/lo_th_"));
    expect(th).toHaveLength(140);
    for (const [key, m] of th) {
      const id = key.slice(1);
      expect(m.url, key).toBe(`/models/lo_th_${id}.glb`);
      expect(m.at, key).toEqual(plots.get(Number(id))!.c);
      expect(m.rotation, key).toBe(0);
      expect(existsSync(`public${m.url}`), key).toBe(true);
    }
    // famous houses on their own plots, and the Drury Lane landmark keyed by its name
    for (const id of [2126084, 2119177, 2102360, 2118827, 2118827, 2191077, 2126196, 2143968]) {
      expect(GLB_MODELS[`#${id}`]?.url, String(id)).toBe(`/models/lo_th_${id}.glb`);
    }
    expect(LANDMARKS.some((l) => l.id === "theatreroyaldrurylane")).toBe(true);
    expect(LONDON_MODELS["theatreroyaldrurylane"]).toMatchObject({
      url: "/models/lo_theatreroyaldrurylane.glb",
      at: plots.get(2126479)!.c,
    });
  });

  it("gives the four great London playhouses enterable interiors with doors and camera views", () => {
    const layer = readFileSync("src/components/game/glbLayer.ts", "utf8");
    const expectInterior = (id: string, node: string, plot: number, ext: string) => {
      const g = glbJson(LONDON_MODELS[id]!.url);
      const nodes = g.nodes.map((n) => n.name);
      const mats = g.materials.map((m) => m.name);
      expect(nodes, id).toContain(ext);
      expect(nodes, id).toContain(node);
      expect(mats, id).toContain("LO_EnterGlass");
      expect(mats, id).toContain("LO_EnterGlow");
      expect(mats, id).toContain("LOI_ExitGlass");
      expect(mats, id).toContain("LOI_ExitGlow");
      expect(layer).toMatch(new RegExp(`${plot}:\\s*\\{\\s*eye:\\s*\\[[^\\]]+\\],\\s*target:\\s*\\[[^\\]]+\\],\\s*yaw:`));
    };
    expectInterior("royaloperahouse", "RoyalOperaHouseInterior", 2126346, "lo_royaloperahouse");
    expectInterior("nationaltheatre", "OlivierInterior", 2134123, "lo_nationaltheatre");
    expectInterior("globe", "GlobeInterior", 2151768, "lo_globe");
    expectInterior("theatreroyaldrurylane", "DruryLaneInterior", 2126479, "lo_theatreroyaldrurylane");
  });

  it("compresses every model with meshopt, and keeps the Sky Garden interior and its doors", () => {
    for (const [id, m] of Object.entries(GLB_MODELS)) {
      const g = glbJson(m.url);
      expect(g.extensionsUsed ?? [], id).toContain("EXT_meshopt_compression");
      expect(glbTriangles(g), id).toBeGreaterThan(20);
    }
    const sky = glbJson(LONDON_MODELS["skygarden"]!.url);
    const nodes = sky.nodes.map((n) => n.name);
    const mats = sky.materials.map((m) => m.name);
    expect(nodes).toContain("lo_skygarden");
    expect(nodes).toContain("SkyGardenInterior");
    expect(mats).toContain("LO_EnterGlass");
    expect(mats).toContain("LOI_ExitGlass");
    expect(mats).toContain("LOI_ExitGlow");
    // the interior cutaway has a camera entry in glbLayer.ts
    const layer = readFileSync("src/components/game/glbLayer.ts", "utf8");
    expect(layer).toMatch(/2165028:\s*\{\s*eye:\s*\[[^\]]+\],\s*target:\s*\[[^\]]+\],\s*yaw:/);
  });
});
