// Fetches map tiles and decides which ones are near enough to draw in full.
// No React, no map imports.
import { tileCentre, tilesIn, type Bounds, type TileId } from "./grid";
import { CITY } from "./city";
import { withDealer } from "./dealers";
import { withFood } from "./food";
import { withFuel } from "./fuel";
import { withGarage } from "./garages";
import { withWaste } from "./waste";
import { withLandmark } from "./landmarks";
import { packTile } from "./packTile";
import { withBoat } from "./boats";
import { withName } from "./plotNames";
import { withPub } from "./pubs";
import type { DrawnPlot } from "./rules";
import { KX, KY, type LL } from "./traffic";
import { fetchWarm } from "./warmCity";

export interface TileData {
  /** Where the street lamps stand, once the tile is drawn. */
  lamps?: LL[];
  area: string;
  roads: [cls: number, line: LL[], name?: string][];
  rail: LL[][];
  water: LL[][];
  plots: DrawnPlot[];
  street?: {
    stops?: [number, number, string][];
    signals?: LL[];
    lamps?: LL[]; // the few that the map data records, for lampPlanner.ts
    platforms?: { ref: string; roof: number; g: LL[] }[];
    station?: { c: LL; name: string; line: string };
  };
}

/** Tiles with buildings drawn at once. A phone cannot draw every town the player owns. */
export const MAX_TILES = 25;
const CLOSE_ZOOM = 15.3; // from here in, the view holds fewer tiles
const CLOSE_TILES = 12;
export const tilesAtZoom = (zoom: number) => (zoom >= CLOSE_ZOOM ? CLOSE_TILES : MAX_TILES);
/** A drawn tile is only swapped for one at least this much nearer, so panning does not flicker. */
const STICK_M = 250;

const metres = (a: LL, b: LL) => Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY);

/** The open tiles to draw: those nearest the middle of the view, favouring any already drawn. */
export function pickTiles(
  open: ReadonlySet<TileId>,
  centre: LL,
  shown: ReadonlySet<TileId>,
  max = MAX_TILES,
): TileId[] {
  return [...open]
    .map((id) => ({ id, d: metres(tileCentre(id), centre) - (shown.has(id) ? STICK_M : 0) }))
    .sort((a, b) => a.d - b.d || (a.id < b.id ? -1 : 1))
    .slice(0, max)
    .map((t) => t.id);
}

/** Tiles of ground kept drawn past each edge of the view, so a short pan needs no redraw. */
const MARGIN = 2;

/**
 * The open tiles whose ground (roads, water, green space) is drawn: those in view and a margin
 * round them. Returns null while the tiles drawn now still fill the view.
 */
export function pickGround(
  open: ReadonlySet<TileId>,
  view: Bounds,
  shown: ReadonlySet<TileId>,
): Set<TileId> | null {
  const ofMine = (margin: number) => tilesIn(view, margin).filter((id) => open.has(id));
  if (ofMine(0).every((id) => shown.has(id))) return null;
  return new Set(ofMine(MARGIN));
}

export async function fetchTile(id: TileId): Promise<TileData> {
  const res = await fetchWarm(`/${CITY.data}/tiles/${id}.json`);
  if (!res.ok) throw new Error(`Could not load map tile ${id}`);
  const tile = (await res.json()) as TileData;
  return {
    ...tile,
    plots: tile.plots.map((p) =>
      withLandmark(
        withFood(
          withFuel(
            withDealer(withWaste(withGarage(withBoat(withPub(withName(p)))))),
          ),
        ),
      ),
    ),
  };
}

export const fetchPacked = async (id: TileId) => packTile(await fetchTile(id));

const AT_ONCE = 24; // more would pile up in memory before they are packed

/** Fetches tiles, trying each a few times. Rejects if any cannot be had. */
export async function fetchTiles<T>(
  ids: TileId[],
  get: (id: TileId) => Promise<T>,
  pauseMs = 800,
): Promise<[TileId, T][]> {
  const patient = async (id: TileId): Promise<[TileId, T]> => {
    for (let attempt = 1; ; attempt++) {
      try {
        return [id, await get(id)];
      } catch (err) {
        if (attempt >= 3) throw err;
        await new Promise((r) => setTimeout(r, pauseMs * attempt));
      }
    }
  };
  const out: [TileId, T][] = [];
  let next = 0;
  const work = async () => {
    for (let i = next++; i < ids.length; i = next++) out[i] = await patient(ids[i] as TileId);
  };
  await Promise.all(Array.from({ length: Math.min(AT_ONCE, ids.length) }, work));
  return out;
}
