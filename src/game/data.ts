import type { Plot } from "./rules";
import { landmarkById } from "./landmarks";
import type { TileId } from "./grid";
import { tileInfos, type TileInfo } from "./tiles";
import { EMPTY_STREET, type LL, type StreetData } from "./traffic";

export interface CityData {
  roads: { cls: number; line: [number, number][]; name?: string }[];
  rail: [number, number][][];
  water: [number, number][][];
  plots: Plot[];
  plotById: ReadonlyMap<number, Plot>;
  street: StreetData;
  tiles: ReadonlyMap<TileId, TileInfo>;
}

export interface RawStreet {
  signals: LL[];
  lamps: LL[];
  stops: [number, number, string][];
  platforms: { ref: string; roof: number; g: LL[] }[];
  station: StreetData["station"];
  tracks: LL[][];
}

export const streetFrom = (raw: RawStreet): StreetData => ({
  signals: raw.signals,
  lamps: raw.lamps,
  stops: raw.stops.map(([lon, lat, name]) => ({ c: [lon, lat], name })),
  platforms: raw.platforms.map((p) => ({ ref: p.ref, roof: p.roof === 1, g: p.g })),
  station: raw.station,
  tracks: raw.tracks,
});

// Street furniture is decoration: if its file fails to load the game still runs without it.
async function loadStreet(): Promise<StreetData> {
  try {
    const res = await fetch("/data/brentwood-street.json");
    if (!res.ok) return EMPTY_STREET;
    return streetFrom((await res.json()) as RawStreet);
  } catch {
    return EMPTY_STREET;
  }
}

export interface Raw {
  roads: [number, [number, number][], string?][];
  rail: [number, number][][];
  water: [number, number][][];
  plots: Omit<Plot, "id">[];
}

/** Turns the map file into the game's data. */
export function cityFrom(raw: Raw, street: StreetData): CityData {
  const plots = raw.plots.map((p, id) => ({ ...p, id, h: landmarkById(p.lm)?.height ?? p.h }));
  const city = {
    roads: raw.roads.map(([cls, line, name]) => (name ? { cls, line, name } : { cls, line })),
    rail: raw.rail,
    water: raw.water,
    street,
    plots,
    plotById: new Map(plots.map((p) => [p.id, p])),
  };
  return { ...city, tiles: tileInfos(city) };
}

export async function loadCity(): Promise<CityData> {
  const [res, street] = await Promise.all([fetch("/data/brentwood.json"), loadStreet()]);
  if (!res.ok) throw new Error("Could not load the map of Brentwood");
  return cityFrom((await res.json()) as Raw, street);
}
