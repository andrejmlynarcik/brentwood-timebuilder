// Food businesses with a building of their own, by plot id: the drive-thru restaurants of the big
// fast food chains and Petržalka's bakery. The player can buy them, wherever they stand. The names
// are put on as a tile loads, like those in garages.ts. Pure data: no React, no map imports.
// Each drive-thru was checked in December 2026 against its chain's own page or its listed drive-thru
// hours, and the map shows a lane round it. Branches without a lane, those in shopping centres and
// those that have closed (McDonald's at Mountnessing) or not opened yet (Tim Hortons at Pipps Hill)
// are left out.
// The models without a hand-made one before are built by tools/blender/food/.
import { BRATISLAVA_BAKERIES, BRATISLAVA_DRIVES } from "./bratislava/places";
import { ofCity } from "./city";
import type { Plot } from "./rules";

const BRENTWOOD: Record<number, string> = {
  // Harold Hill and Gallows Corner.
  12198: "McDonald's Harold Hill",
  13585: "McDonald's Gallows Corner",
  11771: "KFC Gallows Corner",
  // Romford and Hornchurch.
  60403: "Burger King Eastern Avenue",
  71718: "Burger King Roneo Corner",
  // Laindon and Basildon.
  131779: "McDonald's Laindon",
  130886: "KFC Laindon",
  137825: "Burger King Pipps Hill",
};
const DRIVES = ofCity({ brentwood: BRENTWOOD, bratislava: BRATISLAVA_DRIVES, london: {} });
const BAKERIES = ofCity<Record<number, string>>({
  brentwood: {},
  bratislava: BRATISLAVA_BAKERIES,
  london: {},
});
export const DRIVE_PLOTS = Object.keys(DRIVES).map(Number);

/** Marks a plot as a drive-thru or a bakery, if it is one. */
export function withFood<P extends Plot>(p: P): P {
  const drive = DRIVES[p.id];
  if (drive) return { ...p, n: drive, drive: true, k: "shop" };
  const bakery = BAKERIES[p.id];
  return bakery ? { ...p, n: bakery, bakery: true, k: "shop" } : p;
}
