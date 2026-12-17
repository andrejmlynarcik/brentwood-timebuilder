import type { Plot } from "./rules";
import { landmarkById } from "./landmarks";
import { EMPTY_STREET, type LL, type StreetData } from "./traffic";

export interface CityData {
  roads: { cls: number; line: [number, number][]; name?: string }[];
  rail: [number, number][][];
  water: [number, number][][];
  plots: Plot[];
  street: StreetData;
}

interface RawStreet {
  signals: LL[];
  lamps: LL[];
  stops: [number, number, string][];
  platforms: { ref: string; roof: number; g: LL[] }[];
  station: StreetData["station"];
  tracks: LL[][];
}

// Street furniture is decoration: if its file fails to load the game still runs without it.
async function loadStreet(): Promise<StreetData> {
  try {
    const res = await fetch("/data/brentwood-street.json");
    if (!res.ok) return EMPTY_STREET;
    const raw = (await res.json()) as RawStreet;
    return {
      signals: raw.signals,
      lamps: raw.lamps,
      stops: raw.stops.map(([lon, lat, name]) => ({ c: [lon, lat], name })),
      platforms: raw.platforms.map((p) => ({ ref: p.ref, roof: p.roof === 1, g: p.g })),
      station: raw.station,
      tracks: raw.tracks,
    };
  } catch {
    return EMPTY_STREET;
  }
}

interface Raw {
  roads: [number, [number, number][], string?][];
  rail: [number, number][][];
  water: [number, number][][];
  plots: Omit<Plot, "id">[];
}

export async function loadCity(): Promise<CityData> {
  const [res, street] = await Promise.all([fetch("/data/brentwood.json"), loadStreet()]);
  if (!res.ok) throw new Error("Could not load the map of Brentwood");
  const raw = (await res.json()) as Raw;
  return {
    roads: raw.roads.map(([cls, line, name]) => (name ? { cls, line, name } : { cls, line })),
    rail: raw.rail,
    water: raw.water,
    street,
    plots: raw.plots.map((p, id) => ({ ...p, id, h: landmarkById(p.lm)?.height ?? p.h })),
  };
}
