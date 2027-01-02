// Cycle lanes: which streets of a tile can have them, what they cost and whom they serve. They are
// bought one tile at a time, and make the town more attractive as the services in council.ts do.
// Pure TypeScript: no React, no map imports.
import type { CityData } from "./data";
import { tileIdAt, type TileId } from "./grid";
import { packedRoads } from "./packTile";
import { ROAD_HALF_M } from "./signals";
import { KX, KY, type LL } from "./traffic";

export const CYCLING = {
  pricePerM: 10, // pounds for each metre of street, paid once
  points: 8, // attractiveness when every resident lives near lanes
};

/** Width of a lane, which runs outside the edge of the road on both sides. */
export const LANE_M = 1.4;
const SIGN_GAP_M = 45; // between the bicycles painted on a lane
const LEAST_M = 50; // less street than this is no use to a cyclist
/** Roads too fast for a cycle lane at the kerb. Motorways and slip roads have no name on the map. */
export const FAST = /bypass|arterial|motorway/i;

export interface Street {
  cls: number;
  line: LL[];
}
type Road = Street & { name?: string };
type Land = Pick<CityData, "roads" | "land">;

const metres = (a: LL, b: LL) => Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY);
export const lengthOf = (streets: Street[]) =>
  streets.reduce(
    (sum, { line }) =>
      sum + line.reduce((n, p, i) => n + (i ? metres(line[i - 1] as LL, p) : 0), 0),
    0,
  );

/** Main roads and named streets. A tile with hardly any of those has its lanes on the small ones. */
function choose(roads: Road[]): Street[] {
  const named = roads.filter((r) => r.cls < 2 && r.name && !FAST.test(r.name));
  if (lengthOf(named) >= LEAST_M) return named;
  const small = roads.filter((r) => r.cls === 1 || r.cls === 2);
  return lengthOf(small) >= LEAST_M ? small : [];
}

/** The roads of the old town by tile. They are one file, so each is cut where it leaves a tile. */
const cut = new WeakMap<CityData["roads"], Map<TileId, Road[]>>();
function oldRoads(roads: CityData["roads"]): Map<TileId, Road[]> {
  let byTile = cut.get(roads);
  if (byTile) return byTile;
  byTile = new Map();
  for (const r of roads) {
    let at: TileId | null = null;
    let run: LL[] = [];
    for (let i = 1; i < r.line.length; i++) {
      const a = r.line[i - 1] as LL;
      const b = r.line[i] as LL;
      const id = tileIdAt([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]);
      if (id && id === at) {
        run.push(b);
        continue;
      }
      at = id;
      run = [a, b];
      if (id) byTile.set(id, [...(byTile.get(id) ?? []), { ...r, line: run }]);
    }
  }
  cut.set(roads, byTile);
  return byTile;
}

const chosen = new WeakMap<object, Street[]>(); // by loaded tile
/** The streets of a tile that cycle lanes run along. None until the tile has loaded. */
export function laneStreets(data: Land, id: TileId): Street[] {
  const tile = data.land.get(id);
  if (!tile) return [];
  let streets = chosen.get(tile);
  if (!streets) {
    streets = choose([...(oldRoads(data.roads).get(id) ?? []), ...packedRoads(tile)]);
    chosen.set(tile, streets);
  }
  return streets;
}

/** Lanes cost the same whenever they are built. */
export const lanesPrice = (metres: number) => Math.round((metres * CYCLING.pricePerM) / 50) * 50;

export interface LaneOffer {
  id: TileId;
  metres: number;
  price: number;
  people: number; // who could live there now
}
/** The player's tiles that can still get cycle lanes, those with the most people first. */
export function laneOffers(
  data: Land,
  tiles: ReadonlySet<TileId>,
  lanes: ReadonlySet<TileId>,
  homesOn: ReadonlyMap<TileId, number>,
): LaneOffer[] {
  return [...tiles]
    .filter((id) => !lanes.has(id))
    .flatMap((id) => {
      const metres = lengthOf(laneStreets(data, id));
      return metres
        ? [{ id, metres, price: lanesPrice(metres), people: homesOn.get(id) ?? 0 }]
        : [];
    })
    .sort((a, b) => b.people - a.people || a.price - b.price || a.id.localeCompare(b.id));
}

/** Where bicycles are painted on the lanes, and the way they face in degrees from north. */
export function laneSigns(streets: Street[]): { c: LL; turn: number }[] {
  const out: { c: LL; turn: number }[] = [];
  for (const { cls, line } of streets) {
    const side = (ROAD_HALF_M[cls] ?? 1.5) + LANE_M / 2;
    let next = Math.min(SIGN_GAP_M, lengthOf([{ cls, line }])) / 2;
    for (let i = 1; i < line.length; i++) {
      const a = line[i - 1] as LL;
      const b = line[i] as LL;
      const len = metres(a, b);
      const ux = ((b[0] - a[0]) * KX) / len;
      const uy = ((b[1] - a[1]) * KY) / len;
      for (; next < len; next += SIGN_GAP_M)
        // On the left going one way, and on the left coming back.
        for (const way of [1, -1])
          out.push({
            c: [
              a[0] + (ux * next - uy * side * way) / KX,
              a[1] + (uy * next + ux * side * way) / KY,
            ],
            turn: (Math.atan2(ux * way, uy * way) * 180) / Math.PI,
          });
      next -= len;
    }
  }
  return out;
}
