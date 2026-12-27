// Copies of a town that the player can go back to: named ones kept in the browser, those the game
// keeps by itself before a town is replaced, and files that carry the towns to another device.
// Pure TypeScript apart from localStorage: no React, no map imports.
import { CITIES, CITY, type City, type CityId } from "./city";
import { dayNumber } from "./daylight";
import { holdSaving, storedTown, type Save } from "./save";

type Town = Partial<Save>;

export interface Kept {
  key: string;
  name: string;
  at: number; // when it was kept, in milliseconds
  auto: boolean; // kept by the game itself, before the town was replaced
  town: Town;
}

/** Copies the game keeps by itself, for each city. The oldest makes room for a new one. */
export const AUTO_KEPT = 3;
export const NAME_MAX = 40;
/** Characters of storage that copies must leave free, so the town being played can still grow. */
const RESERVE = 500_000;
const RESERVE_KEY = "build-reserve";

const slotPrefix = (city: City) => `${city.saveKey}:kept:`;

const isObject = (x: unknown): x is Record<string, unknown> =>
  typeof x === "object" && x !== null && !Array.isArray(x);
const listOf = (x: unknown, fits: (item: unknown) => boolean) =>
  x === undefined || (Array.isArray(x) && x.every(fits));

/** Whether readSave() can make a town of this. It drops what doesn't fit the map, not odd shapes. */
export function isTown(x: unknown): x is Town {
  return (
    isObject(x) &&
    Array.isArray(x["built"]) &&
    listOf(x["built"], (i) => typeof i === "number") &&
    listOf(x["tiles"], (t) => typeof t === "string") &&
    listOf(x["shops"], (s) => isObject(s) && typeof s["id"] === "number") &&
    listOf(x["clubs"], (c) => isObject(c) && typeof c["name"] === "string") &&
    listOf(
      x["news"],
      (n) => isObject(n) && typeof n["title"] === "string" && typeof n["text"] === "string",
    )
  );
}

/** What tells one copy from another in a list. */
export const townSummary = (t: Town) => ({
  day: dayNumber(t.clock ?? 0),
  built: t.built?.length ?? 0,
  money: t.money ?? 0,
});

// ---- Copies in this browser

/** The copies of a city's town, latest first. */
export function keptTowns(city: City = CITY): Kept[] {
  try {
    return Object.keys(localStorage)
      .filter((key) => key.startsWith(slotPrefix(city)))
      .flatMap((key) => {
        try {
          const { name, at, auto, town } = JSON.parse(localStorage.getItem(key) ?? "") as Kept;
          if (typeof name !== "string" || typeof at !== "number" || !isTown(town)) return [];
          return [{ key, name, at, auto: auto === true, town }];
        } catch {
          return [];
        }
      })
      .sort((a, b) => b.at - a.at);
  } catch {
    return [];
  }
}

/** Keeps a copy, or returns null if the browser has no room for it. */
export function keepTown(
  town: Town,
  name: string,
  { auto = false, city = CITY }: { auto?: boolean; city?: City } = {},
): string | null {
  let key: string | null = null;
  try {
    let at = Date.now();
    while (localStorage.getItem(slotPrefix(city) + at) !== null) at++;
    key = slotPrefix(city) + at;
    localStorage.setItem(key, JSON.stringify({ name: name.slice(0, NAME_MAX), at, auto, town }));
    localStorage.setItem(RESERVE_KEY, "x".repeat(RESERVE));
    localStorage.removeItem(RESERVE_KEY);
  } catch {
    if (key) dropKept(key);
    return null;
  }
  return key;
}

function dropOldAuto(city: City): void {
  const auto = keptTowns(city).filter((k) => k.auto);
  for (const old of auto.slice(AUTO_KEPT)) dropKept(old.key);
}

/** Keeps the town being played before the player starts over. False if there is no room. */
export function keepBeforeReset(playing: Save): boolean {
  if (!playing.built.length) return true; // nothing to lose
  if (!keepTown(playing, "Before starting over", { auto: true })) return false;
  dropOldAuto(CITY);
  return true;
}

export function dropKept(key: string): void {
  try {
    localStorage.removeItem(key);
  } catch {
    /* storage blocked: there is nothing to remove */
  }
}

// ---- Files

const FORMAT = "build-brentwood-backup";
const VERSION = 1;

export type Towns = Partial<Record<CityId, Town>>;

/** A short number that changes when any letter of the text does (FNV-1a). */
export function checksum(text: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 0x01000193);
  return h >>> 0;
}

/** The town being played and the one saved in every other city. */
export function allTowns(playing: Save): Towns {
  const towns: Towns = {};
  for (const city of CITIES) {
    const town = city.id === CITY.id ? playing : storedTown(city);
    if (isTown(town)) towns[city.id] = town;
  }
  return towns;
}

export const backupText = (towns: Towns, at = new Date()): string =>
  JSON.stringify({
    format: FORMAT,
    version: VERSION,
    savedAt: at.toISOString(),
    check: checksum(JSON.stringify(towns)),
    towns,
  });

export const backupName = (at = new Date()): string => {
  const two = (n: number) => String(n).padStart(2, "0");
  const day = `${at.getFullYear()}-${two(at.getMonth() + 1)}-${two(at.getDate())}`;
  return `build-towns-${day}-${two(at.getHours())}${two(at.getMinutes())}.json`;
};

export type ReadBackup =
  | { ok: true; savedAt: Date | null; towns: Towns }
  | { ok: false; why: "other" | "newer" | "damaged" };

export function readBackup(text: string): ReadBackup {
  let file: unknown;
  try {
    file = JSON.parse(text);
  } catch {
    // Cut short on its way here, or never a backup at all.
    return { ok: false, why: text.includes(FORMAT) ? "damaged" : "other" };
  }
  if (!isObject(file) || file["format"] !== FORMAT) return { ok: false, why: "other" };
  if (typeof file["version"] === "number" && file["version"] > VERSION)
    return { ok: false, why: "newer" };
  const inside = file["towns"];
  if (!isObject(inside) || checksum(JSON.stringify(inside)) !== file["check"])
    return { ok: false, why: "damaged" };
  const towns: Towns = {};
  for (const { id } of CITIES) {
    const town = inside[id];
    if (isTown(town)) towns[id] = town;
  }
  if (!Object.keys(towns).length) return { ok: false, why: "damaged" };
  const savedAt = new Date(String(file["savedAt"]));
  return { ok: true, savedAt: Number.isNaN(savedAt.getTime()) ? null : savedAt, towns };
}

// ---- Going back

/**
 * Puts these towns in place of the saved ones, after keeping a copy of each town they replace. All
 * of them or none: false means that the browser has no room, and nothing has changed. When the
 * city being played is among them the game stops saving, and the page must be loaded again.
 */
export function restoreTowns(towns: Towns, playing: Save): boolean {
  const cities = CITIES.filter((c) => towns[c.id]);
  const copies: string[] = [];
  const before: [key: string, value: string | null][] = [];
  try {
    for (const city of cities) {
      const now = city.id === CITY.id ? playing : storedTown(city);
      if (!now?.built?.length) continue; // nothing to lose
      const copy = keepTown(now, "Before restoring", { auto: true, city });
      if (!copy) throw new Error("no room");
      copies.push(copy);
    }
    for (const city of cities) {
      before.push([city.saveKey, localStorage.getItem(city.saveKey)]);
      localStorage.setItem(city.saveKey, JSON.stringify(towns[city.id]));
    }
  } catch {
    for (const [key, value] of before) {
      try {
        if (value === null) localStorage.removeItem(key);
        else localStorage.setItem(key, value);
      } catch {
        /* the running game saves its own town again within a second */
      }
    }
    copies.forEach(dropKept);
    return false;
  }
  cities.forEach(dropOldAuto);
  if (towns[CITY.id]) holdSaving(true);
  return true;
}
