import { useCallback, useEffect, useRef, useState } from "react";
import { loadCity, withTiles, type CityData } from "./data";
import type { TileId } from "./grid";
import { savedTiles } from "./save";
import { packTile } from "./packTile";
import { fetchTile, fetchTiles } from "./tileLoader";

const RETRY_MS = 5000;
const fetchPacked = async (id: TileId) => packTile(await fetchTile(id));

/** The map: the old town and the player's saved land at first, then each tile as it is opened. */
export function useCity() {
  const [data, setData] = useState<CityData | null>(null);
  const [failed, setFailed] = useState(false);
  const asked = useRef(new Set<TileId>());
  const gone = useRef(false);

  useEffect(() => {
    gone.current = false;
    const start = async () => {
      const city = await loadCity();
      const loaded = await fetchTiles(savedTiles(city), fetchPacked);
      if (gone.current) return;
      for (const [id] of loaded) asked.current.add(id);
      setData(withTiles(city, loaded));
    };
    start().catch(() => setFailed(true));
    return () => {
      gone.current = true;
    };
  }, []);

  /** Loads these tiles unless that is done or under way, and keeps trying while offline. */
  const open = useCallback((ids: Iterable<TileId>) => {
    for (const id of ids) {
      if (asked.current.has(id)) continue;
      asked.current.add(id);
      const get = () => {
        if (gone.current) return;
        fetchTiles([id], fetchPacked).then(
          (loaded) => setData((d) => d && withTiles(d, loaded)),
          () => setTimeout(get, RETRY_MS),
        );
      };
      get();
    }
  }, []);

  return { data, failed, open };
}
