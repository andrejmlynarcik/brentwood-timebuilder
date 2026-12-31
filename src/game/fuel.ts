// Every petrol station on the map that sells fuel today, by plot id. They are businesses the
// player can buy, wherever they stand. The names are put on as a tile loads, like those in
// garages.ts. Pure data: no React, no map imports.
// From the prices that every station has to report to the government's Fuel Finder (December 2026),
// each matched by hand to its canopy. Closed stations and those just outside the map are left out.
// A plot is the canopy, with the shop where the map draws the two as one building.
// The models are built by tools/blender/petrol/, whose stations.json holds the same plots.
import { BRATISLAVA_FUEL } from "./bratislava/places";
import { ofCity } from "./city";
import type { Plot } from "./rules";

const BRENTWOOD: Record<number, string> = {
  // Brentwood, Warley, Shenfield, Hutton and Ingrave.
  22439: "Shell Brook Street",
  26791: "BP Ongar Road",
  145005: "Shell Warley Hill",
  38627: "BP Shenfield",
  36002: "BP Hutton Mount",
  38728: "BP Ingrave",
  // Ongar and Norton Heath.
  143099: "BP Four Wantz",
  145002: "Esso Ongar",
  117397: "EG On the Move Norton Heath",
  // Billericay, Laindon and Langdon Hills.
  49197: "BP Billericay",
  52946: "Gulf Billericay",
  125957: "Toomey Filling Station",
  125570: "Tesco Petrol Langdon Hills",
  131681: "Esso A127 Laindon",
  131787: "BP A127 Laindon",
  // The A127 through Little Warley and Hornchurch.
  116689: "Esso A127 Little Warley eastbound",
  116684: "Esso A127 Little Warley westbound",
  17786: "BP A127 Hornchurch westbound",
  145001: "BP A127 Hornchurch eastbound",
  // Harold Hill, Harold Park and Gallows Corner.
  145000: "Esso Faringdon Avenue",
  145003: "Esso Harold Park",
  13771: "Tesco Petrol Gallows Corner",
  // Romford and Collier Row.
  64000: "Sainsbury's Petrol Station",
  64640: "Texaco Eastern Avenue East",
  65269: "Shell Rise Park",
  68340: "Esso Main Road Romford",
  78016: "Esso Brentwood Road Romford",
  63468: "Esso Coopers Arms",
  145004: "Esso London Road",
  55522: "Esso Collier Row",
  // Hornchurch, Upminster and South Ockendon.
  82249: "BP Harrow Service Station",
  91476: "Texaco Billet Lane",
  71661: "Tesco Petrol Roneo Corner",
  70530: "Esso Upper Rainham Road",
  101805: "Shell Corbets Tey Road",
  102317: "Shell St Mary's Lane",
  113787: "Esso South Ockendon",
};
const FUEL_NAMES = ofCity({ brentwood: BRENTWOOD, bratislava: BRATISLAVA_FUEL, london: {} });
export const FUEL_PLOTS = Object.keys(FUEL_NAMES).map(Number);

/** Shops of petrol stations that stand apart from the canopy, and that the map takes for houses. */
const FORECOURT_SHOPS: Record<number, string> = {
  13924: "Esso Shop",
  17772: "BP Shop",
  19740: "BP Shop",
  28112: "Little Waitrose",
};

/** Marks a plot as a petrol station, if it is one. */
export function withFuel<P extends Plot>(p: P): P {
  const n = FUEL_NAMES[p.id];
  if (n) return { ...p, n, fuel: true, k: "shop" };
  const shop = FORECOURT_SHOPS[p.id];
  return shop ? { ...p, n: shop, k: "shop" } : p;
}
