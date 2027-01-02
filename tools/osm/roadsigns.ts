// Places the road signs of the whole map and writes roadsigns.json beside its tiles. Run last, after
// network.py, lamps.ts, hidden.ts, forecourts.ts or carparks.ts, and after adding a GLB model:
//   bun tools/osm/roadsigns.ts
import { readFileSync, writeFileSync } from "node:fs";
import { carParksIn, type CarParkFile } from "../../src/game/carParks";
import { ofCity } from "../../src/game/city";
import { carsForSale } from "../../src/game/forecourts";
import { lampsIn, type PackedLamps } from "../../src/game/lamps";
import { PARKED } from "../../src/game/parked";
import { planSigns } from "../../src/game/roadSignPlanner";
import { packSigns } from "../../src/game/roadSigns";
import { KX, KY, buildGraph, networkFrom, type LL } from "../../src/game/traffic";
import { DIR, ground, read } from "./ground";

const folder = `src/game${ofCity({ brentwood: "", bratislava: "/bratislava", london: "/london" })}`;
const hidden = JSON.parse(readFileSync(`${folder}/hiddenSpots.json`, "utf8")) as number[][];
const lamps = read<PackedLamps>("lamps.json");
const carParks = read<CarParkFile>("carparks.json");
const square = ([x, y]: LL, m: number): LL[] =>
  [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a = 0, b = 0]) => [x + (a * m) / KX, y + (b * m) / KY]); // prettier-ignore

const net = networkFrom(read("network.json"));
const signs = planSigns(
  {
    ...ground,
    posts: [...ground.posts, ...Object.keys(lamps).flatMap((id) => lampsIn(lamps, id))],
    solid: [
      ...ground.solid,
      ...Object.keys(carParks).flatMap((id) => carParksIn(carParks, id).areas),
      ...hidden.map(([x = 0, y = 0]) => square([x, y], 10)),
      ...PARKED.map((p) => square(p.c, 3)),
      ...carsForSale(() => true).map((p) => square(p.c, 3)),
    ],
  },
  net.roads.filter((r) => !r.tram),
  buildGraph(net),
);
const text = JSON.stringify(packSigns(signs));
writeFileSync(`${DIR}/roadsigns.json`, text);
const count: Record<string, number> = {};
for (const { kind } of signs) count[kind] = (count[kind] ?? 0) + 1;
console.log(signs.length, "road signs,", Math.round(text.length / 1000), "kB", count);
