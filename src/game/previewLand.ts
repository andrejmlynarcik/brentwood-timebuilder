// Map tiles the player is only looking at while all land is shown. They are kept apart from the
// game's data, so nothing here can reach the save, the prices or the income, and only the tiles
// near the view are held, because a phone has no room for the whole map.
// No React, no map imports.
import type { TileId } from "./grid";
import type { PackedTile } from "./packTile";
import { fetchPacked, fetchTiles } from "./tileLoader";

const TELL_MS = 300; // tiles that arrive together are drawn together
const RETRY_MS = 5000;

export interface PreviewLand {
  get: (id: TileId) => PackedTile | undefined;
  /** Holds these tiles and forgets all others, fetching what is missing. */
  want: (ids: Iterable<TileId>) => void;
}

export function previewLand(
  onArrive: () => void,
  fetchOne: (id: TileId) => Promise<PackedTile> = fetchPacked,
): PreviewLand {
  const held = new Map<TileId, PackedTile>();
  const busy = new Set<TileId>();
  let wanted = new Set<TileId>();
  let telling: ReturnType<typeof setTimeout> | null = null;

  const arrived = (id: TileId, tile: PackedTile) => {
    busy.delete(id);
    if (!wanted.has(id)) return; // the player has moved on
    held.set(id, tile);
    telling ??= setTimeout(() => {
      telling = null;
      onArrive();
    }, TELL_MS);
  };
  const load = (id: TileId) => {
    busy.add(id);
    fetchTiles([id], fetchOne).then(
      ([got]) => got && arrived(...got),
      () =>
        setTimeout(() => {
          busy.delete(id);
          if (wanted.has(id)) load(id);
        }, RETRY_MS),
    );
  };

  return {
    get: (id) => held.get(id),
    want: (ids) => {
      wanted = new Set(ids);
      for (const id of held.keys()) if (!wanted.has(id)) held.delete(id);
      for (const id of wanted) if (!held.has(id) && !busy.has(id)) load(id);
    },
  };
}
