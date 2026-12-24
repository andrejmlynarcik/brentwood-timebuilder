// Fetches map tiles and decides which ones to keep in memory. No React, no map imports.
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

/** Tiles drawn at once. A phone cannot hold every building from Harold Hill to Billericay. */
export const MAX_TILES = 25;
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

export interface TileStore {
  /** The tile's data, from memory when it is there. Rejects if it cannot be downloaded. */
  load: (id: TileId) => Promise<TileData>;
}

/** Keeps the most recently used tiles, and never downloads one twice at the same time. */
export function createTileStore(
  fetchTile: (id: TileId) => Promise<TileData> = download,
  keep = MAX_TILES * 2,
): TileStore {
  const held = new Map<TileId, Promise<TileData>>();
  return {
    load(id) {
      const tile = held.get(id) ?? fetchTile(id);
      held.delete(id);
      held.set(id, tile); // latest last
      // A failed download is forgotten, so that the next look tries again.
      tile.catch(() => held.get(id) === tile && held.delete(id));
      for (const old of held.keys()) {
        if (held.size <= keep) break;
        held.delete(old);
      }
      return tile;
    },
  };
}

async function download(id: TileId): Promise<TileData> {
  const res = await fetch(`/data/tiles/${id}.json`);
  if (!res.ok) throw new Error(`Could not load map tile ${id}`);
  return (await res.json()) as TileData;
}
