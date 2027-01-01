// Waste collection, scrap and recycling companies by plot id: the trash collection businesses
// the player can buy, wherever they stand. The names are put on as a tile loads, like those in
// garages.ts. Pure data: no React, no map imports.
// Brentwood: Grove Farm, Brook Street (the scrapyard and recycling centre of South East Metals
// and RJ Waste, modelled from satellite and Street View, January 2027); Coxtie Green Road
// Recycling Centre (Essex County Council's household waste recycling centre, operated by Veolia
// Environmental Services; OpenStreetMap way 147249667, Love Essex, January 2027); G J Bowmer
// Waste Disposal, Brentwood (waste transfer and skip hire); and Gerpins Lane Reuse and Recycling
// Centre, Rainham (East London Waste Authority; OpenStreetMap way 182862927).
// Bratislava: OLO (Odvoz a likvidácia odpadu) on Ivánska cesta and Špep likvidácia odpadu.
// London: Bywaters (Bow), Northumberland Wharf Waste Transfer Station, Western Riverside Refuse
// and Recycling Centre (Smugglers Way) and the Veolia depot, all named in the Overture tiles.
// To add a town, list its real waste sites by plot id here (Bratislava's in places.ts).
import { BRATISLAVA_WASTE } from "./bratislava/places";
import { ofCity } from "./city";
import type { Plot } from "./rules";

const BRENTWOOD: Record<number, string> = {
  // Grove Farm scrapyard and recycling centre, Brook Street.
  22005: "Grove Farm Recycling Centre",
  // Coxtie Green Road household waste recycling centre.
  23055: "Coxtie Green Recycling Centre",
  // G J Bowmer Waste Disposal, Brentwood.
  28703: "G J Bowmer Waste Disposal",
  // Gerpins Lane reuse and recycling centre, Rainham.
  98278: "Gerpins Lane Recycling Centre",
};

const LONDON: Record<number, string> = {
  // Western Riverside Refuse and Recycling Centre, Smugglers Way.
  2050446: "Western Riverside Refuse and Recycling Centre",
  // Veolia waste depot, Old Kent Road.
  2164210: "Veolia",
  // Northumberland Wharf Waste Transfer Station, Tower Hamlets.
  2230182: "Northumberland Wharf Waste Transfer Station",
  // Bywaters waste management and recycling depot, Bow.
  2230898: "Bywaters",
};

const WASTE_NAMES = ofCity({ brentwood: BRENTWOOD, bratislava: BRATISLAVA_WASTE, london: LONDON });
export const WASTE_PLOTS = Object.keys(WASTE_NAMES).map(Number);
export const wasteName = (id: number) => WASTE_NAMES[id];

/** Marks a plot as a waste collection or recycling company, if it is one. */
export function withWaste<P extends Plot>(p: P): P {
  const n = WASTE_NAMES[p.id];
  if (!n) return p;
  return { ...p, n, waste: true, k: p.k === "shop" ? "shop" : "generic" };
}
