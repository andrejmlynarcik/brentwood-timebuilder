// Boats moored on the river, by plot id. The map data has them as buildings in the water, and most of
// them as homes. Their models come from tools/blender/bratislava/boats.py.
// Pure data: no React, no map imports.
import { ofCity } from "./city";
import type { Plot } from "./rules";

const BOATS: ReadonlySet<number> = new Set(
  ofCity({
    brentwood: [],
    london: [],
    bratislava: [
      1003845, // Botel Pressburg
      1005898, // Marina Botel
      1005914, // Pink Whale
      1005917, // Tanker Boat
      1008361, // RIVA
      1008375, // Botel Gracia
      1008377, // River's Club
      1010784, // Ponton
      1015755, // a barge in the winter harbour
    ],
  }),
);

/** Makes a boat of a plot in the list. Nobody lives on one: guests come and go, or it is a pub. */
export function withBoat<P extends Plot>(p: P): P {
  if (!BOATS.has(p.id)) return p;
  return { ...p, boat: true, k: p.k === "shop" ? "shop" : "generic" };
}
export const BOAT_PLOTS = [...BOATS];
