// Writes public/data/tiles/index.json: what each map tile holds, so that tiles can be priced and
// previewed without loading them. Run after tiles.py, and after any change to costs or rents.
// Usage: bun tools/osm/index.ts
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { BUS_STOPS } from "../../src/game/buses";
import { streetFrom, type RawStreet } from "../../src/game/data";
import { CITY, ofCity } from "../../src/game/city";
import { withDealer } from "../../src/game/dealers";
import { withFood } from "../../src/game/food";
import { withFuel } from "../../src/game/fuel";
import { withGarage } from "../../src/game/garages";
import { withWaste } from "../../src/game/waste";
import { withBoat } from "../../src/game/boats";
import { withPub } from "../../src/game/pubs";
import { tileColRow, tileIdAt } from "../../src/game/grid";
import { landmarkById, withLandmark } from "../../src/game/landmarks";
import { plotCost, plotIncomePerDay, plotPeople, type Plot } from "../../src/game/rules";
import { withName } from "../../src/game/plotNames";
import { EMPTY_STREET, KX, KY } from "../../src/game/traffic";
import type { TileInfo } from "../../src/game/tiles";

type LL = [number, number];
interface TileFile {
  area: string;
  roads: [number, LL[], string?][];
  plots: Plot[];
  street?: { stops?: [number, number, string][]; station?: { name: string } };
}

const DIR = `public/${CITY.data}/tiles`;
const read = <T>(path: string) => JSON.parse(readFileSync(path, "utf8")) as T;
// Only Brentwood has an old town outside its tiles.
const OLD_TOWN = CITY.id === "brentwood";
const base = OLD_TOWN
  ? read<{ roads: TileFile["roads"]; plots: Omit<Plot, "id">[] }>("public/data/brentwood.json")
  : { roads: [], plots: [] };
const street = OLD_TOWN
  ? streetFrom(read<RawStreet>("public/data/brentwood-street.json"))
  : EMPTY_STREET;
const { nextId, tiles: before = [] } = read<{ nextId: number; tiles?: TileInfo[] }>(
  `${DIR}/index.json`,
);

const inTile = <T>(items: T[], at: (t: T) => LL) => {
  const out = new Map<string, T[]>();
  for (const x of items) {
    const id = tileIdAt(at(x)) ?? "";
    out.set(id, [...(out.get(id) ?? []), x]);
  }
  return out;
};
const basePlots = inTile(
  base.plots.map((p, id) =>
    withFood(
      withFuel(
        withDealer(
          withWaste(withGarage(withPub({ ...p, id, h: landmarkById(p.lm)?.height ?? p.h }))),
        ),
      ),
    ),
  ),
  (p) => p.c,
);
// The old town's street file lacks some stops that its bus lines use.
const near = (a: LL, b: LL) => Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY) < 5;
const inFile = (id: string) => read<TileFile>(`${DIR}/${id}.json`).street?.stops ?? [];
const stopsIn = (id: string) => {
  const found = [
    ...(streetStops.get(id) ?? []).map((s) => s.c),
    ...inFile(id).map(([lon, lat]): LL => [lon, lat]),
  ];
  const lines = (lineStops.get(id) ?? []).filter((s) => !found.some((c) => near(c, s.c)));
  return found.length + lines.length;
};
const streetStops = inTile(street.stops, (s) => s.c);
const lineStops = inTile([...BUS_STOPS.values()], (s) => s.c);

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
      const len = Math.hypot((b[0] - a[0]) * KX, (b[1] - a[1]) * KY);
      m.set(name, (m.get(name) ?? 0) + len * ([3, 1, 0.5][cls] ?? 0));
    }
  }
};
addRoads(base.roads);

const files = readdirSync(DIR)
  .filter((f) => /^-?\d+_-?\d+\.json$/.test(f))
  .map((f) => f.slice(0, -5))
  .sort((a, b) => {
    const [ac, ar] = tileColRow(a);
    const [bc, br] = tileColRow(b);
    return ar - br || ac - bc;
  });
const money = (n: number) => Math.round(n * 100) / 100;
const tiles = files.map((id): TileInfo => {
  const file = read<TileFile>(`${DIR}/${id}.json`);
  addRoads(file.roads, id);
  const plots = [
    ...(basePlots.get(id) ?? []),
    ...file.plots.map((p) =>
      withLandmark(
        withFood(
          withFuel(
            withDealer(withWaste(withGarage(withBoat(withPub(withName(p)))))),
          ),
        ),
      ),
    ),
  ];
  const count = (k: Plot["k"]) => plots.filter((p) => p.k === k).length;
  const sum = (f: (p: Plot) => number) => plots.reduce((n, p) => n + f(p), 0);
  return {
    id,
    name: "",
    area: file.area,
    plots: plots.length,
    homes: count("home"),
    shops: count("shop"),
    landmarks: count("landmark"),
    people: sum(plotPeople),
    value: sum(plotCost),
    rentPerDay: money(sum(plotIncomePerDay)),
    shopArea: sum((p) => (p.k === "shop" ? p.a : 0)),
    stops: stopsIn(id),
    station:
      file.street?.station?.name ??
      (street.station && tileIdAt(street.station.c) === id ? street.station.name : null),
  };
});
// A tile keeps the name it had, since players know it by that. Fullest tiles choose first, so a long road names one tile and its others go by a side street.
const NAMES = ofCity<Record<string, string>>({
  london: { "13_9": "Charing Cross", "14_9": "The Strand" },
  brentwood: { "13_9": "High Street west", "14_9": "High Street east" },
  bratislava: { "8_14": "Michalská", "9_14": "Hlavné námestie" },
});
const known = new Map(before.map((t) => [t.id, t.name]));
const taken = new Set(
  Object.entries(NAMES).map(
    ([, name]) => `${ofCity({ brentwood: "Brentwood", london: "London", bratislava: "Staré Mesto" })} ${name}`,
  ),
);
for (const t of tiles) if (known.has(t.id)) taken.add(`${t.area} ${known.get(t.id)}`);
for (const t of [...tiles].sort((a, b) => b.plots - a.plots)) {
  const names = [...(roadNames.get(t.id) ?? [])].sort((a, b) => b[1] - a[1]).map(([n]) => n);
  const free = names.find((n) => !taken.has(`${t.area} ${n}`));
  t.name = NAMES[t.id] ?? known.get(t.id) ?? free ?? names[0] ?? `${t.area} countryside`;
  taken.add(`${t.area} ${t.name}`);
}
writeFileSync(`${DIR}/index.json`, JSON.stringify({ nextId, tiles }));
console.log(`${tiles.length} tiles, ${tiles.reduce((n, t) => n + t.plots, 0)} plots`);
