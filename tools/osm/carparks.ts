// Marks out the bays of the car parks that carparks.py found, in the same file. Run after it, after
// tiles.py, lamps.ts, hidden.ts or forecourts.ts, and after adding a GLB model:
//   bun tools/osm/carparks.ts
import { readFileSync, writeFileSync } from "node:fs";
import { planCarParks } from "../../src/game/carParkPlanner";
import { carParksIn, type CarParkFile } from "../../src/game/carParks";
import { ofCity } from "../../src/game/city";
import { carsForSale } from "../../src/game/forecourts";
import { tileBounds } from "../../src/game/grid";
import { lampsIn, type PackedLamps } from "../../src/game/lamps";
import { PARKED } from "../../src/game/parked";
import { bayLines, findRank } from "../../src/game/taxis";
import { KX, KY, buildGraph, networkFrom, type LL } from "../../src/game/traffic";
import { DIR, ground, read } from "./ground";

const file = read<CarParkFile>("carparks.json");
const folder = `src/game${ofCity({ brentwood: "", bratislava: "/bratislava", london: "/london" })}`;
const hidden = JSON.parse(readFileSync(`${folder}/hiddenSpots.json`, "utf8")) as number[][];
const packed = read<PackedLamps>("lamps.json");
const lamps = Object.keys(packed).flatMap((id) => lampsIn(packed, id));

/** Where the taxi rank has its lines, as places to keep clear. */
function rankSpaces(): { c: LL; m: number }[] {
  const graph = buildGraph(networkFrom(read("network.json")));
  const rank = findRank(graph);
  if (!rank) return [];
  const a = graph.pos[rank.from] as LL;
  const b = graph.pos[rank.edge.to] as LL;
  const [ux, uy] = [(b[0] - a[0]) / rank.edge.len, (b[1] - a[1]) / rank.edge.len];
  return bayLines().map(({ at, side }) => ({
    c: [
      graph.origin[0] + (a[0] + ux * at - uy * side) / KX,
      graph.origin[1] + (a[1] + uy * at + ux * side) / KY,
    ],
    m: 5,
  }));
}

const ids = Object.keys(file);
const parks = ids.flatMap((id) => carParksIn(file, id).areas.map((g) => ({ id, g })));
const found = planCarParks(
  parks.map((p) => p.g),
  ground,
  lamps,
  [
    ...hidden.map(([x, y]) => ({ c: [x, y] as LL, m: 14 })),
    ...PARKED.map((p) => ({ c: p.c, m: 6 })),
    ...carsForSale(() => true).map((p) => ({ c: p.c, m: 6 })),
    ...rankSpaces(),
  ],
);
for (const id of ids) (file[id] as CarParkFile[string]).rows = [];
parks.forEach(({ id }, i) => {
  const { w, s } = tileBounds(id);
  for (const r of found[i] ?? [])
    file[id]?.rows.push([
      Math.round((r.c[0] - w) * 1e6),
      Math.round((r.c[1] - s) * 1e6),
      Math.round(r.heading * 100) / 100,
      r.count,
      ...(r.parallel ? ([1] as const) : ([] as const)),
    ]);
});
const text = JSON.stringify(file);
writeFileSync(`${DIR}/carparks.json`, text);
const bays = found.map((rows) => rows.reduce((n, r) => n + r.count, 0));
console.log(
  bays.reduce((a, b) => a + b, 0),
  "bays in",
  bays.filter(Boolean).length,
  "of",
  parks.length,
  "car parks,",
  Math.round(text.length / 1000),
  "kB",
);
