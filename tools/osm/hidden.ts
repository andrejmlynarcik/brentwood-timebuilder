// Lists where the hidden houses can stand and writes src/game/hiddenSpots.json. Run after lamps.ts,
// because a house keeps clear of the lamps:
//   bun tools/osm/hidden.ts
// A new list moves the houses of saved towns to other places. What was found stays found.
import { writeFileSync } from "node:fs";
import { ofCity } from "../../src/game/city";
import { tileIdAt } from "../../src/game/grid";
import { planSpots } from "../../src/game/hiddenPlanner";
import { lampsIn, type PackedLamps } from "../../src/game/lamps";
import type { TileInfo } from "../../src/game/tiles";
import { ground, read } from "./ground";

const packed = read<PackedLamps>("lamps.json");
const lamps = Object.keys(packed).flatMap((id) => lampsIn(packed, id));
const known = new Set(read<{ tiles: TileInfo[] }>("tiles/index.json").tiles.map((t) => t.id));
const spots = planSpots(ground, lamps, (c) => known.has(tileIdAt(c) ?? ""));
writeFileSync(
  `src/game/${ofCity({ brentwood: "", bratislava: "bratislava/", london: "london/" })}hiddenSpots.json`,
  JSON.stringify(spots) + "\n",
);
console.log(spots.length, "spots");
