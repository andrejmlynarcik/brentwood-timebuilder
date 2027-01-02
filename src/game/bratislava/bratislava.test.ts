// Bratislava is chosen as the city before anything else loads, so this file has it to itself.
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";
import type { TileData } from "../tileLoader";
import type { TileInfo } from "../tiles";

vi.hoisted(() => {
  process.env["CITY"] = "bratislava";
});
import { CITY } from "../city";
import { tradeOf } from "../economy";
import { withFood } from "../food";
import { CLUBS, clubOf, realLevel } from "../football";
import { neighbours, tileIdAt } from "../grid";
import { GLB_MODELS, glbModelFor } from "../glbModels";
import { LANDMARKS, TOWN_FACTS, withLandmark } from "../landmarks";
import { distToSegment, isInside } from "../lampPlanner";
import { lampsIn, type PackedLamps } from "../lamps";
import { LEAGUES } from "../leagues";
import { PHOTOS } from "../media";
import { PARKED } from "../parked";
import { KX, KY, buildGraph, networkFrom, roadsNear, type LL, type RawNetwork } from "../traffic";
import { repeats, twins } from "../landmarkRules";
import { BRATISLAVA_LANDMARKS } from "./landmarks";
import { BRATISLAVA_MODELS } from "./models";
import {
  BLOCK_PUBS,
  BRATISLAVA_BAKERIES,
  BRATISLAVA_DEALERS,
  BRATISLAVA_DRIVES,
  BRATISLAVA_FUEL,
  BRATISLAVA_GARAGES,
  BRATISLAVA_NAMES,
  BRATISLAVA_PUBS,
  BRATISLAVA_WASTE,
} from "./places";
import { withWaste } from "../waste";

const dir = "public/data/bratislava/tiles";
const files = readdirSync(dir)
  .filter((f) => /^-?\d+_\d+\.json$/.test(f))
  .map((f) => ({
    tile: f.slice(0, -5),
    data: JSON.parse(readFileSync(`${dir}/${f}`, "utf8")) as TileData,
  }));
const plots = new Map(
  files.flatMap(({ tile, data }) => data.plots.map((p) => [p.id, { ...p, tile }] as const)),
);
const roads = files.flatMap((f) => f.data.roads);

describe("Bratislava", () => {
  it("is the city being played here", () => {
    expect(CITY.id).toBe("bratislava");
    expect(CITY.startTiles.every((t) => existsSync(`${dir}/${t}.json`))).toBe(true);
  });

  it("has a tile for every square of its grid, so no land is left as a gap", () => {
    const have = new Set(files.map((f) => f.tile));
    for (let c = CITY.grid.first[0]; c <= CITY.grid.last[0]; c++)
      for (let r = CITY.grid.first[1]; r <= CITY.grid.last[1]; r++) expect(have.has(`${c}_${r}`), `${c}_${r}`).toBe(true);
  });

  it("has real buildings on every tile, each with its own id, and land that can all be reached", () => {
    const all = files.flatMap((f) => f.data.plots);
    expect(all.filter((p) => !(p.id >= 1_000_000))).toEqual([]);
    expect(plots.size).toBe(all.length);
    for (const { tile, data } of files) {
      const homes = data.plots.filter((p) => p.k !== "park" && p.k !== "small");
      const shapes = new Set(homes.map((p) => `${p.a} ${p.g.length}`));
      if (homes.length > 20) expect(shapes.size, tile).toBeGreaterThan(homes.length / 5);
    }
    const left = new Set(files.map((f) => f.tile));
    const next = [...CITY.startTiles];
    for (let t = next.pop(); t; t = next.pop()) if (left.delete(t)) next.push(...neighbours(t));
    expect([...left]).toEqual([]);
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

  it("shows a picture of every landmark, with its credit, and never the same one twice", () => {
    for (const l of LANDMARKS) {
      expect(PHOTOS[l.id], `${l.name} needs a photo in photos.ts`).toBeDefined();
      expect(PHOTOS[l.id]?.credit, l.name).toMatch(/, (CC BY|CC0|Public domain)/);
    }
    expect(Object.keys(PHOTOS).filter((id) => !LANDMARKS.some((l) => l.id === id))).toEqual([]);
    expect(repeats(Object.values(PHOTOS).map((p) => p.page))).toEqual([]);
    expect(repeats(Object.values(PHOTOS).map((p) => p.url))).toEqual([]);
  });

  it("has no landmark twice", () => {
    expect(twins(LANDMARKS)).toEqual([]);
    expect(repeats(BRATISLAVA_LANDMARKS.map((l) => l.plot))).toEqual([]);
    const models = LANDMARKS.map((l) => readFileSync(`public${GLB_MODELS[l.id]?.url}`, "base64"));
    expect(repeats(models)).toEqual([]);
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
    // Every model must be reachable from the plot it stands on, or the game never shows it:
    // landmark models by landmark id (withLandmark sets lm), every other one by "#<plot id>".
    const landmarkPlot = new Map(BRATISLAVA_LANDMARKS.map((l) => [l.id, l.plot]));
    for (const [key, m] of Object.entries(BRATISLAVA_MODELS)) {
      const plot = plots.get(
        key.startsWith("#") ? Number(key.slice(1)) : (landmarkPlot.get(key) ?? -1),
      );
      expect(plot, key).toBeDefined();
      expect(glbModelFor(withLandmark(plot!)), key).toBe(m);
    }
  });

  it("keeps main roads clear of buildings", () => {
    // Only what really has the road below or through it.
    const allowed = new Set([
      1008351,
      1008355,
      1008356, // the UFO, and what stands under the ramps of its bridge
      1015279, // a passage over Mamateyova
    ]);
    const buildings = [...plots.values()]
      .filter((p) => p.k !== "park" && !allowed.has(p.id))
      .map((p) => {
        const [xs, ys] = [p.g.map((c) => c[0]), p.g.map((c) => c[1])];
        return {
          ...p,
          x0: Math.min(...xs),
          x1: Math.max(...xs),
          y0: Math.min(...ys),
          y1: Math.max(...ys),
        };
      });
    // Sorted into squares of about 80 m, because every road against every building takes too long.
    const cell = (v: number) => Math.floor(v * 1000);
    const squares = new Map<string, typeof buildings>();
    const covered = (x0: number, x1: number, y0: number, y1: number) => {
      const keys: string[] = [];
      for (let x = cell(x0); x <= cell(x1); x++)
        for (let y = cell(y0); y <= cell(y1); y++) keys.push(`${x} ${y}`);
      return keys;
    };
    for (const p of buildings)
      for (const k of covered(p.x0, p.x1, p.y0, p.y1))
        squares.set(k, [...(squares.get(k) ?? []), p]);
    const blocked = new Set<number>();
    for (const [cls, line] of roads) {
      if (cls !== 0) continue;
      for (const [i, b] of line.slice(1).entries()) {
        const a = line[i] as LL;
        const near = new Set(
          covered(
            Math.min(a[0], b[0]),
            Math.max(a[0], b[0]),
            Math.min(a[1], b[1]),
            Math.max(a[1], b[1]),
          ).flatMap((k) => squares.get(k) ?? []),
        );
        const steps = Math.ceil(Math.hypot((b[0] - a[0]) * KX, (b[1] - a[1]) * KY) / 3);
        for (const p of near)
          for (let n = 0; n <= steps; n++) {
            const t = n / steps;
            if (isInside([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], p.g))
              blocked.add(p.id);
          }
      }
    }
    expect([...blocked]).toEqual([]);
  });

  it("has every business on a plot, only one on each, and each with a model", () => {
    const tables = [BRATISLAVA_PUBS, BLOCK_PUBS, BRATISLAVA_GARAGES, BRATISLAVA_DEALERS, BRATISLAVA_WASTE];
    const food = [BRATISLAVA_DRIVES, BRATISLAVA_BAKERIES];
    const ids = [...tables, BRATISLAVA_FUEL, ...food].flatMap((t) => Object.keys(t));
    expect(new Set(ids).size).toBe(ids.length);
    for (const id of ids) expect(GLB_MODELS[`#${id}`], id).toBeDefined();
    for (const id of [...ids, ...Object.keys(BRATISLAVA_NAMES)])
      expect(plots.has(Number(id)), id).toBe(true);
    const landmarks = new Set(BRATISLAVA_LANDMARKS.map((l) => String(l.plot)));
    expect(ids.filter((id) => landmarks.has(id))).toEqual([]);
  });

  it("has a model for every school and nursery in Petržalka", () => {
    const schools = [...plots.values()].filter(
      (p) =>
        p.k !== "park" &&
        p.c[1] < 48.1325 &&
        /materská škol|škôlka|základná škol|\bzš |gymnázi|spojená škola|stredná|akadémia (dudova|imricha)/i.test(
          BRATISLAVA_NAMES[p.id] ?? p.n ?? "",
        ),
    );
    expect(schools.length).toBeGreaterThan(20);
    for (const p of schools) expect(GLB_MODELS[`#${p.id}`], p.n).toBeDefined();
  });

  it("has a model for every named school, nursery and university building in the west boroughs", () => {
    const schools = [...plots.values()].filter((p) => {
      const name = BRATISLAVA_NAMES[p.id] ?? p.n ?? "";
      return (
        p.k !== "park" &&
        p.c[0] > 16.975 &&
        p.c[0] < 17.078 &&
        p.c[1] > 48.139 &&
        p.c[1] < 48.204 &&
        !/autoškola|ústredná knižnica/i.test(name) &&
        /škol|gymnáz|univerzit|fakult|internát|akadémi|vedecký park|matersk|základn|kolej|konzervat|spojená|stredná|centrum pre nukleárne|inštitút nanotechnológií|faculty|študentský domov|atriov/i.test(
          name,
        )
      );
    });
    expect(schools.length).toBeGreaterThan(20);
    for (const p of schools) expect(GLB_MODELS[`#${p.id}`], p.n).toBeDefined();
  });

  it("has a model for every school, nursery and university building in Centrum, Nivy, Ruzinov and the east", () => {
    const list = readFileSync("tools/blender/bratislava/east_schools_list.py", "utf8");
    const ids = [...list.matchAll(/^ {4}(\d+): \(/gm)].map((m) => Number(m[1]));
    expect(ids.length).toBe(188);
    for (const id of ids) {
      expect(plots.has(id), String(id)).toBe(true);
      expect(GLB_MODELS[`#${id}`], String(id)).toBeDefined();
    }
  });

  it("models Slnecnice's public services and objects on their plots", () => {
    const buildings = [1011873, 1011874, 1011879, 1011875, 1011876, 1011883, 1010032, 1011851, 1011863, 1011869, 1010028, 1011847, 1011867, 1010015, 1011812, 1011880, 1011859, 1011885, 1011887, 1011892, 1011871, 1011844, 1011855, 1011868, 1010034, 1011866];
    const objects = [1011840, 1011807, 1011822, 1011820, 1011815, 1009994];
    for (const id of [...buildings, ...objects]) {
      expect(plots.has(id), String(id)).toBe(true);
      const model = GLB_MODELS[`#${id}`];
      expect(model?.url, String(id)).toBe(`/models/ba_${id}.glb`);
      expect(model?.at, String(id)).toEqual(plots.get(id)!.c);
      const file = readFileSync(`public/models/ba_${id}.glb`);
      const g = JSON.parse(file.subarray(20, 20 + file.readUInt32LE(12)).toString("utf8")) as {
        extensionsUsed?: string[];
      };
      expect(g.extensionsUsed ?? [], String(id)).toContain("EXT_meshopt_compression");
    }
    const names = readFileSync("src/game/bratislava/places.ts", "utf8");
    for (const word of ["Sinsay, Kukkonia", "Parkovací dom Slnečnice", "Green Pharma", "Cukráreň Rím", "Konn Coffee & Food Bar"])
      expect(names, word).toContain(word);
  });

  it("has the remaining Bratislava football stadiums on their grounds", () => {
    for (const id of [1051589, 1015210, 1026872, 1040540, 1005188]) {
      expect(plots.has(id), String(id)).toBe(true);
      const model = GLB_MODELS[`#${id}`];
      expect(model, String(id)).toBeDefined();
      expect(existsSync(`public${model!.url}`), String(id)).toBe(true);
    }
  });

  it("models every building around Castle and Parliament, all of Bory and every hospital listed", () => {
    const file = readFileSync("tools/blender/bratislava/nearby_lists.py", "utf8");
    const list = (name: string) => {
      const start = file.indexOf(`${name} = [`);
      const end = file.indexOf("\n]", start);
      return file
        .slice(start, end)
        .split("\n")
        .filter((line) => /^\s{4}\d/.test(line))
        .flatMap((line) => [...line.matchAll(/\d+/g)].map((x) => Number(x[0])));
    };
    const castle = list("CASTLE");
    const bory = list("BORY");
    const hospitals = list("HOSPITALS");
    expect(castle).toHaveLength(119);
    expect(bory).toHaveLength(50);
    expect(hospitals).toHaveLength(63);
    for (const [name, ids] of [["castle", castle], ["Bory", bory], ["hospitals", hospitals]] as const)
      for (const id of ids) {
        expect(plots.has(id), `${name} ${id}`).toBe(true);
        expect(GLB_MODELS[`#${id}`], `${name} ${id}`).toBeDefined();
      }
  });

  it("models the main railway station, the other stations and the depots", () => {
    const station = GLB_MODELS["station"];
    expect(station?.url).toBe("/models/ba_station.glb");
    expect(existsSync("public/models/ba_station.glb")).toBe(true);
    for (const id of [1009669, 1005562, 1027692, 1020612, 1055857, 1056001, 1064013,
      1032323, 1069111, 1074597, 1074368, 1013686, 1003246, 1019425]) {
      expect(plots.has(id), String(id)).toBe(true);
      const model = GLB_MODELS[`#${id}`];
      expect(model, String(id)).toBeDefined();
      expect(existsSync(`public${model!.url}`), String(id)).toBe(true);
    }
  });

  it("models every building around Racianske myto, Trnavske myto and OC Central", () => {
    const file = readFileSync("tools/blender/bratislava/trnavska_list.py", "utf8");
    const start = file.indexOf("TRNAVSKA = [");
    const end = file.indexOf("\n]", start);
    const ids = file
      .slice(start, end)
      .split("\n")
      .filter((line) => /^\s{4}\d/.test(line))
      .flatMap((line) => [...line.matchAll(/\d+/g)].map((x) => Number(x[0])));
    expect(ids).toHaveLength(99);
    for (const id of ids) {
      expect(plots.has(id), String(id)).toBe(true);
      const model = GLB_MODELS[`#${id}`];
      expect(model, String(id)).toBeDefined();
      expect(existsSync(`public${model!.url}`), String(id)).toBe(true);
    }
    // OC Central itself already had a model before this batch.
    const central = GLB_MODELS["#1022103"];
    expect(central?.url).toBe("/models/ba_1022103.glb");
    expect(existsSync("public/models/ba_1022103.glb")).toBe(true);
  });

  it("models Safarikovo namestie, the Ministry of Interior, the Palace of Justice neighbourhood and the government institutions", () => {
    const file = readFileSync("tools/blender/bratislava/gov_lists.py", "utf8");
    const parse = (name: string) => {
      const start = file.indexOf(`${name} = [`);
      const end = file.indexOf("\n]", start);
      return file
        .slice(start, end)
        .split("\n")
        .filter((line) => /^\s{4}\d/.test(line))
        .flatMap((line) => [...line.matchAll(/\d+/g)].map((x) => Number(x[0])));
    };
    const saf = parse("SAFARIKOVO");
    const gov = parse("GOV_SK");
    expect(saf).toHaveLength(57);
    expect(gov).toHaveLength(92);
    for (const [name, ids] of [["Safarikovo", saf], ["government", gov]] as const)
      for (const id of ids) {
        expect(plots.has(id), `${name} ${id}`).toBe(true);
        const model = GLB_MODELS[`#${id}`];
        expect(model, `${name} ${id}`).toBeDefined();
        expect(existsSync(`public${model!.url}`), `${name} ${id}`).toBe(true);
      }
    // The university, ministry and the already-modelled Palace of Justice are the three anchors.
    for (const id of [1012640, 1012569, 1014673]) {
      const model = GLB_MODELS[`#${id}`];
      expect(model, String(id)).toBeDefined();
      expect(existsSync(`public${model!.url}`), String(id)).toBe(true);
    }
  });

  it("models Tyr?ovo n?mestie, the Einsteinova high-rises and the ?ustekova terrace slab", () => {
    // Landmarks: each has its own model, registered by landmark id.
    for (const id of ["tyrsovo", "ebc", "spectrum", "fuxova", "vodotika"]) {
      const model = GLB_MODELS[id];
      expect(model, id).toBeDefined();
      expect(existsSync(`public${model!.url}`), id).toBe(true);
    }
    // Ordinary hand-made models of the EBC block and the ?ustekova slab + terrace podium, keyed by plot id.
    for (const id of [1012453, 1012507, 1012524, 1014081, 1014084, 1014085, 1014086, 1014087]) {
      expect(plots.has(id), String(id)).toBe(true);
      const model = GLB_MODELS[`#${id}`];
      expect(model, String(id)).toBeDefined();
      expect(existsSync(`public${model!.url}`), String(id)).toBe(true);
    }
  });

  it("models the remaining roadside objects along Bratislava's main roads", () => {
    // Unmodelled non-residential roadside objects directly fronting a class-0 main road in every
    // Bratislava district: low garages, kiosks, shops, offices, services, civic buildings, the
    // Romanova parking deck, the Mamateyova passage and the set-back named buildings. Ordinary
    // family houses, concrete panel blocks and tiny outbuildings stay on the standard shader looks
    // as GAME_RULES.md requires.
    const ids = [
      1000031, 1000034, 1001452, 1001458, 1001461, 1001462, 1001463, 1003196, 1003286, 1003550, 1003793, 1003832,
      1005183, 1005211, 1005213, 1005358, 1005359, 1005360, 1005362, 1005428, 1005456, 1005555, 1005557, 1005571,
      1005575, 1005577, 1005580, 1005602, 1005646, 1005676, 1005693, 1005702, 1005703, 1005708, 1005790, 1005801,
      1005840, 1005880, 1007497, 1007498, 1007500, 1007502, 1007560, 1007888, 1007975, 1008032, 1008093, 1008200,
      1008201, 1008217, 1008272, 1008281, 1008282, 1008318, 1008358, 1010118, 1010119, 1010139, 1010142, 1010165,
      1010318, 1010338, 1010341, 1010422, 1010601, 1010617, 1010619, 1012044, 1012236, 1012237, 1012240, 1012287,
      1012288, 1012301, 1012350, 1012466, 1012505, 1013674, 1013740, 1013792, 1013794, 1013797, 1013816, 1013828,
      1013833, 1013838, 1013839, 1013841, 1013843, 1014050, 1014071, 1014090, 1014141, 1014156, 1014187, 1015206,
      1015208, 1015279, 1015293, 1015393, 1015429, 1015435, 1015494, 1015500, 1012529, 1014160, 1013677, 1013751,
      1013808, 1015285, 1015306, 1000027, 1001466, 1003804, 1003812, 1003823, 1003827, 1003828, 1003833, 1003190,
      1005682, 1005698, 1005791, 1005862, 1005239, 1005303, 1005454, 1005465, 1005470, 1005471, 1005567, 1008213,
      1008273, 1008316, 1007494, 1007495, 1007496, 1007579, 1007878, 1010693, 1010733, 1010749, 1010350, 1010353,
      1010394, 1010403, 1010425, 1010426, 1043243, 1043265, 1048996, 1049246, 1049248, 1049261, 1049263, 1049265,
      1049267, 1050087, 1050088, 1050101, 1050114, 1048477, 1048483, 1048485, 1048492, 1048499, 1063021, 1063128,
      1047343, 1047347, 1047420, 1047585, 1047586, 1047644, 1047651, 1047673, 1062408, 1044534, 1044539, 1061561,
      1044061, 1060683, 1060694, 1060122, 1063818, 1051737, 1064148, 1012814, 1013045, 1013081, 1013120, 1013154,
      1013155, 1013156, 1013168, 1013201, 1013238, 1013503, 1013508, 1019300, 1019597, 1019617, 1019872, 1019919,
      1019920, 1019922, 1014308, 1014385, 1014387, 1014404, 1014441, 1014443, 1014489, 1014494, 1014495, 1014497,
      1014515, 1014558, 1014766, 1014850, 1014883, 1020312, 1020374, 1020380, 1020385, 1020388, 1020400, 1020408,
      1020426, 1020524, 1020534, 1020536, 1020594, 1020606, 1020616, 1020617, 1020783, 1020893, 1021006, 1021053,
      1021054, 1021055, 1021057, 1021060, 1021063, 1021064, 1021065, 1021066, 1021068, 1021502, 1021503, 1021505,
      1015793, 1015799, 1015553, 1015554, 1015555, 1015606, 1021661, 1021681, 1021696, 1021697, 1021699, 1021712,
      1021723, 1021751, 1021766, 1021777, 1021788, 1021795, 1021804, 1021929, 1022387, 1022488, 1022517, 1022537,
      1022547, 1022607, 1022647, 1022692, 1022698, 1022699, 1022718, 1022762, 1022777, 1022779, 1022788, 1022811,
      1022812, 1022918, 1022932, 1022939, 1022940, 1023123, 1023132, 1023190, 1023356, 1023367, 1023388, 1023402,
      1023438, 1023580, 1023849, 1023852, 1055540, 1023856, 1023857, 1055547, 1055549, 1023859, 1055685, 1055704,
      1055800, 1024041, 1024058, 1024066, 1024087, 1024091, 1024129, 1024230, 1024660, 1024670, 1024680, 1024696,
      1024718, 1024766, 1024775, 1024784, 1024913, 1025117, 1025126, 1025147, 1025149, 1025156, 1025193, 1025272,
      1025293, 1025476, 1025833, 1025837, 1015902, 1026504, 1026582, 1027182, 1027346, 1027363, 1027367, 1027501,
      1027526, 1027698, 1027766, 1027777, 1027778, 1027799, 1027800, 1027854, 1069967, 1070167, 1028174, 1028334,
      1028342, 1028350, 1028382, 1028383, 1028384, 1028387, 1028393, 1028414, 1028989, 1029092, 1029296, 1029324,
      1029357, 1029371, 1029377, 1029420, 1029675, 1029676, 1029682, 1029704, 1029740, 1071739, 1072067, 1030129,
      1030214, 1030605, 1030608, 1030625, 1030634, 1030662, 1030675, 1030753, 1030761, 1030774, 1031247, 1031258,
      1031266, 1031286, 1031300, 1031453, 1031575, 1031596, 1031812, 1031872, 1031941, 1057190, 1032244, 1057197,
      1057275, 1057276, 1032753, 1033545, 1033571, 1033572, 1033800, 1033804, 1033808, 1033917, 1034527, 1034561,
      1035336, 1035486, 1035631, 1035803, 1035821, 1035826, 1057437, 1057493, 1037593, 1037635, 1037659, 1037665,
      1037687, 1038251, 1038612, 1038716, 1038738, 1038743, 1038744, 1038745, 1038749, 1038770, 1038776, 1038788,
      1038803, 1039030, 1039042, 1039045, 1039056, 1039282, 1039293, 1039359, 1039421, 1039442, 1057622, 1057705,
      1057711, 1057719, 1057722, 1040441, 1040444, 1040471, 1040476, 1040483, 1040490, 1040826, 1040852, 1040866,
      1041018, 1041885, 1041928, 1041957, 1041997, 1058066, 1058067, 1051778, 1051799, 1052246, 1065784, 1065793,
      1052956, 1052969, 1052972, 1052979, 1052998, 1053000, 1053109, 1053110, 1053441, 1053445, 1066804, 1066808,
      1053528, 1067009, 1067406, 1053782, 1053783, 1053784, 1053819, 1053944, 1053949, 1053952, 1067725, 1067726,
      1054191, 1054202, 1054209, 1000291, 1000511, 1000519, 1000963, 1001156, 1001170, 1001171, 1001594, 1002860,
      1003866, 1003886, 1003907, 1003946, 1004251, 1016178, 1016203, 1016209, 1016282, 1006154, 1006519, 1006579,
      1016806, 1016808, 1016828, 1008453, 1008480, 1008481, 1008891, 1008902, 1008916, 1008946, 1008952, 1009320,
      1009347, 1009365, 1009657, 1009658, 1009666, 1009741, 1009962, 1009964, 1009978, 1017875, 1010986, 1011055,
      1011072, 1011085, 1011142, 1011306, 1011383, 1011456, 1011789, 1018453, 1018513,
    ];
    expect(ids).toHaveLength(561);
    for (const id of ids) {
      expect(plots.has(id), String(id)).toBe(true);
      const model = GLB_MODELS[`#${id}`];
      expect(model, String(id)).toBeDefined();
      expect(model!.url, String(id)).toBe(`/models/ba_${id}.glb`);
      expect(existsSync(`public${model!.url}`), String(id)).toBe(true);
    }
  });

  it("has OLO and Špep waste companies that can be bought and run", () => {
    for (const id of Object.keys(BRATISLAVA_WASTE).map(Number)) {
      const p = withWaste(plots.get(id)!);
      expect(p.waste, String(id)).toBe(true);
      expect(p.k, String(id)).toBe("generic");
      expect(tradeOf(p), String(id)).toBe("waste");
      expect(GLB_MODELS[`#${id}`], String(id)).toBeDefined();
    }
    expect(glbModelFor(plots.get(1042099)!)?.url).toBe("/models/ba_1042099.glb");
  });

  it("has a bakery and drive-thrus that can be bought and run", () => {
    const [bakery] = Object.keys(BRATISLAVA_BAKERIES).map((id) => withFood(plots.get(Number(id))!));
    expect(bakery).toMatchObject({ k: "shop", n: "Petržalská pekáreň" });
    expect(tradeOf(bakery!)).toBe("bakery");
    for (const id of Object.keys(BRATISLAVA_DRIVES))
      expect(tradeOf(withFood(plots.get(Number(id))!)), id).toBe("drive");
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

describe("cars parked in Bratislava", () => {
  const read = (file: string) =>
    JSON.parse(readFileSync(`public/data/bratislava/${file}`, "utf8")) as unknown;
  const graph = buildGraph(networkFrom(read("network.json") as RawNetwork));
  const lamps = read("lamps.json") as PackedLamps;

  it.each(PARKED)("the $model stands clear of roads, buildings and lamps", ({ c, heading }) => {
    const a = (heading * Math.PI) / 180;
    const edge = [-2.6, 0, 2.6].flatMap((along) =>
      [-1.1, 1.1].map((across): LL => [
        Math.sin(a) * along + Math.cos(a) * across,
        Math.cos(a) * along - Math.sin(a) * across,
      ]),
    );
    const metres = (p: LL): LL => [(p[0] - c[0]) * KX, (p[1] - c[1]) * KY];
    const mid: LL = [(c[0] - graph.origin[0]) * KX, (c[1] - graph.origin[1]) * KY];
    const at = (i: number): LL => {
      const p = graph.pos[i] as LL;
      return [p[0] - mid[0], p[1] - mid[1]];
    };
    const roads = [...roadsNear(graph, mid, 40)];
    expect(roads.length).toBeGreaterThan(0);
    for (const [from, e] of roads)
      for (const p of edge) expect(distToSegment(p, at(from), at(e.to))).toBeGreaterThan(1.95);
    for (const { k, g } of plots.values())
      if (k !== "park" && Math.hypot(...metres(g[0] as LL)) < 200)
        for (const p of edge) expect(isInside(p, g.map(metres))).toBe(false);
    for (const lamp of lampsIn(lamps, tileIdAt(c) as string))
      expect(Math.hypot(...metres(lamp))).toBeGreaterThan(3.5);
  });
});

describe("insides of Bratislava's buildings", () => {
  it.each(["castle", "martin", "reduta", "museum", "botanicka", "zoo", "newtheatre"])(
    "%s keeps its inside and its doors",
    (name) => {
      const file = readFileSync(`public/models/ba_${name}.glb`);
      const { nodes, materials } = JSON.parse(
        file.subarray(20, 20 + file.readUInt32LE(12)).toString("utf8"),
      ) as Record<"nodes" | "materials", { name?: string }[]>;
      expect(nodes.some((n) => n.name?.endsWith("Interior"))).toBe(true);
      for (const door of ["EnterGlass", "ExitGlass"])
        expect(materials.some((m) => m.name?.endsWith(`_${door}`))).toBe(true);
    },
  );
  it("models Bratislava's theatres on their own plots and gives the new Slovak National Theatre a camera view", () => {
    const mods = readFileSync("src/game/bratislava/models.ts", "utf8");
    const plots = [1010770, 1033912, 1011165, 1012766, 1027621, 1010246, 1012918, 1012827, 1012794, 1013160, 1065123, 1015915];
    for (const id of plots) {
      expect(mods, String(id)).toContain(`"#${id}": at("${id}",`);
      const file = readFileSync(`public/models/ba_${id}.glb`);
      const g = JSON.parse(file.subarray(20, 20 + file.readUInt32LE(12)).toString("utf8")) as {
        extensionsUsed?: string[];
      };
      expect(g.extensionsUsed ?? [], String(id)).toContain("EXT_meshopt_compression");
      expect(file.length, String(id)).toBeGreaterThan(2000);
    }
    expect(mods).toContain('"newtheatre": at("newtheatre"');
    const layer = readFileSync("src/components/game/glbLayer.ts", "utf8");
    expect(layer).toMatch(/1014374:\s*\{\s*eye:\s*\[[^\]]+\],\s*target:\s*\[[^\]]+\],\s*yaw:/);
  });
});
