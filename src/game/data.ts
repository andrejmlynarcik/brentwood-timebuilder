import type { Plot } from "./rules";
import { landmarkById } from "./landmarks";

export interface CityData {
  roads: { cls: number; line: [number, number][]; name?: string }[];
  rail: [number, number][][];
  water: [number, number][][];
  plots: Plot[];
}

interface Raw {
  roads: [number, [number, number][], string?][];
  rail: [number, number][][];
  water: [number, number][][];
  plots: Omit<Plot, "id">[];
}

export async function loadCity(): Promise<CityData> {
  const res = await fetch("/data/brentwood.json");
  if (!res.ok) throw new Error("Could not load the map of Brentwood");
  const raw = (await res.json()) as Raw;
  return {
    roads: raw.roads.map(([cls, line, name]) => (name ? { cls, line, name } : { cls, line })),
    rail: raw.rail,
    water: raw.water,
    plots: raw.plots.map((p, id) => ({ ...p, id, h: landmarkById(p.lm)?.height ?? p.h })),
  };
}
