// Finds streets, towns and places by name. The list of names is public/data/search.json, built by
// tools/osm/search.ts, so land that has not been loaded or bought can be found too.
// No React, no map imports.
import { CITY } from "./city";
import type { LL } from "./traffic";
import { KX, KY } from "./traffic";

/** What a search result is. The order is the one results of equal merit are listed in. */
export const FOUND_KINDS = [
  "town",
  "station",
  "landmark",
  "street",
  "football",
  "pub",
  "shop",
  "garage",
  "dealer",
  "fuel",
  "drive",
  "waste",
  "civic",
  "park",
  "building",
] as const;
export type FoundKind = (typeof FOUND_KINDS)[number];
export const FOUND_LABEL: Record<FoundKind, string> = {
  town: "Area",
  station: "Station",
  landmark: "Landmark",
  street: "Street",
  football: "Football club",
  pub: "Pub",
  shop: "Shop",
  garage: "Car repairs",
  dealer: "Car dealership",
  fuel: "Petrol station",
  drive: "Drive-thru",
  waste: "Waste and recycling",
  civic: "Public building",
  park: "Green space",
  building: "Building",
};

export interface Found {
  name: string;
  /** The town or village it is in. */
  area: string;
  kind: FoundKind;
  c: LL;
  /** Metres from the middle to the far end, for a street or a town. */
  reach: number;
}

/** [name, kind, area, lng, lat, reach]: kind and area are places in their lists, lng and lat in millionths. */
export type PackedFound = [string, number, number, number, number, number?];
export interface PackedIndex {
  areas: string[];
  items: PackedFound[];
}

export const packIndex = (all: Found[]): PackedIndex => {
  const areas = [...new Set(all.map((f) => f.area))].sort();
  const at = new Map(areas.map((a, i) => [a, i]));
  const micro = (n: number) => Math.round(n * 1e6);
  return {
    areas,
    items: all.map((f) => {
      const row: PackedFound = [
        f.name,
        FOUND_KINDS.indexOf(f.kind),
        at.get(f.area) ?? 0,
        micro(f.c[0]),
        micro(f.c[1]),
      ];
      if (f.reach) row[5] = Math.round(f.reach);
      return row;
    }),
  };
};

const SHORT: Record<string, string> = {
  rd: "road",
  ln: "lane",
  gdns: "gardens",
  sq: "square",
  ct: "court",
  pk: "park",
  stn: "station",
  cres: "crescent",
  hosp: "hospital",
  saint: "st",
};

/** Lower-case words without accents or punctuation, so "St. Mary's" and "st marys" are the same. */
export const wordsOf = (s: string): string[] =>
  s
    .normalize("NFD")
    .replace(/[\u0300-\u036f'’.]/g, "")
    .toLowerCase()
    .replace(/&/g, " and ")
    .split(/[^a-z0-9]+/)
    .filter(Boolean)
    .map((w) => SHORT[w] ?? w);

/** Words that list everything of one kind. A street's name says "street" already. */
const KIND_WORDS: Partial<Record<FoundKind, string[]>> = {
  station: ["station", "stations", "train"],
  landmark: ["landmark", "landmarks"],
  football: ["football", "club", "clubs"],
  pub: ["pub", "pubs"],
  shop: ["shop", "shops"],
  garage: ["garage", "garages", "repair", "repairs", "mot"],
  dealer: ["dealer", "dealers", "dealership", "dealerships", "showroom", "showrooms"],
  fuel: ["petrol", "fuel", "filling", "diesel"],
  drive: ["drivethru"],
  park: ["park", "parks"],
};

export interface Entry extends Found {
  words: string[];
  plain: string;
  where: string[];
  sort: string[]; // words for its kind, so "pubs warley" works
}
export type SearchIndex = Entry[];

export const unpackIndex = ({ areas, items }: PackedIndex): SearchIndex =>
  items.map(([name, k, a, x, y, reach = 0]) => {
    const kind = FOUND_KINDS[k] ?? "building";
    const area = areas[a] ?? "";
    const words = wordsOf(name);
    return {
      name,
      area,
      kind,
      c: [x / 1e6, y / 1e6],
      reach,
      words,
      plain: words.join(" "),
      where: kind === "town" ? [] : wordsOf(area),
      sort: words.includes("pekaren")
        ? ["bakery", "bakeries", "shop", "shops"]
        : (KIND_WORDS[kind === "landmark" && words.at(-1) === "station" ? "station" : kind] ?? []),
    };
  });

/** True if one letter is wrong, missing, extra or swapped with the next, at most. */
export function nearly(a: string, b: string): boolean {
  if (a === b) return true;
  if (Math.abs(a.length - b.length) > 1) return false;
  let i = 0;
  while (i < a.length && a[i] === b[i]) i++;
  const [x, y] = [a.slice(i), b.slice(i)];
  return (
    x.slice(1) === y.slice(1) ||
    x.slice(1) === y ||
    x === y.slice(1) ||
    (x[0] === y[1] && x[1] === y[0] && x.slice(2) === y.slice(2))
  );
}
/** Only longer words may hold a slip: a short one would match too much. */
const slip = (w: string, q: string) =>
  q.length >= 4 && (nearly(w, q) || nearly(w.slice(0, q.length), q));

/** How well an entry fits, lower is better, or null if it does not. */
function fit(e: Entry, q: string[], plain: string, slips: boolean): number | null {
  if (e.plain === plain) return 0;
  if (e.plain === `the ${plain}` || (slips && plain.length >= 4 && nearly(e.plain, plain)))
    return 0.5;
  if (q.length === 1 && e.sort.includes(plain)) return 0.6;
  if (e.plain.startsWith(plain)) return 1;
  const has = (list: string[], w: string) =>
    list.some((x) => x.startsWith(w) || (slips && slip(x, w)));
  const rest = q.filter((w) => !has(e.words, w));
  if (!rest.length) return 2;
  const kind = rest.some((w) => e.sort.includes(w));
  if (!rest.every((w) => has(e.where, w) || e.sort.includes(w))) return null;
  // Every street in Shenfield fits "Shenfield", but only those named so are meant.
  if (!kind && rest.length === q.length) return null;
  // "High Street Billericay": the whole name was typed, and then the town.
  if (!kind && e.words.every((w) => q.includes(w))) return 0.2;
  return kind ? 1.5 : 2.5;
}

const metres = (a: LL, b: LL) => Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY);

/** The best matches for what was typed, those near `from` first among equals. */
export function search(index: SearchIndex, typed: string, from: LL, limit = 30): Found[] {
  // "Car repairs" means the garages and "car dealers" the dealerships, but "car" alone must not
  // list them under "car park". Likewise a petrol station is found by "petrol", so that "station"
  // only means the trains.
  const q = wordsOf(
    typed
      .replace(/\bcar (?=repair|dealer|showroom)/i, "")
      .replace(/\b(drive[- ]?(thru|through|in)|fast food|mcdrive)s?\b/i, "drivethru")
      .replace(/\b(petrol|fuel|filling) stations?\b/i, "$1"),
  );
  if (!q.length) return [];
  const run = (words: string[], slips: boolean) => {
    const plain = words.join(" ");
    return index
      .flatMap((e) => {
        const score = fit(e, words, plain, slips);
        if (score === null) return [];
        // Ten kilometres count as much as one step in how well a name fits, and long streets
        // come a little before short ones.
        return [
          {
            e,
            rank:
              score +
              metres(e.c, from) / 10_000 +
              FOUND_KINDS.indexOf(e.kind) / 40 -
              Math.min(e.reach, 1000) / 5000,
          },
        ];
      })
      .sort((a, b) => a.rank - b.rank)
      .slice(0, limit)
      .map(({ e }): Found => e);
  };
  // The map has few house numbers, so "12 Regent Way" finds the street as well.
  const street = q.length > 1 && /^\d+[a-z]?$/.test(q[0] ?? "") ? q.slice(1) : q;
  const exact = run(q, false);
  const more = street === q ? [] : run(street, false).filter((f) => !exact.includes(f));
  const found = [...exact, ...more].slice(0, limit);
  return found.length ? found : run(street, true);
}

/** How close to look, so that the whole of a street or town fits a phone's screen. */
export const zoomFor = (f: Found): number =>
  f.kind === "town"
    ? 15.4
    : f.reach
      ? Math.min(17.4, Math.max(14.6, 17.4 - Math.log2(f.reach / 110)))
      : 17.8;

let loading: Promise<SearchIndex> | null = null;
/** Loads the list of names once, when it is first needed. */
export function loadIndex(): Promise<SearchIndex> {
  loading ??= fetch(`/${CITY.data}/search.json`)
    .then(async (res) => {
      if (!res.ok) throw new Error("Could not load the list of places");
      return unpackIndex((await res.json()) as PackedIndex);
    })
    .catch((err: unknown) => {
      loading = null; // so that the next try fetches again
      throw err;
    });
  return loading;
}
