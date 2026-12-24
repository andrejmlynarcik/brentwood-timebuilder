// Works out how every bus line drives over the roads in public/data/network.json, and adds it to
// that file. Run after network.py, or after a change to src/game/busPlanner.ts:
//   bun tools/osm/drives.ts
import { readFileSync, writeFileSync } from "node:fs";
import { allDrives } from "../../src/game/busPlanner";
import { buildGraph, networkFrom } from "../../src/game/traffic";

const FILE = "public/data/network.json";
const raw = JSON.parse(readFileSync(FILE, "utf8"));
raw.drives = allDrives(buildGraph(networkFrom(raw)));
const text = JSON.stringify(raw);
writeFileSync(FILE, text);
console.log(Object.keys(raw.drives).length, "bus lines,", Math.round(text.length / 1000), "kB");
