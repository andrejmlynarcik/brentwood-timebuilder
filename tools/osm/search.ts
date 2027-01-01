// Writes public/data/search.json, the names that the search screen looks through. Run after
// tiles.py, and after a change to plotNames.ts, garages.ts, dealers.ts, fuel.ts, food.ts, the landmarks, tools/signs/ or extra_names.json:
//   bun tools/osm/search.ts
// extra_names.json fills what the map data cannot tell. shopsInModel lists shops by the GLB model
// they are in, for models whose names were made in Blender, because one building often holds many
// shops and its plot has room for one name. pubPlots and pubNames say which places are pubs, where
// the name alone does not (by plot id, and by name for shops without a plot of their own). townAt
// gives the middle of a town whose most shops are elsewhere, as in a retail park. alsoCalled gives
// other names people search a plot by; each is listed as the same kind of place.
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { CITY } from "../../src/game/city";
import { NO_OLD_TOWN, type Raw } from "../../src/game/data";
import { GLB_MODELS, glbModelFor } from "../../src/game/glbModels";
import { withBoat } from "../../src/game/boats";
import { withDealer } from "../../src/game/dealers";
import { withFood } from "../../src/game/food";
import { withFuel } from "../../src/game/fuel";
import { withGarage } from "../../src/game/garages";
import { withWaste } from "../../src/game/waste";
import { tileIdAt } from "../../src/game/grid";
import { withLandmark } from "../../src/game/landmarks";
import { withName } from "../../src/game/plotNames";
import { withPub } from "../../src/game/pubs";
import type { Plot } from "../../src/game/rules";
import { packIndex, wordsOf, type Found } from "../../src/game/search";
import {
  kindOf,
  placeFrom,
  placesFrom,
  streetsFrom,
  townsFrom,
  type NamedPlace,
  type NamedRoad,
} from "../../src/game/searchPlanner";
import type { TileData } from "../../src/game/tileLoader";
import { KX, KY, type LL } from "../../src/game/traffic";

const DATA = `public/${CITY.data}`;
const BRENTWOOD = CITY.id === "brentwood";
const read = <T>(path: string) => JSON.parse(readFileSync(path, "utf8")) as T;

const extras = read<{
  shopsInModel: Record<string, string[]>;
  pubPlots: Record<string, string>;
  pubNames: string[];
  townAt: Record<string, LL>;
  alsoCalled?: Record<string, string[]>;
}>(BRENTWOOD ? "tools/osm/extra_names.json" : "tools/osm/bratislava/extra_names.json");
const fileOf = (url: string) => url.replace("/models/", "");

const tiles = new Map(
  readdirSync(`${DATA}/tiles`)
    .filter((f) => /^-?\d+_-?\d+\.json$/.test(f))
    .sort()
    .map((f) => [f.slice(0, -5), read<TileData>(`${DATA}/tiles/${f}`)] as const),
);
const areaAt = (c: LL) => tiles.get(tileIdAt(c) ?? "")?.area ?? CITY.name;

const old = BRENTWOOD ? read<Raw>(`${DATA}/brentwood.json`) : NO_OLD_TOWN;
const plots: { area: string; plot: Plot }[] = [
  ...old.plots.map((p, id) => ({
    plot: withFood(withFuel(withDealer(withWaste(withGarage(withPub({ ...p, id })))))),
    area: areaAt(p.c),
  })),
  ...[...tiles.values()].flatMap((t) =>
    t.plots.map((p) => ({
      plot: withLandmark(
        withFood(
          withFuel(
            withDealer(withWaste(withGarage(withBoat(withPub(withName(p)))))),
          ),
        ),
      ),
      area: t.area,
    })),
  ),
];
const roads: NamedRoad[] = [
  ...old.roads.flatMap(([, line, name]) =>
    name ? [{ name, line, area: areaAt(line[line.length >> 1] as LL) }] : [],
  ),
  ...[...tiles.values()].flatMap((t) =>
    t.roads.flatMap(([, line, name]) => (name ? [{ name, line, area: t.area }] : [])),
  ),
];

const modelAt = new Map(Object.values(GLB_MODELS).map((m) => [fileOf(m.url), m] as const));
const shop = (name: string, c: LL): NamedPlace => ({
  name,
  area: areaAt(c),
  kind: extras.pubNames.includes(name) ? "pub" : kindOf({ k: "shop", n: name } as Plot),
  c,
  size: 0,
});
const missing: string[] = [];
const modelOf = (file: string) => {
  const m = modelAt.get(file);
  if (!m) missing.push(file);
  return m;
};

/** Signs are painted in capitals: "THE KING'S HEAD" is listed as The King's Head. */
const SMALL = new Set(["and", "of", "at", "on", "by", "a"]);
const cased = (text: string) =>
  /[a-z]/.test(text)
    ? text
    : text
        .split(" ")
        .map((w, i) => {
          const low = w.toLowerCase();
          if (i && SMALL.has(low)) return low;
          if (w.includes("&") || w.includes(".") || !/[AEIOUYÉ]/.test(w)) return w; // initials
          return low.replace(
            /(^|[-|(])(\p{L})/gu,
            (_, a: string, b: string) => a + b.toUpperCase(),
          );
        })
        .join(" ");
const NO_SHOP = new Set([
  "bed",
  "upminster",
  "pharmacy",
  "library",
  "welcome to shenfield",
  "gadgets",
]);
interface Sign {
  text: string;
  from: LL;
  to: LL;
}
const signs = (BRENTWOOD ? readdirSync("tools/signs") : [])
  .filter((f) => f.endsWith(".json") && f !== "glyphs.json")
  .flatMap((f) => Object.entries(read<Record<string, Sign[]>>(`tools/signs/${f}`)))
  .flatMap(([file, list]) => {
    const m = modelOf(file);
    if (!m) return [];
    const turn = (m.rotation * Math.PI) / 180;
    return list.flatMap((s) => {
      const name = cased(s.text.replace(/\n/g, " "));
      if (name.length < 2 || NO_SHOP.has(wordsOf(name).join(" "))) return [];
      const x = (s.from[0] + s.to[0]) / 2;
      const z = (s.from[1] + s.to[1]) / 2;
      const east = x * Math.cos(turn) - z * Math.sin(turn);
      const south = x * Math.sin(turn) + z * Math.cos(turn);
      return [shop(name, [m.at[0] + east / KX, m.at[1] - south / KY])];
    });
  });
const extra = Object.entries(extras.shopsInModel).flatMap(([file, names]) => {
  const m = modelOf(file);
  return m ? names.map((n) => shop(n, m.at)) : [];
});
/** The plots' own names, but not "Hattons, Quirks and The Beauty Retreat" where each is listed. */
const places = plots.flatMap(({ plot, area }) => {
  const model = glbModelFor(plot);
  if (model && (extras.shopsInModel[fileOf(model.url)]?.length ?? 0) > 1) return [];
  const isPub = plot.k !== "landmark" && String(plot.id) in extras.pubPlots;
  return placeFrom({ plot, area })
    .flatMap((p) => [p, ...(extras.alsoCalled?.[plot.id] ?? []).map((name) => ({ ...p, name }))])
    .map((p) => (isPub ? { ...p, kind: "pub" as const } : p));
});

const street: { station?: { c: LL; name: string } } = BRENTWOOD
  ? read(`${DATA}/brentwood-street.json`)
  : {};
const stations = [
  ...(street.station ? [street.station] : []),
  ...[...tiles.values()].flatMap((t) => (t.street?.station ? [t.street.station] : [])),
].map(({ name, c }): NamedPlace => ({
  name: /station$/i.test(name) ? name : `${name} Station`,
  area: areaAt(c),
  kind: "station",
  c,
  size: 0,
}));

const all: Found[] = [
  ...townsFrom(plots, [...signs, ...extra]).map((t) => ({ ...t, c: extras.townAt[t.name] ?? t.c })),
  // Names from the map come first, so a sign with the same name close by adds nothing.
  ...placesFrom([...places, ...stations, ...signs, ...extra]),
  ...streetsFrom(roads),
];
const text = JSON.stringify(packIndex(all));
writeFileSync(`${DATA}/search.json`, text);
const count = new Map<string, number>();
for (const f of all) count.set(f.kind, (count.get(f.kind) ?? 0) + 1);
console.log(all.length, "names,", Math.round(text.length / 1000), "kB", Object.fromEntries(count));
if (missing.length) console.log("No model on the map for:", missing.join(", "));
