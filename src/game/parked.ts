// Cars that stand in one place and never drive. streetLayer.ts draws them on open land.
// No React, no map imports.
import type { LL } from "./traffic";

export interface ParkedCar {
  model: string; // a model id in streetLayer.ts
  c: LL; // lon, lat of its middle
  heading: number; // degrees clockwise from north
  colour: string;
}

export const PARKED: ParkedCar[] = [
  // The row of kerbside spaces beside 1-11 Regent Way, nose away from the road.
  { model: "estima", c: [0.295295, 51.627135], heading: 296.6, colour: "#0b0c0e" },
];
