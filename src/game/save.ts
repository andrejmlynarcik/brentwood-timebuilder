// The saved game: its shape, a fresh start, and how older saves are brought up to date.
// Pure TypeScript apart from localStorage: no React, no map imports.
import type { CityData } from "./data";
import { DEFAULT_DAY_MIN, START_CLOCK, clampDayMin } from "./daylight";
import { TUNING, canRun, maxStaff, PRICE_LEVELS, type RunShop } from "./economy";
import { BUS_ROUTES } from "./buses";
import { tileIdAt, type TileId } from "./grid";
import { CREW_SIZES, START_MONEY } from "./rules";

const KEY = "build-brentwood-v2";
/** Saves from before land had to be bought. Read once, then left alone as a backup. */
const OLD_KEY = "build-brentwood-v1";

export interface Save {
  money: number;
  built: number[];
  crew: number;
  dayMin: number; // real minutes one game day lasts
  clock: number; // game days played, with the time of day as the fraction
  tiles: TileId[];
  landSpent: number;
  shops: RunShop[];
  buses: Record<string, number>;
  trains: number;
}

export const freshSave = (dayMin = DEFAULT_DAY_MIN): Save => ({
  money: START_MONEY,
  built: [],
  crew: 0,
  dayMin,
  clock: START_CLOCK,
  tiles: [...TUNING.startTiles],
  landSpent: 0,
  shops: [],
  buses: {},
  trains: 0,
});

const whole = (n: unknown, max: number) =>
  typeof n === "number" && Number.isFinite(n) ? Math.min(max, Math.max(0, Math.floor(n))) : 0;

/** Reads a save of any age, dropping whatever does not fit the map. */
export function readSave(s: Partial<Save>, data: Pick<CityData, "plotById" | "tiles">): Save {
  const known = Array.isArray(s.built) ? s.built.filter((i) => data.plotById.has(i)) : [];
  const built = [...new Set(known)];
  const have = new Set(built);
  // Land under a finished building is always the player's, so towns from older saves stay whole.
  const under = built.flatMap((i) => {
    const p = data.plotById.get(i);
    const t = p && tileIdAt(p.c);
    return t ? [t] : [];
  });
  const bought = Array.isArray(s.tiles) ? s.tiles.filter((t) => data.tiles.has(t)) : [];
  const shops = Array.isArray(s.shops) ? s.shops : [];
  const seen = new Set<number>();
  return {
    money: typeof s.money === "number" && Number.isFinite(s.money) ? s.money : START_MONEY,
    built,
    crew: whole(s.crew, CREW_SIZES.length - 1),
    dayMin: clampDayMin(s.dayMin ?? DEFAULT_DAY_MIN),
    clock: typeof s.clock === "number" && s.clock >= 0 ? s.clock : START_CLOCK,
    tiles: [...new Set([...TUNING.startTiles, ...bought, ...under])],
    landSpent: whole(s.landSpent, Infinity),
    shops: shops.flatMap((x) => {
      const p = data.plotById.get(x.id);
      if (!p || !canRun(p) || !have.has(x.id) || seen.has(x.id)) return [];
      seen.add(x.id);
      const shop: RunShop = {
        id: x.id,
        level: whole(x.level, TUNING.shop.refits.length),
        staff: 0,
        price: PRICE_LEVELS.includes(x.price) ? x.price : "normal",
      };
      return [{ ...shop, staff: whole(x.staff, maxStaff(p, shop)) }];
    }),
    buses: Object.fromEntries(
      BUS_ROUTES.flatMap((r) => {
        const n = whole(s.buses?.[r.no], r.buses);
        return n ? [[r.no, n]] : [];
      }),
    ),
    trains: whole(s.trains, TUNING.train.max),
  };
}

const stored = (): Partial<Save> | null => {
  try {
    const raw = localStorage.getItem(KEY) ?? localStorage.getItem(OLD_KEY);
    return raw ? (JSON.parse(raw) as Partial<Save>) : null;
  } catch {
    return null;
  }
};

/**
 * The tiles a save needs. They must all be loaded before loadSave(), which drops buildings whose
 * plots it cannot find.
 */
export function savedTiles(data: Pick<CityData, "plotById" | "tiles">): TileId[] {
  const s = stored();
  return s ? readSave(s, data).tiles : freshSave().tiles;
}

export function loadSave(data: Pick<CityData, "plotById" | "tiles">): Save {
  const s = stored();
  return s ? readSave(s, data) : freshSave();
}

export function storeSave(save: Save): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(save));
  } catch {
    /* storage full or blocked: keep playing */
  }
}
