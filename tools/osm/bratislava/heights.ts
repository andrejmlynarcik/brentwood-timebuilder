// Prints how high the bridges over the Danube carry each of the places in a file, for flyovers.py.
import { readFileSync } from "node:fs";
import { danubeHeight } from "../../../src/game/bridges";

type Place = [id: number, lon: number, lat: number, dx: number, dy: number, cls: number];
const places = JSON.parse(readFileSync(process.argv[2] ?? "", "utf8")) as Place[];
const out = places.flatMap(([id, lon, lat, dx, dy, cls]) => {
  const len = Math.hypot(dx, dy) || 1;
  const { z } = danubeHeight([lon, lat], dx / len, dy / len, cls);
  return z > 0.01 ? [[id, z]] : [];
});
process.stdout.write(JSON.stringify(out));
