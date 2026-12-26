// Places the street lamps of the whole map and writes public/data/lamps.json. Run after tiles.py or
// network.py, after adding a GLB model, or after a change to src/game/lampPlanner.ts:
//   bun tools/osm/lamps.ts
import { writeFileSync } from "node:fs";
import { planLamps } from "../../src/game/lampPlanner";
import { packLamps } from "../../src/game/lamps";
import { DIR, ground } from "./ground";

const lamps = planLamps(ground);
const text = JSON.stringify(packLamps(lamps));
writeFileSync(`${DIR}/lamps.json`, text);
console.log(lamps.length, "lamps,", Math.round(text.length / 1000), "kB");
