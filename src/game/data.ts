import type { DrawnPlot, Plot } from "./rules";
import { CITY } from "./city";
import { withDealer } from "./dealers";
import { withPub } from "./pubs";
import { withFood } from "./food";
import { withFuel } from "./fuel";
import { withGarage } from "./garages";
import { withWaste } from "./waste";
import { landmarkById } from "./landmarks";
import type { TileId } from "./grid";
import type { PackedLamps } from "./lamps";
import type { PackedTile } from "./packTile";
import type { TileInfo } from "./tiles";
import { EMPTY_STREET, type LL, type RawNetwork, type StreetData } from "./traffic";
import type { RailwayData } from "./trains";
import { fetchWarm } from "./warmCity";

export interface CityData {
  roads: { cls: number; line: [number, number][]; name?: string }[];
  rail: [number, number][][];
  water: [number, number][][];
  plots: Plot[];
  /** The plots of the old town, with their outlines. */
  oldPlots: DrawnPlot[];
  plotById: ReadonlyMap<number, Plot>;
  street: StreetData;
  /** The street lamps of every tile, loaded or not. */
  lamps: PackedLamps;
  /** Every tile there is, loaded or not. */
  tiles: ReadonlyMap<TileId, TileInfo>;
  /** The tiles loaded so far. Their plots are also in `plots`. */
  land: ReadonlyMap<TileId, PackedTile>;
}

export interface RawStreet {
  signals: LL[];
  /** The few lamps the map data records. Only lampPlanner.ts uses them. */
  lamps: LL[];
  stops: [number, number, string][];
  platforms: { ref: string; roof: number; g: LL[] }[];
  station: StreetData["station"];
  tracks: LL[][];
}

export const streetFrom = (raw: RawStreet): StreetData => ({
  signals: raw.signals,
  stops: raw.stops.map(([lon, lat, name]) => ({ c: [lon, lat], name })),
  platforms: raw.platforms.map((p) => ({ ref: p.ref, roof: p.roof === 1, g: p.g })),
  station: raw.station,
  tracks: raw.tracks,
});

// Street furniture is decoration: if its file fails to load the game still runs without it.
async function loadStreet(): Promise<StreetData> {
  if (CITY.id !== "brentwood") return EMPTY_STREET;
  try {
    const res = await fetchWarm("/data/brentwood-street.json");
    if (!res.ok) return EMPTY_STREET;
    return streetFrom((await res.json()) as RawStreet);
  } catch {
    return EMPTY_STREET;
  }
}

async function loadLamps(): Promise<PackedLamps> {
  try {
    const res = await fetchWarm(`/${CITY.data}/lamps.json`);
    return res.ok ? ((await res.json()) as PackedLamps) : {};
  } catch {
    return {};
  }
}

export type Transport = RawNetwork & { railway?: RailwayData };

/** The roads and rails that traffic runs on. It is decoration too, so nothing waits for it. */
export async function loadTransport(): Promise<Transport | null> {
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      const res = await fetchWarm(`/${CITY.data}/network.json`);
      if (res.ok) return (await res.json()) as Transport;
    } catch {
      // try again
    }
    await new Promise((r) => setTimeout(r, 2000 * attempt));
  }
  return null;
}

/** The Underground lines in the open air, if this city has any (tools/osm/underground.py). */
export async function loadUnderground(): Promise<RailwayData[]> {
  if (CITY.id === "bratislava") return [];
  try {
    const res = await fetchWarm(`/${CITY.data}/underground.json`);
    return res.ok ? ((await res.json()) as RailwayData[]) : [];
  } catch {
    return []; // decoration, like the rest of the traffic
  }
}

export interface Raw {
  roads: [number, [number, number][], string?][];
  rail: [number, number][][];
  water: [number, number][][];
  plots: Omit<DrawnPlot, "id">[];
}

/** Turns the map file of the old town, and the list of tiles, into the game's data. */
export function cityFrom(
  raw: Raw,
  street: StreetData,
  infos: TileInfo[],
  lamps: PackedLamps = {},
): CityData {
  const plots = raw.plots.map((p, id) =>
    withFood(
      withFuel(
        withDealer(
          withWaste(withGarage(withPub({ ...p, id, h: landmarkById(p.lm)?.height ?? p.h }))),
        ),
      ),
    ),
  );
  return {
    roads: raw.roads.map(([cls, line, name]) => (name ? { cls, line, name } : { cls, line })),
    rail: raw.rail,
    water: raw.water,
    street,
    lamps,
    plots,
    oldPlots: plots,
    plotById: new Map(plots.map((p) => [p.id, p])),
    tiles: new Map(infos.map((t) => [t.id, t])),
    land: new Map(),
  };
}

/** The same city with more tiles loaded. */
export function withTiles(city: CityData, loaded: [TileId, PackedTile][]): CityData {
  const fresh = loaded.filter(([id]) => !city.land.has(id));
  if (!fresh.length) return city;
  const plots = [...city.plots, ...fresh.flatMap(([, t]) => t.plots)];
  return {
    ...city,
    plots,
    plotById: new Map(plots.map((p) => [p.id, p])),
    land: new Map([...city.land, ...fresh]),
  };
}

/** Only Brentwood has a part of its map outside the tiles. */
export const NO_OLD_TOWN: Raw = { roads: [], rail: [], water: [], plots: [] };

async function json<T>(res: Response): Promise<T> {
  if (!res.ok) throw new Error(`Could not load the map of ${CITY.name}`);
  return (await res.json()) as T;
}

export async function loadCity(): Promise<CityData> {
  const [raw, { tiles }, street, lamps] = await Promise.all([
    CITY.id === "brentwood" ? fetchWarm("/data/brentwood.json").then(json<Raw>) : NO_OLD_TOWN,
    fetchWarm(`/${CITY.data}/tiles/index.json`).then(json<{ tiles: TileInfo[] }>),
    loadStreet(),
    loadLamps(),
  ]);
  return cityFrom(raw, street, tiles, lamps);
}
