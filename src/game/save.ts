// The saved game: its shape, a fresh start, and how older saves are brought up to date.
// Pure TypeScript apart from localStorage: no React, no map imports.
import { CITY, type City } from "./city";
import type { CityData } from "./data";
import { COUNCIL, PARTIES, SERVICE_IDS, freshCouncil, noTeams, type CouncilState } from "./council";
import { DEFAULT_DAY_MIN, START_CLOCK, clampDayMin } from "./daylight";
import {
  TUNING,
  TRADE_IDS,
  canRun,
  maxStaff,
  PRICE_LEVELS,
  shopInvested,
  type RunShop,
} from "./economy";
import { isHiddenId } from "./hidden";
import { clubOf, readClub, type Club } from "./football";
import type { News } from "./turn";
import { BUS_ROUTES } from "./buses";
import { tileIdAt, type TileId } from "./grid";
import { TAXI, noTaxis, type Taxis } from "./taxis";
import { CREW_SIZES, START_MONEY, plotPeople } from "./rules";

export interface Save {
  money: number;
  built: number[];
  crew: number;
  dayMin: number; // real minutes one game day lasts
  clock: number; // game days played, with the time of day as the fraction
  tiles: TileId[];
  lanes: TileId[]; // tiles with cycle lanes
  landSpent: number;
  shops: RunShop[];
  buses: Record<string, number>;
  trains: number;
  taxis: Taxis;
  population: number;
  council: CouncilState;
  clubs: Club[];
  news: News[]; // latest first
  hidden: string[]; // the hidden houses found, in the order they were found
}

const newSeed = () => Math.floor(Math.random() * 1e6);

export const freshSave = (dayMin = DEFAULT_DAY_MIN): Save => ({
  money: START_MONEY,
  built: [],
  crew: 0,
  dayMin,
  clock: START_CLOCK,
  tiles: [...TUNING.startTiles],
  lanes: [],
  landSpent: 0,
  shops: [],
  buses: {},
  trains: 0,
  taxis: noTaxis(),
  population: 0,
  council: freshCouncil(newSeed()),
  clubs: [],
  news: [],
  hidden: [],
});

const whole = (n: unknown, max: number) =>
  typeof n === "number" && Number.isFinite(n) ? Math.min(max, Math.max(0, Math.floor(n))) : 0;

function readCouncil(c: Partial<CouncilState> | undefined): CouncilState {
  const fresh = freshCouncil(typeof c?.seed === "number" ? whole(c.seed, 1e9) : newSeed());
  if (!c) return fresh;
  const party = (n: unknown) => typeof n === "number" && n in PARTIES;
  const teams = noTeams();
  for (const id of SERVICE_IDS) teams[id] = whole(c.teams?.[id], 1e6);
  return {
    ...fresh,
    open: c.open === true,
    tax: typeof c.tax === "number" ? whole(c.tax, COUNCIL.tax.max) : fresh.tax,
    teams,
    election: Math.max(1, whole(c.election, 1e6)),
    electionDay: typeof c.electionDay === "number" ? c.electionDay : null,
    ruling:
      c.ruling && party(c.ruling.party)
        ? { election: whole(c.ruling.election, 1e6), party: c.ruling.party }
        : null,
    backing: party(c.backing) ? (c.backing as number) : null,
    donations: whole(c.donations, COUNCIL.maxDonations),
    trust:
      typeof c.trust === "number"
        ? Math.min(COUNCIL.maxTrust, Math.max(-COUNCIL.maxTrust, c.trust))
        : 0,
    litter:
      typeof c.litter === "number" && c.litter >= 0 && c.litter <= 1 ? c.litter : fresh.litter,
  };
}

function readTaxis(t: Partial<Taxis> | undefined): Taxis {
  if (t?.rank !== true) return noTaxis();
  const black = whole(t.black, TAXI.spaces);
  const regular = whole(t.regular, TAXI.spaces - black);
  return { rank: true, black, regular, drivers: whole(t.drivers, black + regular) };
}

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
  const plots = built.flatMap((i) => data.plotById.get(i) ?? []);
  const homes = plots.reduce((n, p) => n + plotPeople(p), 0);
  const grounds = new Set(plots.map(clubOf));
  const clubs = Array.isArray(s.clubs) ? s.clubs : [];
  const council = readCouncil(s.council);
  const seen = new Set<number>();
  // A shop whose plot has since become a landmark can no longer be run: its owner is paid back.
  const refund = shops.reduce((sum, x) => {
    const p = data.plotById.get(x.id);
    const level = whole(x.level, TUNING.shop.refits.length);
    return p?.k === "landmark" && have.has(x.id) ? sum + shopInvested(p, { ...x, level }) : sum;
  }, 0);
  const tiles = [...new Set([...TUNING.startTiles, ...bought, ...under])];
  const lanes = new Set(Array.isArray(s.lanes) ? s.lanes : []);
  return {
    money:
      (typeof s.money === "number" && Number.isFinite(s.money) ? s.money : START_MONEY) + refund,
    built,
    crew: whole(s.crew, CREW_SIZES.length - 1),
    dayMin: clampDayMin(s.dayMin ?? DEFAULT_DAY_MIN),
    clock: typeof s.clock === "number" && s.clock >= 0 ? s.clock : START_CLOCK,
    tiles,
    lanes: tiles.filter((t) => lanes.has(t)),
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
        ...(x.trade && TRADE_IDS.includes(x.trade) ? { trade: x.trade } : {}),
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
    taxis: readTaxis(s.taxis),
    // Towns from before people could move had exactly full homes.
    population:
      typeof s.population === "number" && s.population >= 0
        ? Math.min(s.population, homes * COUNCIL.fullest)
        : homes,
    council,
    clubs: clubs.filter((c) => grounds.has(c.name)).map((c) => readClub(c, council.seed)),
    news: Array.isArray(s.news) ? s.news : [],
    hidden: Array.isArray(s.hidden) ? [...new Set(s.hidden.filter(isHiddenId))] : [],
  };
}

/** What the browser holds for a city, as it was written. Null for a town never started. */
export function storedTown(city: City = CITY): Partial<Save> | null {
  try {
    // Saves from before land had to be bought are read once, then left alone as a backup.
    const raw =
      localStorage.getItem(city.saveKey) ??
      (city.oldSaveKey ? localStorage.getItem(city.oldSaveKey) : null);
    return raw ? (JSON.parse(raw) as Partial<Save>) : null;
  } catch {
    return null;
  }
}

/**
 * The tiles a save needs. They must all be loaded before loadSave(), which drops buildings whose
 * plots it cannot find.
 */
export function savedTiles(data: Pick<CityData, "plotById" | "tiles">): TileId[] {
  const s = storedTown();
  return s ? readSave(s, data).tiles : freshSave().tiles;
}

export function loadSave(data: Pick<CityData, "plotById" | "tiles">): Save {
  const s = storedTown();
  return s ? readSave(s, data) : freshSave();
}

let held = false;
/**
 * Stops the running game from saving itself, once another town has been put in its place: the
 * page is about to load that one, and a last tick would write the old town over it.
 */
export const holdSaving = (hold: boolean): void => {
  held = hold;
};

/** Whether the town in memory has been replaced, so that nothing may save it any more. */
export const isHeld = (): boolean => held;

export function storeSave(save: Save): void {
  if (held) return;
  try {
    localStorage.setItem(CITY.saveKey, JSON.stringify(save));
  } catch {
    /* storage full or blocked: keep playing */
  }
}
