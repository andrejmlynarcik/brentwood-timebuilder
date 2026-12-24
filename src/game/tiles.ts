// What is inside each map tile, for its price and the preview before buying.
// Pure TypeScript: no React, no map imports.
import { allBusStops } from "./buses";
import type { CityData } from "./data";
import { tileIdAt, type TileId } from "./grid";
import { plotCost, plotIncomePerDay, plotPeople } from "./rules";

export interface TileInfo {
  id: TileId;
  name: string; // its main road, or a side street when another tile has that one
  area: string;
  plots: number;
  homes: number;
  shops: number;
  landmarks: number;
  people: number;
  value: number; // cost of building everything in it
  rentPerDay: number; // once everything in it is built
  shopArea: number; // m²
  stops: number;
  station: string | null;
}

const NAMES: Record<TileId, string> = { "13_9": "High Street west", "14_9": "High Street east" };
const LABELLED_ROAD_CLASS = 2; // paths do not give a tile its name

export function tileInfos(data: Omit<CityData, "tiles">): Map<TileId, TileInfo> {
  const out = new Map<TileId, TileInfo>();
  const roads = new Map<TileId, Map<string, number>>();
  const at = (c: [number, number]): TileInfo | null => {
    const id = tileIdAt(c);
    if (!id) return null;
    let t = out.get(id);
    if (!t) {
      t = {
        id,
        name: "Countryside",
        area: "Brentwood",
        plots: 0,
        homes: 0,
        shops: 0,
        landmarks: 0,
        people: 0,
        value: 0,
        rentPerDay: 0,
        shopArea: 0,
        stops: 0,
        station: null,
      };
      out.set(id, t);
    }
    return t;
  };
  for (const p of data.plots) {
    const t = at(p.c);
    if (!t) continue;
    t.plots++;
    if (p.k === "home") t.homes++;
    if (p.k === "landmark") t.landmarks++;
    if (p.k === "shop") {
      t.shops++;
      t.shopArea += p.a;
    }
    t.people += plotPeople(p);
    t.value += plotCost(p);
    t.rentPerDay += plotIncomePerDay(p);
  }
  for (const r of data.roads)
    for (const c of r.line) {
      const t = at(c);
      if (!t || !r.name || r.cls > LABELLED_ROAD_CLASS) continue;
      const names = roads.get(t.id) ?? new Map<string, number>();
      names.set(r.name, (names.get(r.name) ?? 0) + 1);
      roads.set(t.id, names);
    }
  for (const s of allBusStops(data.street)) {
    const t = at(s.c);
    if (t) t.stops++;
  }
  if (data.street.station) {
    const t = at(data.street.station.c);
    if (t) t.station = data.street.station.name;
  }
  // Fullest tiles choose first, so a long road names one tile and its others go by a side street.
  const taken = new Set(Object.values(NAMES));
  for (const t of [...out.values()].sort((a, b) => b.plots - a.plots)) {
    const names = [...(roads.get(t.id) ?? [])].sort((a, b) => b[1] - a[1]).map(([n]) => n);
    t.name = NAMES[t.id] ?? names.find((n) => !taken.has(n)) ?? names[0] ?? t.name;
    taken.add(t.name);
  }
  return out;
}
