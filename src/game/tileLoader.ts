// Fetches map tiles and decides which ones are near enough to draw in full.
// No React, no map imports.
import { tileCentre, type TileId } from "./grid";
import type { Plot } from "./rules";
import { KX, KY, type LL } from "./traffic";

export interface TileData {
  area: string;
  roads: [cls: number, line: LL[], name?: string][];
  rail: LL[][];
  water: LL[][];
  plots: Plot[];
  street?: {
    stops?: [number, number, string][];
    signals?: LL[];
    lamps?: LL[];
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

export async function fetchTile(id: TileId): Promise<TileData> {
  const res = await fetch(`/data/tiles/${id}.json`);
  if (!res.ok) throw new Error(`Could not load map tile ${id}`);
  return (await res.json()) as TileData;
}

/** Fetches tiles together, trying each a few times. Rejects if any cannot be had. */
export async function fetchTiles(
  ids: TileId[],
  get = fetchTile,
  pauseMs = 800,
): Promise<[TileId, TileData][]> {
  const patient = async (id: TileId): Promise<[TileId, TileData]> => {
    for (let attempt = 1; ; attempt++) {
      try {
        return [id, await get(id)];
      } catch (err) {
        if (attempt >= 3) throw err;
        await new Promise((r) => setTimeout(r, pauseMs * attempt));
      }
    }
  };
  return Promise.all(ids.map(patient));
}
