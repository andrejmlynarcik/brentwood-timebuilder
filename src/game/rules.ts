// Game rules. Pure TypeScript: no React, no map imports.
import { CITY } from "./city";
import { DEFAULT_DAY_MIN } from "./daylight";
import { landmarkById, TOWN_FACTS } from "./landmarks";

export type Kind = "home" | "shop" | "civic" | "small" | "generic" | "park" | "landmark";

export interface Plot {
  id: number;
  k: Kind;
  h: number;
  a: number; // footprint in m²
  c: [number, number]; // centre lon, lat
  n?: string;
  lm?: string;
  w?: number;
  garage?: true; // repairs cars, see garages.ts
  dealer?: true; // sells cars, see dealers.ts
  waste?: true; // collects waste and recycles, see waste.ts
  fuel?: true; // a petrol station, see fuel.ts
  boat?: true; // moored on the river, see boats.ts
  drive?: true; // a drive-thru restaurant, see food.ts
  bakery?: true; // see food.ts
  pub?: true; // a pub with its own model, see pubs.ts
}

/** A plot with its outline, which only the map needs. */
export interface DrawnPlot extends Plot {
  /** What it looks like, in Bratislava: see houses/slovak.ts. */
  y?: "p" | "f" | "m" | "g" | "t" | "o" | "v";
  g: [number, number][];
}

export const START_MONEY = CITY.startMoney;
export const CREW_SIZES = [1, 3, 6, 12, 25];
export const CREW_UPGRADE_COSTS = [400, 1500, 6000, 20000];
export const CREW_REACH_M = 140;

export const COST_PER_M2: Record<Exclude<Kind, "park" | "landmark">, number> = {
  home: 0.5,
  shop: 0.9,
  civic: 1.2,
  small: 0.3,
  generic: 0.7,
};
export const PAYBACK_SECONDS: Record<Kind, number> = {
  home: 150,
  shop: 90,
  civic: 200,
  small: 300,
  generic: 120,
  park: 250,
  landmark: 100,
};

export const KIND_LABEL: Record<Kind, string> = {
  home: "Home",
  shop: "Shop",
  civic: "Public building",
  small: "Outbuilding",
  generic: "Building",
  park: "Green space",
  landmark: "Landmark",
};

/** What a building is called when it has no name of its own. */
export const plotLabel = (p: Pick<Plot, "k" | "garage" | "dealer" | "waste" | "boat">) =>
  p.garage
    ? "Car repairs"
    : p.dealer
      ? "Car dealership"
      : p.waste
        ? "Waste and recycling"
        : p.boat
          ? "Boat"
          : KIND_LABEL[p.k];

const STOREY_M = 3;
/**
 * How much more a tall block of flats is worth than the two-storey house its footprint would
 * make. Only in cities that live in tower blocks, so prices in Brentwood stay as they were.
 */
const tallness = (p: Plot): number =>
  CITY.countStoreys && p.k === "home" ? Math.max(1, p.h / STOREY_M / 2) : 1;

export function plotCost(p: Plot): number {
  if (p.k === "landmark") return landmarkById(p.lm)?.cost ?? 1000;
  if (p.k === "park") return Math.round(Math.min(300, Math.max(10, p.a * 0.01)));
  return Math.max(10, Math.round(p.a * COST_PER_M2[p.k] * tallness(p)));
}

export function plotIncome(p: Plot): number {
  return plotCost(p) / PAYBACK_SECONDS[p.k];
}

/** Rent for one game day. PAYBACK_SECONDS are real seconds on the default day length. */
export function plotIncomePerDay(p: Plot): number {
  return plotIncome(p) * DEFAULT_DAY_MIN * 60;
}

/** How many game days a building of this type takes to pay for itself. */
export function paybackDays(k: Kind): number {
  return PAYBACK_SECONDS[k] / (DEFAULT_DAY_MIN * 60);
}

export function plotPeople(p: Plot): number {
  return p.k === "home" ? Math.max(1, Math.round((p.a * tallness(p)) / 30)) : 0;
}

function metres(a: [number, number], b: [number, number]): number {
  const dx = (a[0] - b[0]) * CITY.kx;
  const dy = (a[1] - b[1]) * 110540;
  return Math.hypot(dx, dy);
}

/** Plots a crew builds from one tap: the tapped plot, then its nearest unbuilt neighbours while the money lasts. */
export function pickCrew(
  plots: Plot[],
  built: ReadonlySet<number>,
  target: Plot,
  crewSize: number,
  money: number,
): number[] {
  let left = money - plotCost(target);
  if (left < 0 || built.has(target.id)) return [];
  const picked = [target.id];
  if (crewSize <= 1) return picked;
  const near = plots
    .filter((p) => p.id !== target.id && p.k !== "landmark" && p.k === target.k && !built.has(p.id))
    .map((p) => ({ p, d: metres(p.c, target.c) }))
    .filter((x) => x.d <= CREW_REACH_M)
    .sort((x, y) => x.d - y.d);
  for (const { p } of near) {
    if (picked.length >= crewSize) break;
    const c = plotCost(p);
    if (c > left) continue;
    left -= c;
    picked.push(p.id);
  }
  return picked;
}

export function townFactsUnlocked(builtCount: number): number {
  return TOWN_FACTS.filter((f) => builtCount >= f.at).length;
}

/** Unbuilt plots the player can pay for right now, best earners first. */
export function affordablePlots(plots: Plot[], built: ReadonlySet<number>, money: number): Plot[] {
  return plots
    .filter((p) => !built.has(p.id) && plotCost(p) <= money)
    .sort((a, b) => plotIncome(b) - plotIncome(a) || plotCost(a) - plotCost(b));
}
