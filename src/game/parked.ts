// Cars that stand in one place and never drive. streetLayer.ts draws them on open land, and
// buildGraph() closes the stretch of road they stand on to traffic.
// No React, no map imports.
import type { LL } from "./traffic";

export interface ParkedCar {
  model: string; // a model id in streetLayer.ts
  c: LL; // lon, lat of its middle
  heading: number; // degrees clockwise from north
  colour: string;
}

export const PARKED: ParkedCar[] = [
  // The three bays across the closed end of the lane beside 1-11 Regent Way, from left to right.
  { model: "estima", c: [0.294887, 51.627205], heading: 298.3, colour: "#0b0c0e" },
  { model: "hrv", c: [0.294906, 51.627227], heading: 298.3, colour: "#1d4f9f" },
  { model: "a1", c: [0.294924, 51.627248], heading: 298.3, colour: "#eef0ef" },
];
