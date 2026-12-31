// The cars for sale outside each dealership. They are placed by forecourtPlanner.ts, ahead of time.
// Pure data and TypeScript: no React, no map imports.
import { ofCity } from "./city";
import brentwood from "./forecourts.json";
import bratislava from "./bratislava/forecourts.json";
import london from "./london/forecourts.json";
import { KX, KY, type LL } from "./traffic";

export interface Forecourt {
  plot: number;
  c: LL; // the middle of the building
  heading: number; // of every car, in degrees clockwise from north
  cars: LL[]; // metres east and north of c
  flags: LL[]; // the same
}
export const FORECOURTS = ofCity<unknown>({ brentwood, bratislava, london }) as Forecourt[];

export interface ForSale {
  c: LL;
  heading: number;
  /** A whole number that settles which model and colour it is. */
  pick: number;
}
/** The cars outside the dealerships that stand. */
export const carsForSale = (isUp: (plot: number) => boolean): ForSale[] =>
  FORECOURTS.filter((f) => isUp(f.plot)).flatMap((f) =>
    f.cars.map(([x, y], i) => ({
      c: [f.c[0] + x / KX, f.c[1] + y / KY] as LL,
      heading: f.heading,
      pick: Math.abs(Math.imul(f.plot * 31 + i + 1, 2654435761)) >>> 8,
    })),
  );
