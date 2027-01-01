// Works out the list of names that search.ts looks through. It runs offline, in tools/osm/search.ts.
// No React, no map imports.
import { clubOf } from "./football";
import { tradeOf } from "./economy";
import { landmarkById } from "./landmarks";
import type { Plot } from "./rules";
import { FOUND_KINDS, wordsOf, type Found, type FoundKind } from "./search";
import { KX, KY, type LL } from "./traffic";

export interface NamedRoad {
  name: string;
  area: string;
  line: LL[];
}
export interface NamedPlace {
  name: string;
  area: string;
  kind: FoundKind;
  c: LL;
  /** Square metres, to pick the main one of several with one name. */
  size: number;
}
interface AreaPlot {
  area: string;
  plot: Plot;
}

const metres = (a: LL, b: LL) => Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY);

/** Splits things into groups whose members are joined, directly or through others. */
function groups<T>(items: T[], joined: (a: T, b: T) => boolean): T[][] {
  const left = new Set(items);
  const out: T[][] = [];
  for (const first of items) {
    if (!left.delete(first)) continue;
    const group = [first];
    for (const a of group)
      for (const b of left)
        if (joined(a, b)) {
          left.delete(b);
          group.push(b);
        }
    out.push(group);
  }
  return out;
}

const byName = <T extends { name: string }>(items: T[]): T[][] => {
  const out = new Map<string, T[]>();
  for (const x of items) {
    const key = wordsOf(x.name).join(" ");
    const list = out.get(key);
    if (list) list.push(x);
    else out.set(key, [x]);
  }
  return [...out.values()];
};

const GAP_M = 200; // two stretches of one street can lie this far apart
const ONE_STREET_M = 1500; // a street up to this long is listed once, in one town
const STRETCH_M = 300; // the least of a longer one that a town needs to list it too

const lengthOf = (line: LL[]) =>
  line.reduce((n, p, i) => n + (i ? metres(line[i - 1] as LL, p) : 0), 0);

/** The point of these lines nearest their middle, and how far they reach from it. */
function middle(lines: LL[][]): { c: LL; reach: number } {
  const all = lines.flat();
  const mid = ([0, 1] as const).map((i) => {
    const v = all.map((p) => p[i]);
    return (Math.min(...v) + Math.max(...v)) / 2;
  }) as LL;
  const c = all.reduce((a, b) => (metres(b, mid) < metres(a, mid) ? b : a));
  return { c, reach: Math.max(...all.map((p) => metres(p, c))) };
}

/** One entry for each street, or one for each town that a long road runs through. */
export function streetsFrom(roads: NamedRoad[]): Found[] {
  const near = (a: NamedRoad, b: NamedRoad) =>
    a.line.some((p) => b.line.some((q) => metres(p, q) < GAP_M));
  return byName(roads).flatMap((same) =>
    groups(same, near).flatMap((street) => {
      const towns = new Map<string, LL[][]>();
      for (const r of street) towns.set(r.area, [...(towns.get(r.area) ?? []), r.line]);
      const long = (lines: LL[][]) => lines.reduce((n, l) => n + lengthOf(l), 0);
      const sorted = [...towns].sort((a, b) => long(b[1]) - long(a[1]));
      const whole = street.map((r) => r.line);
      const split = middle(whole).reach * 2 > ONE_STREET_M;
      const name = (street[0] as NamedRoad).name;
      return sorted
        .filter(([, lines], i) => !i || (split && long(lines) >= STRETCH_M))
        .map(([area, lines]): Found => ({
          name,
          area,
          kind: "street",
          ...middle(split ? lines : whole),
        }));
    }),
  );
}

/** Words for a kind of ground, not names. */
const NOT_NAMES =
  /^(farmland|meadow|playground|churchyard|allotments|cafeteria|grassland|\d[\d\s-]*)$/i;
const SAME_M: Partial<Record<FoundKind, number>> = { park: 800 };

export const kindOf = (p: Plot): FoundKind => {
  if (p.k === "landmark") return "landmark";
  if (p.garage) return "garage";
  if (p.dealer) return "dealer";
  if (p.fuel) return "fuel";
  if (p.drive) return "drive";
  if (p.waste) return "waste";
  if (clubOf(p)) return "football";
  if (p.k === "park" || p.k === "civic") return p.k;
  if (p.k === "shop") return tradeOf(p) === "pub" ? "pub" : "shop";
  return "building";
};

export const placeFrom = ({ plot, area }: AreaPlot): NamedPlace[] => {
  const lm = plot.k === "landmark" ? landmarkById(plot.lm) : undefined;
  const name = lm?.name ?? plot.n;
  if (!name || NOT_NAMES.test(name)) return [];
  return [{ name, area: lm?.place ?? area, kind: kindOf(plot), c: plot.c, size: plot.a }];
};

/** One entry for each place. A name repeated close by, as on every part of a park, counts once. */
export function placesFrom(all: NamedPlace[]): Found[] {
  const order = (p: NamedPlace) => FOUND_KINDS.indexOf(p.kind);
  // A station that is a landmark too is listed as the landmark, which has its story.
  const storied = all.filter((p) => p.kind === "landmark" && /station$/i.test(p.name));
  const isStoried = (p: NamedPlace) =>
    p.kind === "station" && storied.some((l) => metres(l.c, p.c) < 200);
  return byName(all.filter((p) => !isStoried(p))).flatMap((same) =>
    groups(same, (a, b) => {
      const reach = a.kind === b.kind ? (SAME_M[a.kind] ?? 120) : 120;
      return metres(a.c, b.c) < reach;
    }).map((group): Found => {
      const best = [...group].sort((a, b) => order(a) - order(b) || b.size - a.size)[0];
      const { name, area, kind, c } = best as NamedPlace;
      return { name, area, kind, c, reach: 0 };
    }),
  );
}

const APART_M = 6000;
/** There are two villages called Noak Hill, so plots far from the first are another place. */
function apart(plots: Plot[]): Plot[][] {
  const first = plots[0] as Plot;
  const here = plots.filter((p) => metres(p.c, first.c) < APART_M);
  const rest = plots.filter((p) => metres(p.c, first.c) >= APART_M);
  return rest.length ? [here, ...apart(rest)] : [here];
}

const HEART_M = 250;
/**
 * Each town, at its busiest spot: where the most shops are, or else the most buildings. `more` are
 * shops without a plot of their own.
 */
export function townsFrom(all: AreaPlot[], more: NamedPlace[] = []): Found[] {
  const towns = new Map<string, Plot[]>();
  for (const { plot, area } of all) {
    if (plot.k === "park") continue;
    const list = towns.get(area);
    if (list) list.push(plot);
    else towns.set(area, [plot]);
  }
  return [...towns]
    .flatMap(([area, plots]) => apart(plots).map((p) => [area, p] as const))
    .sort((a, b) => b[1].length - a[1].length)
    .map(([area, plots]) => {
      const shops = [
        ...plots.filter((p) => p.k === "shop"),
        ...more.filter((m) => m.area === area),
      ];
      const of: { c: LL }[] = shops.length >= 5 ? shops : plots;
      let best = (of[0] as Plot).c;
      let most = 0;
      // A few hundred tries are enough to find the densest spot.
      const step = Math.max(1, Math.floor(of.length / 400));
      for (let i = 0; i < of.length; i += step) {
        const at = (of[i] as { c: LL }).c;
        const n = of.filter((p) => metres(p.c, at) < HEART_M).length;
        if (n > most) [best, most] = [at, n];
      }
      return { name: area, area, kind: "town", c: best, reach: 0 };
    });
}
