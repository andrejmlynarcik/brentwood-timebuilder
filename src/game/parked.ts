// Cars that stand in one place and never drive. streetLayer.ts draws them on open land, and
// buildGraph() closes any stretch of road they leave no room to pass on.
// No React, no map imports.
import { ofCity } from "./city";
import type { LL } from "./traffic";

export interface ParkedCar {
  model: string; // a model id in streetLayer.ts
  c: LL; // lon, lat of its middle
  heading: number; // degrees clockwise from north
  colour: string;
}

const BRENTWOOD: ParkedCar[] = [
  // The lane beside 1-11 Regent Way: across its closed end, in the bays off its left side, and
  // along its right kerb.
  { model: "estima", c: [0.294887, 51.627205], heading: 298.3, colour: "#0b0c0e" },
  { model: "hrv", c: [0.295056, 51.627106], heading: 208.3, colour: "#1d4f9f" },
  { model: "a1", c: [0.295239, 51.627131], heading: 297.2, colour: "#eef0ef" },
  // Along the outer kerb on the other side of the same building.
  { model: "astragtc", c: [0.295384, 51.627336], heading: 116.4, colour: "#eef0ef" },
  { model: "troc", c: [0.295466, 51.627311], heading: 116.4, colour: "#b7bcbf" },
];

const BRATISLAVA: ParkedCar[] = [
  // In a bay on the car park in front of Budatínska 77, nose to the building.
  { model: "voyager", c: [17.102085, 48.100676], heading: 358.1, colour: "#14244a" },
  // The red Toyota Yaris Cross kept in the reserved bay in the top left corner of the car park in
  // front of Strečnianska 18 (row 3, bay 0 of tile 8_5 in carparks.json; see reservedBays.ts).
  { model: "yariscross", c: [17.102669, 48.104488], heading: 93.73, colour: "#b5121b" },
];

export const PARKED = ofCity({ brentwood: BRENTWOOD, bratislava: BRATISLAVA, london: [] });
