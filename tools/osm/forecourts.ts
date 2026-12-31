// Places the cars for sale outside the dealerships and writes src/game/forecourts.json. Run after
// a change to src/game/dealers.ts, after lamps.ts and hidden.ts, and after adding a GLB model of a
// dealership:
//   bun tools/osm/forecourts.ts
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { ofCity } from "../../src/game/city";
import { DEALER_PLOTS } from "../../src/game/dealers";
import { planForecourts } from "../../src/game/forecourtPlanner";
import { lampsIn, type PackedLamps } from "../../src/game/lamps";
import type { TileData } from "../../src/game/tileLoader";
import type { LL } from "../../src/game/traffic";
import { DIR, ground, oldTown, read } from "./ground";

const FOLDER = `src/game${ofCity({ brentwood: "", bratislava: "/bratislava", london: "/london" })}`;
const hidden = JSON.parse(readFileSync(`${FOLDER}/hiddenSpots.json`, "utf8")) as number[][];

const packed = read<PackedLamps>("lamps.json");
const lamps = Object.keys(packed).flatMap((id) => lampsIn(packed, id));
// The outlines of the dealerships, as the same objects that are on the ground.
const outlines = new Map(ground.plots.map((p) => [JSON.stringify(p.g), p.g]));
const plots = [
  ...oldTown.plots.map((p, id) => ({ ...p, id })),
  ...readdirSync(`${DIR}/tiles`)
    .filter((f) => f !== "index.json")
    .flatMap((f) => read<TileData>(`tiles/${f}`).plots),
];
const sites = DEALER_PLOTS.flatMap((id) => plots.find((p) => p.id === id) ?? []).map((p) => ({
  ...p,
  g: outlines.get(JSON.stringify(p.g)) ?? p.g,
}));
const found = planForecourts(
  sites,
  ground,
  lamps,
  hidden.map(([x, y]) => [x, y] as LL),
);
writeFileSync(`${FOLDER}/forecourts.json`, JSON.stringify(found) + "\n");
const bare = sites.filter((s) => !found.some((f) => f.plot === s.id));
console.log(
  found.reduce((n, f) => n + f.cars.length, 0),
  "cars at",
  found.length,
  "dealerships",
);
console.log("no room outside:", bare.map((s) => s.id).join(" ") || "none");
