// Writes public/data/tiles/index.json: what each map tile holds, so that tiles can be priced and
// previewed without loading them. Run after tiles.py, and after any change to costs or rents.
// Usage: bun tools/osm/index.ts
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { tileCentre, tileColRow, tileIdAt } from "../../src/game/grid";
import { landmarkById } from "../../src/game/landmarks";
import { plotCost, plotIncomePerDay, plotPeople, type Plot } from "../../src/game/rules";

type LL = [number, number];
interface TileFile {
  area: string;
  roads: [number, LL[], string?][];
  plots: Plot[];
  street?: { stops?: unknown[]; station?: { name: string } };
}

const DIR = "public/data/tiles";
const read = <T>(path: string) => JSON.parse(readFileSync(path, "utf8")) as T;
const base = read<{ roads: TileFile["roads"]; plots: Omit<Plot, "id">[] }>(
  "public/data/brentwood.json",
);
const street = read<{ stops: [number, number, string][]; station: { c: LL; name: string } }>(
  "public/data/brentwood-street.json",
);
const { nextId } = read<{ nextId: number }>(`${DIR}/index.json`);

const inTile = <T>(items: T[], at: (t: T) => LL) => {
  const out = new Map<string, T[]>();
  for (const x of items) {
    const id = tileIdAt(at(x)) ?? "";
    out.set(id, [...(out.get(id) ?? []), x]);
  }
  return out;
};
const basePlots = inTile(
  base.plots.map((p, id) => ({ ...p, id, h: landmarkById(p.lm)?.height ?? p.h })),
  (p) => p.c,
);
const baseStops = inTile(street.stops, (s) => [s[0], s[1]]);

/** Metres of each named road in each tile, bigger roads counting for more. */
const roadNames = new Map<string, Map<string, number>>();
const addRoads = (roads: TileFile["roads"], only?: string) => {
  for (const [cls, line, name] of roads) {
    if (!name || cls > 2) continue;
    for (let i = 1; i < line.length; i++) {
      const a = line[i - 1] as LL;
      const b = line[i] as LL;
      const id = only ?? tileIdAt([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]);
      if (!id) continue;
      const m = roadNames.get(id) ?? new Map<string, number>();
      roadNames.set(id, m);
      const len = Math.hypot((b[0] - a[0]) * 69200, (b[1] - a[1]) * 110540);
      m.set(name, (m.get(name) ?? 0) + len * ([3, 1, 0.5][cls] ?? 0));
    }
  }
};
addRoads(base.roads);

const files = readdirSync(DIR)
  .filter((f) => /^\d+_\d+\.json$/.test(f))
  .map((f) => f.slice(0, -5))
  .sort((a, b) => {
    const [ac, ar] = tileColRow(a);
    const [bc, br] = tileColRow(b);
    return ar - br || ac - bc;
  });
const money = (n: number) => Math.round(n * 100) / 100;
const tiles = files.map((id) => {
  const file = read<TileFile>(`${DIR}/${id}.json`);
  addRoads(file.roads, id);
  const plots = [...(basePlots.get(id) ?? []), ...file.plots];
  const count = (k: Plot["k"]) => plots.filter((p) => p.k === k).length;
  const sum = (f: (p: Plot) => number) => plots.reduce((n, p) => n + f(p), 0);
  const road = [...(roadNames.get(id) ?? [])].sort((a, b) => b[1] - a[1])[0]?.[0];
  return {
    id,
    c: tileCentre(id),
    name: road ?? `${file.area} countryside`,
    area: file.area,
    plots: plots.length,
    homes: count("home"),
    shops: count("shop"),
    landmarks: count("landmark"),
    people: sum(plotPeople),
    value: sum(plotCost),
    rentPerDay: money(sum(plotIncomePerDay)),
    shopArea: sum((p) => (p.k === "shop" ? p.a : 0)),
    stops: (baseStops.get(id)?.length ?? 0) + (file.street?.stops?.length ?? 0),
    station:
      file.street?.station?.name ??
      (tileIdAt(street.station.c) === id ? street.station.name : null),
  };
});
writeFileSync(`${DIR}/index.json`, JSON.stringify({ nextId, tiles }));
console.log(`${tiles.length} tiles, ${tiles.reduce((n, t) => n + t.plots, 0)} plots`);
