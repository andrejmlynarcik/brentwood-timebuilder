// Warms the browser's cache for the city the player is travelling to, while TravelScene plays.
// The journey is the free moment before playCity() reloads the page for the other city: the
// tile index, lamps, roads and the player's first tiles are fetched then, kept in Cache Storage,
// and served from there when the new city's page starts. Pure TypeScript: no React, no map imports.
import type { City } from "./city";
import type { TileId } from "./grid";

export const WARM_CACHE = "build-city-warm-v1";
/** How many tiles a trip warms: the player's own nearest the middle, then the tiles round it. */
export const WARM_TILES = 12;
const AT_ONCE = 4;
/** A warmed file is only for the arrival it was fetched for; after this the network may have a newer one. */
const WARM_MS = 10 * 60_000;
const WARMED_AT = "x-warmed-at";
const KY = 110540; // metres in a degree of latitude

export interface WarmProgress {
  /** Files fetched (or tried) so far, of those planned. */
  done: number;
  total: number;
  tilesDone: number;
  tilesTotal: number;
}

export interface WarmOptions {
  signal?: AbortSignal;
  onProgress?: (p: WarmProgress) => void;
  fetchImpl?: typeof fetch;
  /** The cache to fill; by default the warm cache is cleared and opened. Null fetches without storing. */
  cache?: Cache | null;
  /** The destination town's owned tiles; read from its save when left out. */
  saved?: readonly TileId[];
  limit?: number;
}

/** Whether this browser has Cache Storage, which outlives the reload to the other city. */
export const canWarm = () => typeof caches !== "undefined";

/** A fresh warm cache, or null where Cache Storage is missing or refused (private browsing, tests). */
export async function openWarm(fresh = true): Promise<Cache | null> {
  if (!canWarm()) return null;
  try {
    if (fresh) await caches.delete(WARM_CACHE);
    return await caches.open(WARM_CACHE);
  } catch {
    return null;
  }
}

/**
 * A warmed file, taken out of the cache as it is used. Files the arriving page never asks for stay
 * behind, so an old one is thrown away: a stale tile could lack plots the player has built on, and
 * reading the save would then drop those buildings.
 */
export async function takeWarm(url: string): Promise<Response | null> {
  if (!canWarm()) return null;
  try {
    const cache = await caches.open(WARM_CACHE);
    const hit = await cache.match(url);
    if (hit) {
      await cache.delete(url);
      if (Date.now() - Number(hit.headers.get(WARMED_AT)) < WARM_MS) return hit;
    }
  } catch {
    // Cache Storage can be refused: fall through to the network.
  }
  return null;
}

/** fetch() with a warmed copy first. */
export async function fetchWarm(url: string): Promise<Response> {
  return (await takeWarm(url)) ?? fetch(url);
}

/** The middle of a tile of any city's grid (grid.ts only knows the city being played). */
export function tileCentreOf(city: City, id: TileId): [number, number] {
  const [col = 0, row = 0] = id.split("_").map(Number);
  const { west, south, stepLon, stepLat } = city.grid;
  return [(west + (col + 0.5) * stepLon) / 1e6, (south + (row + 0.5) * stepLat) / 1e6];
}

/**
 * The tiles worth warming: the player's land (or a new town's first tiles) nearest the middle of
 * the city, then the tiles round the middle so the first pan and first purchase are instant too.
 */
export function warmTiles(
  city: City,
  have: ReadonlySet<TileId>,
  saved: readonly TileId[],
  limit = WARM_TILES,
): TileId[] {
  const [cx, cy] = city.centre;
  const distance = (id: TileId) => {
    const [x, y] = tileCentreOf(city, id);
    return Math.hypot((x - cx) * city.kx, (y - cy) * KY);
  };
  const picked: TileId[] = [];
  const add = (id: TileId) => {
    if (picked.length < limit && have.has(id) && !picked.includes(id)) picked.push(id);
  };
  const owned = [...new Set([...saved, ...city.startTiles])].filter((id) => have.has(id));
  owned.sort((a, b) => distance(a) - distance(b)).forEach(add);
  const { west, south, stepLon, stepLat, first, last } = city.grid;
  const cc = Math.floor((Math.round(cx * 1e6) - west) / stepLon);
  const cr = Math.floor((Math.round(cy * 1e6) - south) / stepLat);
  const ring: [number, number][] = [
    [0, 0],
    [1, 0],
    [-1, 0],
    [0, 1],
    [0, -1],
    [1, 1],
    [-1, 1],
    [1, -1],
    [-1, -1],
    [2, 0],
    [-2, 0],
    [0, 2],
    [0, -2],
    [2, 1],
    [-2, 1],
    [2, -1],
    [-2, -1],
    [1, 2],
    [-1, 2],
    [1, -2],
    [-1, -2],
  ];
  for (const [dc, dr] of ring) {
    const c = cc + dc;
    const r = cr + dr;
    if (c >= first[0] && c <= last[0] && r >= first[1] && r <= last[1]) add(`${c}_${r}`);
  }
  return picked;
}

/** The tiles the destination town owns, read straight from its save. */
export function savedTilesOf(city: City): TileId[] {
  try {
    const raw =
      localStorage.getItem(city.saveKey) ??
      (city.oldSaveKey ? localStorage.getItem(city.oldSaveKey) : null);
    if (!raw) return [];
    const save = JSON.parse(raw) as { tiles?: unknown };
    return Array.isArray(save.tiles)
      ? save.tiles.filter((t): t is TileId => typeof t === "string")
      : [];
  } catch {
    return [];
  }
}

/** The files to warm, in the order the arriving page asks for them: lamps, tiles, then the rest. */
export function warmPlan(
  city: City,
  have: ReadonlySet<TileId>,
  saved: readonly TileId[],
  limit = WARM_TILES,
): { tiles: TileId[]; first: string[]; last: string[] } {
  const d = `/${city.data}`;
  const first = [`${d}/lamps.json`];
  if (city.id === "brentwood") first.push("/data/brentwood.json", "/data/brentwood-street.json");
  const last = [`${d}/network.json`, `${d}/carparks.json`];
  return { tiles: warmTiles(city, have, saved, limit), first, last };
}

/** Fetches and stores what the other city needs to open quickly. Never throws for a failed file. */
export async function warmCity(city: City, o: WarmOptions = {}): Promise<WarmProgress> {
  const doFetch = o.fetchImpl ?? fetch;
  const cache = o.cache === undefined ? await openWarm(true) : o.cache;
  const signal = o.signal;
  const d = `/${city.data}`;
  let progress: WarmProgress = { done: 0, total: 1, tilesDone: 0, tilesTotal: 0 };
  const report = (next: WarmProgress) => {
    progress = next;
    o.onProgress?.(progress);
  };
  report(progress);
  const store = async (url: string): Promise<Response | null> => {
    try {
      const res = await doFetch(url, signal ? { signal } : undefined);
      if (!res.ok) return null;
      if (cache) {
        try {
          const headers = { "content-type": "application/json", [WARMED_AT]: String(Date.now()) };
          await cache.put(url, new Response(res.clone().body, { headers }));
        } catch {
          // quota or an opaque refusal: the page can still fetch this file itself
        }
      }
      return res;
    } catch {
      return null; // offline or skipped: the trip still goes on, just with less warm
    }
  };
  if (signal?.aborted) return progress;

  // 1. The tile index says which tiles exist.
  const indexRes = await store(`${d}/tiles/index.json`);
  let have = new Set<TileId>();
  if (indexRes) {
    try {
      const index = (await indexRes.json()) as { tiles?: { id: string }[] };
      have = new Set((index.tiles ?? []).map((t) => t.id));
    } catch {
      // unreadable index: fall back to the tiles we know by name
    }
  }
  const saved = o.saved ?? savedTilesOf(city);
  if (!have.size) for (const id of [...saved, ...city.startTiles]) have.add(id);
  const { tiles, first, last } = warmPlan(city, have, saved, o.limit);
  const tileUrls = tiles.map((id) => `${d}/tiles/${id}.json`);
  const queue = [...first, ...tileUrls, ...last];
  const tilesFrom = first.length;
  const tilesTo = first.length + tileUrls.length;
  report({
    done: indexRes ? 1 : 0,
    total: 1 + queue.length,
    tilesDone: 0,
    tilesTotal: tiles.length,
  });
  if (signal?.aborted) return progress;

  // 2. Lamps and the first tiles first, then the roads and car parks; four files at a time.
  let next = 0;
  const worker = async () => {
    for (;;) {
      if (signal?.aborted) return;
      const i = next++;
      if (i >= queue.length) return;
      await store(queue[i] as string);
      report({
        done: progress.done + 1,
        total: progress.total,
        tilesDone: progress.tilesDone + (i >= tilesFrom && i < tilesTo ? 1 : 0),
        tilesTotal: progress.tilesTotal,
      });
    }
  };
  await Promise.all(Array.from({ length: Math.min(AT_ONCE, queue.length) }, worker));
  return progress;
}
