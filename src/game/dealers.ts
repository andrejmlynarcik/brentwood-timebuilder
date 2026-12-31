// Every car dealership found on the map, by plot id: makers' dealers and used car sellers.
// They are businesses the player can buy, wherever they stand. The names are put on as a tile
// loads, like those in plotNames.ts. Pure data: no React, no map imports.
// From Overture places of December 2026, each checked in the same month against a maker's or
// motoring site's dealer list (Auto Trader, AA Cars, Motability, Trustpilot, the dealer's own
// page) and matched by hand to its building. Several sellers share a yard at Portland Lodge and
// Pipps Hill, where which building is whose is a guess. Left out: sellers registered at somebody's
// home, those that have closed or moved away, van and motorcycle dealers, car hire, and
// garages that sell a few cars beside their repairs (those are in garages.ts).
// To add a town, run tools/osm/dealers.py and pick from the places it lists, then run
// tools/osm/forecourts.ts for the cars outside.
// Plots, names and closures re-checked from the fronts while modelling them, Dec 2026
// (tools/blender/dealers/STATUS.md).
import { BRATISLAVA_DEALERS } from "./bratislava/places";
import { ofCity } from "./city";
import type { Plot } from "./rules";

const BRENTWOOD: Record<number, string> = {
  // Brentwood, Hutton, West Horndon and Herongate.
  23397: "Allen Kia Brentwood",
  23309: "Grange Jaguar Land Rover",
  22819: "Toomey Omoda and Jaecoo",
  120401: "Top Value Motors",
  122603: "Integrity Vehicle Sales",
  // Pilgrims Hatch, Kelvedon Hatch and Ongar.
  24028: "Barn Cars",
  111816: "JWV Motors",
  111376: "S I Motors",
  111959: "ET Motor Group",
  // Billericay, Laindon and Basildon.
  43546: "Drivetime Billericay",
  144717: "Hunter Motor Group",
  144702: "nucar Basildon",
  124729: "Essex Ford",
  125951: "Toomey Motor Group",
  125948: "Toomey MG",
  125946: "Toomey Hyundai",
  125943: "Toomey Renault and Dacia",
  // Upminster, Cranham and Bulphan.
  101266: "WLMG MG Upminster",
  107851: "Cranham Car Sales",
  107852: "Chris Willbourne Cars",
  104626: "Upminster Car Company",
  112538: "LMC Cars",
  121723: "Motoroo",
  121725: "SR Cars",
  121730: "Brentwood Motor Company",
  // Hornchurch.
  77435: "Clayhall Motors",
  91873: "TM UK Trading Ltd",
  70511: "R D Motors",
  19790: "TM UK Trading",
  // Romford and Collier Row.
  60460: "Volvo Cars Romford",
  58005: "Romford Mazda",
  67465: "SKV Motors",
  67715: "House of Motors",
  56313: "Glyn Hopkin Romford",
  63994: "Allen Ford Romford",
  59932: "Lepas Romford",
  59925: "Advance Vauxhall",
  59951: "Stellantis &You Romford",
  59948: "GB Cars",
  59886: "Chariots of Romford",
  56972: "Car Universe",
  95466: "N-Ten Motors",
  // Gallows Corner and Harold Wood.
  13713: "Renault Romford",
  13730: "Steven Eagell Toyota",
  13577: "Brayleys Honda and Hyundai",
  13968: "Volkswagen Romford",
  13962: "Sytner BMW and MINI",
  20345: "Harold Wood Audi",
  21261: "Inner Drive Motors",
};
const DEALER_NAMES = ofCity({ brentwood: BRENTWOOD, bratislava: BRATISLAVA_DEALERS, london: {} });
export const DEALER_PLOTS = Object.keys(DEALER_NAMES).map(Number);

/** Marks a plot as a car dealership, if it is one. */
export function withDealer<P extends Plot>(p: P): P {
  const n = DEALER_NAMES[p.id];
  if (!n) return p;
  return { ...p, n, dealer: true, k: p.k === "shop" ? "shop" : "generic" };
}
